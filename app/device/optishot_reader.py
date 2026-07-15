"""
OptiShot Reader - Interface to OptiShot 2 device
Adapted from RangeLens optishot_reader.py
"""

import logging
import threading
import time
from typing import Optional, Callable
from datetime import datetime

try:
    import hid
    HID_AVAILABLE = True
except ImportError:
    HID_AVAILABLE = False
    hid = None

from app.domain.shot_data import ShotData
from app.config import OPTISHOT_VENDOR_ID, OPTISHOT_PRODUCT_ID, OPTISHOT_REPORT_SIZE


class OptiShotDeviceError(Exception):
    """Exception raised for OptiShot device errors."""
    pass


class OptiShotReader:
    """Reads shot data from OptiShot 2 launch monitor."""
    
    # Command sequences for OptiShot 2
    INIT_SEQUENCE = [
        bytes([0x00, 0x04, 0x00, 0x00, 0x00]),
        bytes([0x00, 0x05, 0x00, 0x00, 0x00]),
        bytes([0x00, 0x0a, 0x00, 0x00, 0x00]),
    ]
    
    def __init__(self):
        """Initialize OptiShot reader."""
        self.logger = logging.getLogger(__name__)
        
        if not HID_AVAILABLE:
            raise OptiShotDeviceError("hidapi not available. Install with: pip install hidapi")
        
        self.device: Optional[hid.device] = None
        self.is_reading = False
        self.read_thread: Optional[threading.Thread] = None
        
        # Callbacks
        self.on_shot_detected: Optional[Callable[[ShotData], None]] = None
        self.on_pad_status_change: Optional[Callable[[bool], None]] = None
        
        self._last_shot_time = 0.0
        self._shot_cooldown_sec = 1.0  # Minimum time between shots
    
    def connect(self) -> bool:
        """
        Connect to OptiShot 2 device.
        
        Returns:
            True if connected successfully
        """
        try:
            # Find OptiShot device
            self.device = hid.device()
            self.device.open(OPTISHOT_VENDOR_ID, OPTISHOT_PRODUCT_ID)
            
            # Set non-blocking mode
            self.device.set_nonblocking(True)
            
            # Send initialization sequence
            for cmd in self.INIT_SEQUENCE:
                self.device.write(cmd)
                time.sleep(0.01)
            
            self.logger.info("Connected to OptiShot 2")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to OptiShot 2: {e}")
            self.device = None
            return False
    
    def disconnect(self) -> None:
        """Disconnect from OptiShot device."""
        self.stop_reading()
        
        if self.device:
            try:
                self.device.close()
                self.logger.info("Disconnected from OptiShot 2")
            except Exception as e:
                self.logger.error(f"Error disconnecting: {e}")
            finally:
                self.device = None
    
    def start_reading(self) -> bool:
        """
        Start reading shot data.
        
        Returns:
            True if reading started successfully
        """
        if not self.device:
            self.logger.error("Cannot start reading: not connected")
            return False
        
        if self.is_reading:
            self.logger.warning("Already reading")
            return False
        
        self.is_reading = True
        self.read_thread = threading.Thread(target=self._read_loop, daemon=True)
        self.read_thread.start()
        
        self.logger.info("Started OptiShot reading")
        return True
    
    def stop_reading(self) -> None:
        """Stop reading data."""
        if self.is_reading:
            self.is_reading = False
            
            if self.read_thread:
                self.read_thread.join(timeout=2.0)
                self.read_thread = None
            
            self.logger.info("Stopped OptiShot reading")
    
    def _read_loop(self) -> None:
        """Main read loop (runs in separate thread)."""
        while self.is_reading:
            try:
                # Read report from device
                data = self.device.read(OPTISHOT_REPORT_SIZE)
                
                if data:
                    self._process_report(data)
                else:
                    time.sleep(0.01)  # Small sleep when no data
                    
            except Exception as e:
                self.logger.error(f"Error in read loop: {e}")
                break
    
    def _process_report(self, data: list) -> None:
        """
        Process HID report from OptiShot device.
        
        OptiShot 2 report format (60 bytes):
        - Bytes 0-3: Report header/status
        - Bytes 4-7: Ball speed (little-endian int)
        - Bytes 8-11: Club speed (little-endian int)
        - Bytes 12-15: Face angle (little-endian int, scaled)
        - Bytes 16-19: Club path (little-endian int, scaled)
        - Bytes 20-23: Contact point (little-endian int, scaled)
        - Remaining bytes: Additional sensor data
        """
        try:
            # Check if this is a valid shot report
            if len(data) < 24:
                return
            
            # Extract header/status
            status = data[0]
            
            # Notify pad status if callback registered
            if self.on_pad_status_change:
                pad_active = (status & 0x01) != 0
                self.on_pad_status_change(pad_active)
            
            # Check for shot detection (specific status byte values)
            # This is device-specific and may need adjustment
            if not self._is_shot_report(data):
                return
            
            # Apply cooldown
            current_time = time.time()
            if current_time - self._last_shot_time < self._shot_cooldown_sec:
                return
            
            # Parse shot data
            shot = self._parse_shot_data(data)
            
            if shot and self.on_shot_detected:
                self.on_shot_detected(shot)
                self._last_shot_time = current_time
                self.logger.info(f"Shot detected: {shot.ball_speed_mph:.1f} mph")
            
        except Exception as e:
            self.logger.error(f"Error processing report: {e}")
    
    def _is_shot_report(self, data: list) -> bool:
        """
        Check if report contains shot data.
        
        Args:
            data: HID report data
        
        Returns:
            True if this is a shot report
        """
        # Check for non-zero ball speed (minimum threshold)
        ball_speed_raw = int.from_bytes(data[4:8], 'little', signed=True)
        return abs(ball_speed_raw) > 100  # Threshold to filter noise
    
    def _parse_shot_data(self, data: list) -> Optional[ShotData]:
        """
        Parse shot data from HID report.
        
        Args:
            data: HID report data
        
        Returns:
            ShotData object or None if invalid
        """
        try:
            # Extract raw values (little-endian signed integers)
            ball_speed_raw = int.from_bytes(data[4:8], 'little', signed=True)
            club_speed_raw = int.from_bytes(data[8:12], 'little', signed=True)
            face_angle_raw = int.from_bytes(data[12:16], 'little', signed=True)
            club_path_raw = int.from_bytes(data[16:20], 'little', signed=True)
            contact_raw = int.from_bytes(data[20:24], 'little', signed=True)
            
            # Apply scaling factors (device-specific, may need calibration)
            # These are typical values but may vary
            ball_speed_mph = abs(ball_speed_raw) / 100.0
            club_speed_mph = abs(club_speed_raw) / 100.0
            face_angle_deg = face_angle_raw / 100.0
            club_path_deg = club_path_raw / 100.0
            contact_point = contact_raw / 1000.0
            
            # Validate reasonable ranges
            if not (0 < ball_speed_mph < 250):
                return None
            if not (0 < club_speed_mph < 200):
                return None
            
            shot = ShotData(
                captured_at=datetime.now(),
                ball_speed_mph=ball_speed_mph,
                club_speed_mph=club_speed_mph,
                face_angle_deg=face_angle_deg,
                club_path_deg=club_path_deg,
                contact_point=contact_point
            )
            
            return shot
            
        except Exception as e:
            self.logger.error(f"Error parsing shot data: {e}")
            return None
