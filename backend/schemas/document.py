from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DocumentBase(BaseModel):
    filename: str

class DocumentCreate(DocumentBase):
    file_path: str
    original_filename: str

class DocumentResponse(DocumentBase):
    id: int
    user_id: int
    file_path: str
    original_filename: str
    uploaded_at: datetime
    processed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class DocumentDetail(DocumentResponse):
    raw_content: Optional[str] = None