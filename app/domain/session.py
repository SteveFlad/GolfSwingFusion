"""
Domain Models - Session
Represents a practice session with multiple swings/shots
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from app.domain.swing_data import SwingData
from app.domain.shot_data import ShotData


@dataclass
class SessionData:
    """Practice session containing multiple swings and shots."""
    session_id: Optional[int] = None
    session_name: str = ""
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    
    swings: List[SwingData] = field(default_factory=list)
    shots: List[ShotData] = field(default_factory=list)
    
    notes: str = ""
    club_type: str = "Driver"  # Driver, 7-Iron, etc.
    
    def __post_init__(self):
        """Initialize session name if not provided."""
        if not self.session_name:
            self.session_name = f"Session {self.started_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def swing_count(self) -> int:
        """Get number of swings."""
        return len(self.swings)
    
    @property
    def shot_count(self) -> int:
        """Get number of shots."""
        return len(self.shots)
    
    @property
    def combined_count(self) -> int:
        """Get total number of swings and shots."""
        return self.swing_count + self.shot_count
    
    @property
    def duration_minutes(self) -> float:
        """Get session duration in minutes."""
        if self.ended_at:
            delta = self.ended_at - self.started_at
            return delta.total_seconds() / 60.0
        else:
            delta = datetime.now() - self.started_at
            return delta.total_seconds() / 60.0
    
    @property
    def is_active(self) -> bool:
        """Check if session is still active."""
        return self.ended_at is None
    
    def add_swing(self, swing: SwingData) -> None:
        """Add a swing to the session."""
        swing.session_id = self.session_id
        self.swings.append(swing)
    
    def add_shot(self, shot: ShotData) -> None:
        """Add a shot to the session."""
        shot.session_id = self.session_id
        self.shots.append(shot)
    
    def end_session(self) -> None:
        """Mark session as ended."""
        if self.ended_at is None:
            self.ended_at = datetime.now()
    
    def get_swing_metrics_summary(self) -> dict:
        """Get summary statistics for swing metrics."""
        if not self.swings:
            return {}
        
        swings_with_metrics = [s for s in self.swings if s.metrics]
        if not swings_with_metrics:
            return {}
        
        speeds = [s.metrics.max_speed_mph for s in swings_with_metrics]
        impact_speeds = [s.metrics.impact_speed_mph for s in swings_with_metrics]
        
        return {
            'avg_speed_mph': sum(speeds) / len(speeds),
            'max_speed_mph': max(speeds),
            'min_speed_mph': min(speeds),
            'avg_impact_speed_mph': sum(impact_speeds) / len(impact_speeds),
            'swing_count': len(swings_with_metrics)
        }
    
    def get_shot_metrics_summary(self) -> dict:
        """Get summary statistics for shot metrics."""
        if not self.shots:
            return {}
        
        ball_speeds = [s.ball_speed_mph for s in self.shots]
        club_speeds = [s.club_speed_mph for s in self.shots]
        carries = [s.estimated_carry_yards for s in self.shots]
        
        return {
            'avg_ball_speed_mph': sum(ball_speeds) / len(ball_speeds),
            'avg_club_speed_mph': sum(club_speeds) / len(club_speeds),
            'avg_carry_yards': sum(carries) / len(carries),
            'max_carry_yards': max(carries),
            'min_carry_yards': min(carries),
            'shot_count': len(self.shots)
        }
    
    def to_dict(self) -> dict:
        """Convert to dictionary for storage."""
        return {
            'session_id': self.session_id,
            'session_name': self.session_name,
            'started_at': self.started_at.isoformat(),
            'ended_at': self.ended_at.isoformat() if self.ended_at else None,
            'swing_count': self.swing_count,
            'shot_count': self.shot_count,
            'duration_minutes': self.duration_minutes,
            'notes': self.notes,
            'club_type': self.club_type,
            'is_active': self.is_active,
            'swing_metrics': self.get_swing_metrics_summary(),
            'shot_metrics': self.get_shot_metrics_summary()
        }
