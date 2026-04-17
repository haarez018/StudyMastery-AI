from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.scheduling_service import SchedulingService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/scheduling", tags=["scheduling"])

def get_current_user(token: str = None, db: Session = Depends(get_db)) -> User:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No token")
    email = decode_token(token)
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = AuthService.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

class GenerateScheduleRequest(BaseModel):
    hours_per_week: Optional[int] = 5

@router.get("/optimal-times")
def get_optimal_times(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get optimal learning times"""
    user = get_current_user(token, db)
    result = SchedulingService.detect_optimal_learning_times(db, user.id)
    return {"success": True, "optimal_times": result}

@router.post("/generate-schedule")
def generate_schedule(
    request: GenerateScheduleRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate personalized weekly schedule"""
    user = get_current_user(token, db)
    service = SchedulingService()
    result = service.generate_personalized_schedule(db, user.id, request.hours_per_week)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "schedule": result["schedule"]}

@router.get("/daily-goal")
def get_daily_goal(
    hours_per_week: int = 5,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Calculate daily learning goal"""
    user = get_current_user(token, db)
    result = SchedulingService.calculate_daily_goal(db, user.id, hours_per_week)
    return {"success": True, "goal": result}

@router.get("/today-sessions")
def get_today_sessions(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get today's recommended sessions"""
    user = get_current_user(token, db)
    service = SchedulingService()
    result = service.generate_session_suggestions(db, user.id)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "sessions": result["suggestions"]}

@router.get("/consistency")
def get_consistency(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Track learning consistency"""
    user = get_current_user(token, db)
    result = SchedulingService.track_consistency(db, user.id)
    return {"success": True, "consistency": result}

@router.post("/reminder/{user_id}")
def send_reminder(
    user_id: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Send learning reminder"""
    user = get_current_user(token, db)
    result = SchedulingService.send_learning_reminder(user.id)
    return {"success": True, "reminder": result}

@router.get("/available-slots")
def get_available_slots(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get available learning slots"""
    user = get_current_user(token, db)
    result = SchedulingService.detect_available_slots({})
    return {"success": True, "slots": result}