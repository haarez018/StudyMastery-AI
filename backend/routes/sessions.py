from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.engagement_service import EngagementService
from backend.utils.security import decode_token
import uuid

router = APIRouter(prefix="/api/sessions", tags=["sessions"])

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

class SessionRequest(BaseModel):
    session_id: Optional[str] = None
    current_format: Optional[str] = None

@router.post("/start")
def start_session(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Start a new study session"""
    user = get_current_user(token, db)
    
    session_id = str(uuid.uuid4())
    
    return {
        "success": True,
        "session_id": session_id,
        "user_id": user.id,
        "message": "Session started! Let's learn!",
        "initial_format": "reading",
    }

@router.get("/next-format")
def get_next_format(
    current_format: Optional[str] = None,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get next format to switch to"""
    user = get_current_user(token, db)
    
    next_format = EngagementService.get_next_format(db, user.id, current_format)
    
    return {
        "success": True,
        "format_switch": next_format,
    }

@router.get("/progress")
def get_session_progress(
    session_id: Optional[str] = None,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get progress in current session"""
    user = get_current_user(token, db)
    
    progress = EngagementService.track_session_progress(db, user.id, session_id)
    
    return {
        "success": True,
        "progress": progress,
    }

@router.get("/engagement-score")
def get_engagement_score(
    days: Optional[int] = 7,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get engagement score"""
    user = get_current_user(token, db)
    
    score = EngagementService.calculate_engagement_score(db, user.id, days)
    
    return {
        "success": True,
        "engagement": score,
    }

@router.get("/achievements")
def get_achievements(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get earned achievements"""
    user = get_current_user(token, db)
    
    achievements = EngagementService.get_earned_achievements(db, user.id)
    
    return {
        "success": True,
        "achievements": achievements,
    }

@router.post("/celebrate")
def celebrate_session(
    accuracy: float,
    attempts: int,
    concepts: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate celebration message at session end"""
    user = get_current_user(token, db)
    
    celebration = EngagementService.generate_celebration_message(accuracy, attempts, concepts)
    
    return {
        "success": True,
        "celebration": celebration,
    }

@router.get("/recommendations")
def get_recommendations(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get personalized recommendations"""
    user = get_current_user(token, db)
    
    recommendations = EngagementService.get_engagement_recommendations(db, user.id)
    
    return {
        "success": True,
        "recommendations": recommendations,
    }

@router.get("/available-formats")
def get_available_formats():
    """Get list of available learning formats"""
    return {
        "success": True,
        "formats": EngagementService.FORMATS,
        "descriptions": {
            "reading": "Text-based explanation with visuals",
            "problems": "Practice problems with immediate feedback",
            "video": "Video explanation and demonstration",
            "project": "Hands-on project-based learning",
            "game": "Gamified quiz and challenges",
            "story": "Narrative-based learning",
        }
    }

@router.get("/leaderboard")
def get_leaderboard(
    limit: Optional[int] = 10,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get engagement leaderboard (optional gamification)"""
    user = get_current_user(token, db)
    
    # This would be populated from actual user data
    # For now, return template
    return {
        "success": True,
        "leaderboard": [
            {
                "rank": 1,
                "username": "TopLearner",
                "engagement_score": 95,
                "achievements": 8,
            },
            {
                "rank": 2,
                "username": "Studious",
                "engagement_score": 87,
                "achievements": 7,
            },
        ],
        "your_rank": "Not ranked yet - keep learning!",
    }