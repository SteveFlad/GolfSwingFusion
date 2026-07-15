"""
Device Manager - Coordinates multiple data sources
"""

import logging
from typing import Optional, Callable
from PyQt6.QtCore import QObject, pyqtSignal

from app.domain.swing_data import SwingData
from app.domain.shot_data import ShotData


class DeviceManager(QObject):
    """
    Manages communication with IMU sensor and OptiShot device.
    Coordinates data capture from multiple sources.
    """
    
    # Signals
    swing_captured = pyqtSignal(SwingData)
    shot_captured = pyqtSignal(ShotData)
    imu_connected = pyqtSignal(bool)
    optishot_connected = pyqtSignal(bool)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, mock_mode: bool = False, enable_imu: bool = True, 
                 enable_optishot: bool = True):
        """
        Initialize device manager.
        
        Args:
            mock_mode: If True, generate mock data
            enable_imu: Enable IMU sensor
            enable_optishot: Enable OptiShot device
        """
        super().__init__()
        self.logger = logging.getLogger(__name__)
        self.mock_mode = mock_mode
        self.enable_imu = enable_imu
        self.enable_optishot = enable_optishot
        
        self.imu_capture = None
        self.optishot_reader = None
        
        self._imu_connected = False
        self._optishot_connected = False
        
    def initialize(self) -> bool:
        """
        Initialize all enabled devices.
        
        Returns:
            True if at least one device initialized successfully
        """
        success = False
        
        if self.enable_imu:
            success |= self._initialize_imu()
        
        if self.enable_optishot:
            success |= self._initialize_optishot()
        
        return success
    
    def _initialize_imu(self) -> bool:
        """Initialize IMU sensor."""
        try:
            if self.mock_mode:
                self.logger.info("IMU: Mock mode enabled")
                self._imu_connected = True
                self.imu_connected.emit(True)
                return True
            
            # Import and initialize IMU capture
            from app.device.imu_capture import IMUCapture
            self.imu_capture = IMUCapture()
            
            # Try to connect
            if self.imu_capture.connect():
                self._imu_connected = True
                self.imu_connected.emit(True)
                self.logger.info("IMU sensor connected")
                return True
            else:
                self.logger.warning("IMU sensor not found")
                self.imu_connected.emit(False)
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to initialize IMU: {e}")
            self.error_occurred.emit(f"IMU Error: {e}")
            self.imu_connected.emit(False)
            return False
    
    def _initialize_optishot(self) -> bool:
        """Initialize OptiShot device."""
        try:
            if self.mock_mode:
                self.logger.info("OptiShot: Mock mode enabled")
                self._optishot_connected = True
                self.optishot_connected.emit(True)
                return True
            
            # Import and initialize OptiShot reader
            from app.device.optishot_reader import OptiShotReader
            self.optishot_reader = OptiShotReader()
            
            # Try to connect
            if self.optishot_reader.connect():
                self._optishot_connected = True
                self.optishot_connected.emit(True)
                self.logger.info("OptiShot device connected")
                return True
            else:
                self.logger.warning("OptiShot device not found")
                self.optishot_connected.emit(False)
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to initialize OptiShot: {e}")
            self.error_occurred.emit(f"OptiShot Error: {e}")
            self.optishot_connected.emit(False)
            return False
    
    def start_capture(self) -> None:
        """Start capturing data from all connected devices."""
        if self._imu_connected and self.imu_capture:
            self.imu_capture.start_capture()
            self.logger.info("IMU capture started")
        
        if self._optishot_connected and self.optishot_reader:
            self.optishot_reader.start_reading()
            self.logger.info("OptiShot reading started")
    
    def stop_capture(self) -> None:
        """Stop capturing data from all devices."""
        if self.imu_capture:
            self.imu_capture.stop_capture()
            self.logger.info("IMU capture stopped")
        
        if self.optishot_reader:
            self.optishot_reader.stop_reading()
            self.logger.info("OptiShot reading stopped")
    
    def disconnect_all(self) -> None:
        """Disconnect all devices."""
        if self.imu_capture:
            self.imu_capture.disconnect()
            self._imu_connected = False
            self.imu_connected.emit(False)
        
        if self.optishot_reader:
            self.optishot_reader.disconnect()
            self._optishot_connected = False
            self.optishot_connected.emit(False)
        
        self.logger.info("All devices disconnected")
    
    @property
    def is_imu_connected(self) -> bool:
        """Check if IMU is connected."""
        return self._imu_connected
    
    @property
    def is_optishot_connected(self) -> bool:
        """Check if OptiShot is connected."""
        return self._optishot_connected
    
    @property
    def any_device_connected(self) -> bool:
        """Check if any device is connected."""
        return self._imu_connected or self._optishot_connected
    
    def generate_mock_swing(self) -> SwingData:
        """Generate mock swing data for testing."""
        import numpy as np
        from datetime import datetime
        
        swing = SwingData(
            captured_at=datetime.now(),
            club_length_m=1.168,
            coordinate_system='ground'
        )
        
        # Generate 100 samples over 1 second
        for i in range(100):
            t = i * 0.01
            # Simple rotation quaternion
            angle = np.sin(t * np.pi * 2) * 0.5
            swing.add_sample(t, np.cos(angle/2), 0, np.sin(angle/2), 0)
        
        self.logger.debug("Generated mock swing data")
        return swing
    
    def generate_mock_shot(self) -> ShotData:
        """Generate mock shot data for testing."""
        import random
        from datetime import datetime
        
        shot = ShotData(
            captured_at=datetime.now(),
            ball_speed_mph=150 + random.uniform(-10, 10),
            club_speed_mph=105 + random.uniform(-5, 5),
            face_angle_deg=random.uniform(-3, 3),
            club_path_deg=random.uniform(-2, 2),
            contact_point=random.uniform(-1, 1)
        )
        
        self.logger.debug("Generated mock shot data")
        return shot
