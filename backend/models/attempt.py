from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Boolean, Text
from datetime import datetime
from backend.database import Base

class Attempt(Base):
    __tablename__ = "attempts"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False, index=True)
    
    # Problem info
    problem_type = Column(String, nullable=False)  # "multiple_choice", "free_response", etc.
    difficulty_level = Column(Integer, default=1)  # 1-5 scale
    
    # Performance
    is_correct = Column(Boolean, default=False)
    accuracy = Column(Float, default=0.0)  # 0-1 scale
    confidence = Column(Float, nullable=True)  # User's self-reported confidence 0-1
    
    # Time tracking
    time_spent_seconds = Column(Integer, nullable=True)  # How long on this problem
    response_time_seconds = Column(Integer, nullable=True)  # How fast they answered
    
    # Learning indicators
    first_attempt = Column(Boolean, default=True)
    attempts_count = Column(Integer, default=1)  # How many times they tried
    
    # User's response
    user_response = Column(Text, nullable=True)  # What they answered
    correct_response = Column(Text, nullable=True)  # What was correct
    
    # Context
    learning_style_used = Column(String, nullable=True)  # Which style was shown
    interest_context = Column(String, nullable=True)  # Which interest was used
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<Attempt(id={self.id}, user_id={self.user_id}, concept_id={self.concept_id}, correct={self.is_correct})>"