from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ConceptBase(BaseModel):
    concept_name: str
    definition: Optional[str] = None

class ConceptCreate(ConceptBase):
    pass

class ConceptResponse(ConceptBase):
    id: int
    user_id: int
    document_id: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class ConceptDetail(ConceptResponse):
    pass