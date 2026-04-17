from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class InterestBase(BaseModel):
    interest_name: str
    description: Optional[str] = None

class InterestCreate(InterestBase):
    pass

class InterestResponse(InterestBase):
    id: int
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True