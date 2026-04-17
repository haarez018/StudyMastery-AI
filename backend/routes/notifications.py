from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.notification_service import NotificationService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/notifications", tags=["notifications"])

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

class NotificationPreferencesRequest(BaseModel):
    learning_reminders: Optional[bool] = True
    achievement_notifications: Optional[bool] = True
    daily_goals: Optional[bool] = True
    email_notifications: Optional[bool] = True

@router.get("/learning-reminder")
def get_learning_reminder(
    days_since_activity: int = 1,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get personalized learning reminder"""
    user = get_current_user(token, db)
    
    result = NotificationService.generate_learning_reminder(
        user.full_name, days_since_activity
    )
    
    return {
        "success": True,
        "notification": result,
    }

@router.get("/achievement/{achievement_name}")
def get_achievement_notification(
    achievement_name: str,
    achievement_icon: str = "🏆",
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get achievement notification"""
    user = get_current_user(token, db)
    
    result = NotificationService.generate_achievement_notification(
        achievement_name, achievement_icon
    )
    
    return {
        "success": True,
        "notification": result,
    }

@router.get("/milestone/{milestone}")
def get_milestone_notification(
    milestone: str,
    progress: int = 50,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get milestone notification"""
    user = get_current_user(token, db)
    
    result = NotificationService.generate_milestone_notification(
        milestone, progress
    )
    
    return {
        "success": True,
        "notification": result,
    }

@router.get("/daily-goal")
def get_daily_goal_notification(
    goal_minutes: int = 30,
    completed_minutes: int = 15,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get daily goal progress notification"""
    user = get_current_user(token, db)
    
    result = NotificationService.generate_daily_goal_notification(
        goal_minutes, completed_minutes
    )
    
    return {
        "success": True,
        "notification": result,
    }

@router.get("/streak/{current_streak}")
def get_streak_notification(
    current_streak: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get streak notification"""
    user = get_current_user(token, db)
    
    result = NotificationService.generate_streak_notification(current_streak)
    
    return {
        "success": True,
        "notification": result,
    }

@router.get("/mastery/{concept_name}")
def get_mastery_notification(
    concept_name: str,
    mastery_percentage: int = 90,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get concept mastery notification"""
    user = get_current_user(token, db)
    
    result = NotificationService.generate_concept_mastery_notification(
        concept_name, mastery_percentage
    )
    
    return {
        "success": True,
        "notification": result,
    }

@router.get("/career-insight")
def get_career_insight_notification(
    concept: str,
    career: str,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get career-related insight notification"""
    user = get_current_user(token, db)
    
    result = NotificationService.generate_career_insight_notification(
        concept, career
    )
    
    return {
        "success": True,
        "notification": result,
    }

@router.get("/simulation-available/{concept_name}")
def get_simulation_available_notification(
    concept_name: str,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get simulation available notification"""
    user = get_current_user(token, db)
    
    result = NotificationService.generate_simulation_available_notification(
        concept_name
    )
    
    return {
        "success": True,
        "notification": result,
    }

@router.get("/preferences")
def get_notification_preferences(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get user notification preferences"""
    user = get_current_user(token, db)
    
    result = NotificationService.get_notification_preferences()
    
    return {
        "success": True,
        "preferences": result,
    }

@router.put("/preferences")
def update_notification_preferences(
    request: NotificationPreferencesRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Update notification preferences"""
    user = get_current_user(token, db)
    
    return {
        "success": True,
        "message": "Preferences updated",
        "preferences": request,
    }

@router.get("/scheduled")
def get_scheduled_notifications(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get scheduled notifications"""
    user = get_current_user(token, db)
    
    result = NotificationService.schedule_notifications(user.id)
    
    return {
        "success": True,
        "scheduled": result,
    }