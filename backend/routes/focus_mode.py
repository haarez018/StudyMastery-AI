from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.focus_mode_service import FocusModeService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/focus", tags=["focus-mode"])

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

class StartSessionRequest(BaseModel):
    duration_minutes: Optional[int] = 25

class PomodoroRequest(BaseModel):
    work_minutes: Optional[int] = 25
    break_minutes: Optional[int] = 5

@router.post("/start-session")
def start_focus_session(
    request: StartSessionRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Start deep focus session"""
    user = get_current_user(token, db)
    result = FocusModeService.start_focus_session(user.id, request.duration_minutes)
    return {"success": True, "session": result}

@router.get("/ambient-sounds")
def get_ambient_sounds(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get available ambient sounds"""
    user = get_current_user(token, db)
    result = FocusModeService.get_ambient_sounds()
    return {"success": True, "sounds": result}

@router.post("/enable-pomodoro")
def enable_pomodoro(
    request: PomodoroRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Enable Pomodoro timer"""
    user = get_current_user(token, db)
    result = FocusModeService.enable_pomodoro(request.work_minutes, request.break_minutes)
    return {"success": True, "pomodoro": result}

@router.post("/block-distractions")
def block_distractions(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Enable distraction blocker"""
    user = get_current_user(token, db)
    result = FocusModeService.block_distractions()
    return {"success": True, "blocker": result}

@router.get("/session-stats/{session_id}")
def get_session_stats(
    session_id: str,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get focus session statistics"""
    user = get_current_user(token, db)
    result = FocusModeService.get_focus_stats(session_id)
    return {"success": True, "stats": result}

@router.post("/end-session/{session_id}")
def end_focus_session(
    session_id: str,
    token: str = None,
    db: Session = Depends(get_db)
):
    """End focus session"""
    user = get_current_user(token, db)
    result = FocusModeService.end_focus_session(session_id)
    return {"success": True, "summary": result}

@router.get("/focus-settings")
def get_focus_settings(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get focus mode settings"""
    user = get_current_user(token, db)
    return {
        "success": True,
        "settings": {
            "fullscreen_available": True,
            "pomodoro_available": True,
            "distraction_blocker_available": True,
            "ambient_sounds_available": True,
            "dark_mode_available": True,
        }
    }