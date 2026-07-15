"""
Domain Models - Swing Data
Represents IMU sensor swing data
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import numpy as np


@dataclass
class QuaternionSample:
    """Single quaternion sample from IMU sensor."""
    timestamp: float  # Seconds since start
    q0: float  # w component
    q1: float  # x component
    q2: float  # y component
    q3: float  # z component
    
    @property
    def quaternion(self) -> np.ndarray:
        """Return quaternion as numpy array [w, x, y, z]."""
        return np.array([self.q0, self.q1, self.q2, self.q3])
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'timestamp': self.timestamp,
            'q0': self.q0,
            'q1': self.q1,
            'q2': self.q2,
            'q3': self.q3
        }


@dataclass
class SwingMetrics:
    """Calculated swing metrics."""
    max_speed_mph: float
    max_speed_ms: float
    impact_speed_mph: float
    impact_speed_ms: float
    backswing_duration_ms: float
    downswing_duration_ms: float
    total_duration_ms: float
    impact_timestamp: float
    max_speed_timestamp: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'max_speed_mph': self.max_speed_mph,
            'max_speed_ms': self.max_speed_ms,
            'impact_speed_mph': self.impact_speed_mph,
            'impact_speed_ms': self.impact_speed_ms,
            'backswing_duration_ms': self.backswing_duration_ms,
            'downswing_duration_ms': self.downswing_duration_ms,
            'total_duration_ms': self.total_duration_ms,
            'impact_timestamp': self.impact_timestamp,
            'max_speed_timestamp': self.max_speed_timestamp
        }


@dataclass
class SwingData:
    """Complete swing data from IMU sensor."""
    swing_id: Optional[int] = None
    session_id: Optional[int] = None
    captured_at: datetime = field(default_factory=datetime.now)
    samples: List[QuaternionSample] = field(default_factory=list)
    metrics: Optional[SwingMetrics] = None
    calibration_data: Optional[dict] = None
    club_length_m: float = 1.168
    coordinate_system: str = 'ground'
    
    def add_sample(self, timestamp: float, q0: float, q1: float, q2: float, q3: float) -> None:
        """Add a quaternion sample."""
        sample = QuaternionSample(timestamp, q0, q1, q2, q3)
        self.samples.append(sample)
    
    @property
    def duration_ms(self) -> float:
        """Get swing duration in milliseconds."""
        if len(self.samples) < 2:
            return 0.0
        return (self.samples[-1].timestamp - self.samples[0].timestamp) * 1000
    
    @property
    def sample_count(self) -> int:
        """Get number of samples."""
        return len(self.samples)
    
    def get_quaternion_array(self) -> np.ndarray:
        """Get all quaternions as numpy array (N, 4)."""
        return np.array([s.quaternion for s in self.samples])
    
    def get_timestamps(self) -> np.ndarray:
        """Get all timestamps as numpy array."""
        return np.array([s.timestamp for s in self.samples])
    
    def to_dict(self) -> dict:
        """Convert to dictionary for storage."""
        return {
            'swing_id': self.swing_id,
            'session_id': self.session_id,
            'captured_at': self.captured_at.isoformat(),
            'samples': [s.to_dict() for s in self.samples],
            'metrics': self.metrics.to_dict() if self.metrics else None,
            'calibration_data': self.calibration_data,
            'club_length_m': self.club_length_m,
            'coordinate_system': self.coordinate_system,
            'duration_ms': self.duration_ms,
            'sample_count': self.sample_count
        }
