from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from datetime import datetime
from backend.database import Base

class Story(Base):
    __tablename__ = "stories"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=False, index=True)
    
    # Story info
    concept_name = Column(String, nullable=False, index=True)
    story_type = Column(String, nullable=False)  # heist, adventure, mystery, etc.
    
    # Story content
    title = Column(String, nullable=False)
    narrative = Column(Text, nullable=False)  # The full story
    lesson = Column(Text, nullable=True)  # What it teaches
    
    # Metadata
    learning_style = Column(String, nullable=True)  # visual, spatial, logical, etc.
    interest_context = Column(String, nullable=True)  # Which interest was used
    
    # Performance metrics
    engagement_level = Column(Integer, default=8)  # 1-10 scale
    memorability_score = Column(Integer, default=8)  # 1-10 scale
    user_rating = Column(Integer, nullable=True)  # 1-5 stars
    
    # Usage
    times_viewed = Column(Integer, default=0)
    times_completed = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<Story(id={self.id}, concept={self.concept_name}, story_type={self.story_type})>"