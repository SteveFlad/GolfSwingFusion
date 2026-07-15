"""
Domain Models - Shot Data
Represents OptiShot 2 shot data
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ShotData:
    """Shot data from OptiShot 2 launch monitor."""
    shot_id: Optional[int] = None
    session_id: Optional[int] = None
    captured_at: datetime = None
    
    # OptiShot measurements
    ball_speed_mph: float = 0.0
    club_speed_mph: float = 0.0
    face_angle_deg: float = 0.0  # Negative = closed, Positive = open
    club_path_deg: float = 0.0   # Negative = out-to-in, Positive = in-to-out
    contact_point: float = 0.0   # Negative = toe, Positive = heel
    
    # Calculated values
    smash_factor: float = 0.0
    estimated_carry_yards: float = 0.0
    estimated_total_yards: float = 0.0
    estimated_lateral_yards: float = 0.0
    
    def __post_init__(self):
        """Calculate derived values."""
        if self.captured_at is None:
            self.captured_at = datetime.now()
        
        # Calculate smash factor
        if self.club_speed_mph > 0:
            self.smash_factor = self.ball_speed_mph / self.club_speed_mph
        
        # Simple distance estimation (can be refined)
        if self.ball_speed_mph > 0:
            self.estimated_carry_yards = self.ball_speed_mph * 2.3
            self.estimated_total_yards = self.estimated_carry_yards * 1.15
            
            # Estimate lateral deviation based on face angle and path
            # This is a simplified model
            curve = (self.face_angle_deg * 0.85) + (self.club_path_deg * 0.15)
            self.estimated_lateral_yards = curve * self.estimated_carry_yards / 20.0
    
    @property
    def face_description(self) -> str:
        """Get face angle description."""
        if abs(self.face_angle_deg) < 1.0:
            return "square"
        elif self.face_angle_deg < 0:
            return "closed"
        else:
            return "open"
    
    @property
    def path_description(self) -> str:
        """Get club path description."""
        if abs(self.club_path_deg) < 1.0:
            return "square"
        elif self.club_path_deg > 0:
            return "in-to-out"
        else:
            return "out-to-in"
    
    @property
    def contact_description(self) -> str:
        """Get contact point description."""
        if abs(self.contact_point) < 0.5:
            return "center"
        elif self.contact_point < 0:
            return "toe"
        else:
            return "heel"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for storage."""
        return {
            'shot_id': self.shot_id,
            'session_id': self.session_id,
            'captured_at': self.captured_at.isoformat(),
            'ball_speed_mph': self.ball_speed_mph,
            'club_speed_mph': self.club_speed_mph,
            'face_angle_deg': self.face_angle_deg,
            'club_path_deg': self.club_path_deg,
            'contact_point': self.contact_point,
            'smash_factor': self.smash_factor,
            'estimated_carry_yards': self.estimated_carry_yards,
            'estimated_total_yards': self.estimated_total_yards,
            'estimated_lateral_yards': self.estimated_lateral_yards,
            'face_description': self.face_description,
            'path_description': self.path_description,
            'contact_description': self.contact_description
        }
