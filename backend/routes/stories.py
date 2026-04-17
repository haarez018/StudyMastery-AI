from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.story_generator import StoryGenerator
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/stories", tags=["stories"])

def get_current_user(token: str = None, db: Session = Depends(get_db)) -> User:
    """Get current user from token"""
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No token provided")
    
    email = decode_token(token)
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    user = AuthService.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    return user

class GenerateStoryRequest(BaseModel):
    concept: str
    definition: Optional[str] = None
    story_type: Optional[str] = "heist"
    interest: Optional[str] = None
    learning_style: Optional[str] = "emotional"

class GenerateJourneyRequest(BaseModel):
    concept: str
    definition: Optional[str] = None
    interest: Optional[str] = None

@router.post("/generate")
def generate_story(
    request: GenerateStoryRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate a story-wrapped explanation of a concept"""
    user = get_current_user(token, db)
    
    generator = StoryGenerator()
    result = generator.generate_story_narrative(
        concept=request.concept,
        definition=request.definition,
        story_type=request.story_type,
        interest=request.interest,
        learning_style=request.learning_style,
    )
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "story_type": result["story_type"],
        "story": result["story"],
    }

@router.post("/generate-multiple")
def generate_multiple_stories(
    request: GenerateStoryRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate the same concept in multiple story formats"""
    user = get_current_user(token, db)
    
    generator = StoryGenerator()
    result = generator.generate_multiple_story_versions(
        concept=request.concept,
        definition=request.definition,
        interest=request.interest,
        learning_style=request.learning_style,
    )
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "concept": result["concept"],
        "versions_generated": result["story_versions"],
        "stories": result["stories"],
    }

@router.post("/generate-journey")
def generate_learning_journey(
    request: GenerateJourneyRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate a complete 5-act learning journey"""
    user = get_current_user(token, db)
    
    generator = StoryGenerator()
    result = generator.generate_learning_journey(
        concept=request.concept,
        definition=request.definition,
        interest=request.interest,
    )
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "journey": result["journey"],
    }

@router.post("/adapt-to-style")
def adapt_story_to_style(
    concept: str,
    story_text: str,
    learning_style: str,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Adapt a story to match a specific learning style"""
    user = get_current_user(token, db)
    
    generator = StoryGenerator()
    result = generator.adapt_story_to_learning_style(
        story=story_text,
        learning_style=learning_style,
    )
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "concept": concept,
        "original_style": result["original_style"],
        "adapted_style": result["adapted_style"],
        "adapted_story": result["adapted_story"],
    }

@router.get("/story-types")
def get_story_types():
    """Get available story types"""
    return {
        "success": True,
        "story_types": {
            "heist": "A clever heist/theft story where the concept is the 'robbery'",
            "adventure": "An epic adventure/quest where the concept is the journey",
            "mystery": "A mystery to solve where the concept is the clue",
            "character_arc": "A character transformation where the concept enables change",
            "origin_story": "The origin story of how something came to be",
            "battle": "A conflict/battle where the concept is the weapon or strategy",
        }
    }