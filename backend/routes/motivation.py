from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.motivation_system import MotivationSystem
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/motivation", tags=["motivation"])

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

class CheckAchievementRequest(BaseModel):
    achievement_type: str

@router.get("/user-stats")
def get_user_stats(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get user gamification stats"""
    user = get_current_user(token, db)
    
    result = MotivationSystem.get_user_stats(db, user.id)
    
    return {
        "success": True,
        "stats": result,
    }

@router.post("/check-achievement")
def check_achievement(
    request: CheckAchievementRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Check if achievement is unlocked"""
    user = get_current_user(token, db)
    
    result = MotivationSystem.check_achievement_unlocked(
        db, user.id, request.achievement_type
    )
    
    return {
        "success": True,
        "achievement": result,
    }

@router.get("/daily-challenge")
def get_daily_challenge(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get daily learning challenge"""
    user = get_current_user(token, db)
    
    result = MotivationSystem.get_daily_challenge(db, user.id)
    
    return {
        "success": True,
        "challenge": result,
    }

@router.get("/celebration/{achievement_type}")
def get_celebration_message(
    achievement_type: str,
    points: Optional[int] = 0,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get celebration message"""
    user = get_current_user(token, db)
    
    result = MotivationSystem.generate_celebration_message(
        achievement_type, points
    )
    
    return {
        "success": True,
        "celebration": result,
    }

@router.get("/leaderboard")
def get_leaderboard(
    limit: int = 10,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get global leaderboard"""
    user = get_current_user(token, db)
    
    result = MotivationSystem.get_leaderboard(db, limit)
    
    return {
        "success": True,
        "leaderboard": result,
    }

@router.get("/motivation-boost")
def get_motivation_boost(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get personalized motivation message"""
    user = get_current_user(token, db)
    
    stats = MotivationSystem.get_user_stats(db, user.id)
    accuracy = stats.get("accuracy_percentage", 50) / 100
    
    result = MotivationSystem.get_motivation_boost(accuracy)
    
    return {
        "success": True,
        "motivation": result,
    }

@router.get("/all-achievements")
def get_all_achievements():
    """Get all available achievements"""
    return {
        "success": True,
        "achievements": [
            {
                "id": "first_attempt",
                "name": "First Step",
                "description": "Complete your first problem",
                "icon": "🎯",
            },
            {
                "id": "five_attempts",
                "name": "Getting Started",
                "description": "Complete 5 problems",
                "icon": "⭐",
            },
            {
                "id": "ten_attempts",
                "name": "Building Momentum",
                "description": "Complete 10 problems",
                "icon": "🚀",
            },
            {
                "id": "perfect_score",
                "name": "Perfect!",
                "description": "Get 100% on a problem",
                "icon": "💯",
            },
            {
                "id": "streak_five",
                "name": "On Fire!",
                "description": "5 correct answers in a row",
                "icon": "🔥",
            },
            {
                "id": "high_accuracy",
                "name": "Accuracy Master",
                "description": "Maintain 90%+ accuracy",
                "icon": "🎓",
            },
            {
                "id": "consistent_learner",
                "name": "Consistent",
                "description": "Learn 7 days in a row",
                "icon": "📅",
            },
        ]
    }

@router.get("/gamification-settings")
def get_gamification_settings():
    """Get gamification feature settings"""
    return {
        "success": True,
        "settings": {
            "points_enabled": True,
            "levels_enabled": True,
            "achievements_enabled": True,
            "leaderboard_enabled": True,
            "daily_challenges_enabled": True,
            "streaks_enabled": True,
            "badges_enabled": True,
        }
    }