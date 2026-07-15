"""
IMU Capture - Interface to ICM-20948 sensor via ESP32
Adapted from GolfSwingAnalyzer serial_capture.py
"""

import logging
import threading
import time
from typing import Optional, Callable
from datetime import datetime

import serial
from serial.tools import list_ports

from app.domain.swing_data import SwingData
from app.config import IMU_SERIAL_BAUDRATE, IMU_DATA_RATE_HZ


class IMUCapture:
    """Captures data from ICM-20948 IMU sensor via ESP32."""
    
    def __init__(self):
        """Initialize IMU capture."""
        self.logger = logging.getLogger(__name__)
        self.serial_port: Optional[serial.Serial] = None
        self.port_name: Optional[str] = None
        self.is_capturing = False
        self.capture_thread: Optional[threading.Thread] = None
        
        self.current_swing: Optional[SwingData] = None
        self.start_time: float = 0
        
        # Callbacks
        self.on_swing_complete: Optional[Callable[[SwingData], None]] = None
        
    def find_esp32_port(self) -> Optional[str]:
        """
        Find ESP32 device port.
        
        Returns:
            Port name if found, None otherwise
        """
        ports = list_ports.comports()
        
        # Common ESP32 identifiers
        esp32_identifiers = [
            'CP210',  # CP2102 USB-to-UART
            'CH340',  # CH340 USB-to-UART
            'FT232',  # FTDI
            'USB Serial',
            'USB-SERIAL'
        ]
        
        for port in ports:
            port_desc = (port.description or '').upper()
            port_hw = (port.hwid or '').upper()
            
            for identifier in esp32_identifiers:
                if identifier.upper() in port_desc or identifier.upper() in port_hw:
                    self.logger.info(f"Found potential ESP32 at {port.device}: {port.description}")
                    return port.device
        
        self.logger.warning("ESP32 port not found")
        return None
    
    def connect(self, port: Optional[str] = None) -> bool:
        """
        Connect to IMU sensor.
        
        Args:
            port: Serial port name (auto-detect if None)
        
        Returns:
            True if connected successfully
        """
        if port is None:
            port = self.find_esp32_port()
        
        if port is None:
            return False
        
        try:
            self.serial_port = serial.Serial(
                port=port,
                baudrate=IMU_SERIAL_BAUDRATE,
                timeout=1.0
            )
            self.port_name = port
            time.sleep(2)  # Wait for ESP32 to reset
            self.logger.info(f"Connected to IMU on {port}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to IMU on {port}: {e}")
            return False
    
    def disconnect(self) -> None:
        """Disconnect from IMU sensor."""
        self.stop_capture()
        
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
            self.logger.info("Disconnected from IMU")
        
        self.serial_port = None
        self.port_name = None
    
    def start_capture(self) -> bool:
        """
        Start capturing swing data.
        
        Returns:
            True if capture started successfully
        """
        if not self.serial_port or not self.serial_port.is_open:
            self.logger.error("Cannot start capture: not connected")
            return False
        
        if self.is_capturing:
            self.logger.warning("Capture already in progress")
            return False
        
        self.is_capturing = True
        self.current_swing = SwingData(
            captured_at=datetime.now(),
            coordinate_system='sensor'
        )
        self.start_time = time.time()
        
        # Start capture thread
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()
        
        self.logger.info("Started IMU capture")
        return True
    
    def stop_capture(self) -> None:
        """Stop capturing data."""
        if self.is_capturing:
            self.is_capturing = False
            
            if self.capture_thread:
                self.capture_thread.join(timeout=2.0)
                self.capture_thread = None
            
            # Save current swing if it has data
            if self.current_swing and len(self.current_swing.samples) > 0:
                if self.on_swing_complete:
                    self.on_swing_complete(self.current_swing)
                self.logger.info(f"Swing capture completed: {self.current_swing.sample_count} samples")
            
            self.current_swing = None
            self.logger.info("Stopped IMU capture")
    
    def _capture_loop(self) -> None:
        """Main capture loop (runs in separate thread)."""
        while self.is_capturing:
            try:
                if self.serial_port.in_waiting > 0:
                    line = self.serial_port.readline().decode('utf-8', errors='ignore').strip()
                    self._process_line(line)
                else:
                    time.sleep(0.001)  # Small sleep to avoid busy waiting
                    
            except Exception as e:
                self.logger.error(f"Error in capture loop: {e}")
                break
    
    def _process_line(self, line: str) -> None:
        """
        Process a line of data from serial port.
        
        Expected format: "q0,q1,q2,q3" or similar quaternion data
        """
        try:
            # Skip empty lines or non-data lines
            if not line or line.startswith('#') or line.startswith('DEBUG'):
                return
            
            # Parse quaternion data
            parts = line.split(',')
            if len(parts) >= 4:
                q0 = float(parts[0])
                q1 = float(parts[1])
                q2 = float(parts[2])
                q3 = float(parts[3])
                
                # Calculate timestamp relative to start
                timestamp = time.time() - self.start_time
                
                # Add sample to current swing
                if self.current_swing:
                    self.current_swing.add_sample(timestamp, q0, q1, q2, q3)
                
        except (ValueError, IndexError) as e:
            # Skip malformed lines
            pass
    
    def trigger_swing_capture(self, duration_sec: float = 3.0) -> None:
        """
        Trigger a timed swing capture.
        
        Args:
            duration_sec: Duration to capture in seconds
        """
        if not self.is_capturing:
            self.start_capture()
        
        # Schedule stop after duration
        def stop_after_delay():
            time.sleep(duration_sec)
            self.stop_capture()
        
        threading.Thread(target=stop_after_delay, daemon=True).start()
        self.logger.info(f"Triggered swing capture for {duration_sec} seconds")
