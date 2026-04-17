from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text
from datetime import datetime
from backend.database import Base

class LearningProfile(Base):
    __tablename__ = "learning_profiles"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, unique=True)
    
    # Learning styles (0-100 score for each)
    visual_score = Column(Float, default=0.0)
    spatial_score = Column(Float, default=0.0)
    logical_score = Column(Float, default=0.0)
    emotional_score = Column(Float, default=0.0)
    kinesthetic_score = Column(Float, default=0.0)
    
    # Primary learning style (detected)
    primary_style = Column(String, nullable=True)  # "visual", "spatial", etc.
    
    # Learning patterns
    average_response_time = Column(Float, default=0.0)  # seconds
    average_accuracy = Column(Float, default=0.0)  # 0-1
    average_confidence = Column(Float, default=0.0)  # 0-1
    
    # Confidence calibration
    confidence_accuracy_ratio = Column(Float, default=1.0)  # Are they overconfident?
    
    # Speed patterns
    fast_learner = Column(Float, default=0.5)  # 0-1, how fast they learn
    
    # Difficulty preference
    preferred_difficulty = Column(Float, default=2.5)  # 1-5 scale (what difficulty they do best at)
    
    # Engagement indicators
    concept_preferences = Column(Text, nullable=True)  # JSON: which concepts they prefer
    engagement_level = Column(Float, default=0.5)  # 0-1, overall engagement
    
    # Emotion indicators
    frustration_threshold = Column(Float, default=0.5)  # When do they get frustrated? (0-1)
    boredom_threshold = Column(Float, default=0.5)  # When do they get bored? (0-1)
    confidence_level = Column(Float, default=0.5)  # Overall confidence (0-1)
    
    # Profile stats
    total_attempts = Column(Integer, default=0)
    total_correct = Column(Integer, default=0)
    total_concepts_explored = Column(Integer, default=0)
    
    # Profile strength (how confident we are in this profile)
    profile_strength = Column(Float, default=0.0)  # 0-1, increases with more data
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<LearningProfile(user_id={self.user_id}, primary_style={self.primary_style}, strength={self.profile_strength})>"