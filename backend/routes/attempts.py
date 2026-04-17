from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.profiling_service import ProfilingService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/attempts", tags=["attempts"])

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

# Request schemas
class RecordAttemptRequest(BaseModel):
    concept_id: int
    is_correct: bool
    accuracy: float
    confidence: Optional[float] = None
    time_spent: Optional[int] = None
    response_time: Optional[int] = None
    problem_type: Optional[str] = "multiple_choice"
    difficulty_level: Optional[int] = 1
    learning_style_used: Optional[str] = None
    interest_context: Optional[str] = None

@router.post("/record")
def record_attempt(
    attempt_data: RecordAttemptRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Record a user's attempt and update their learning profile"""
    user = get_current_user(token, db)
    
    try:
        # Record the attempt
        attempt = ProfilingService.record_attempt(
            db=db,
            user_id=user.id,
            concept_id=attempt_data.concept_id,
            is_correct=attempt_data.is_correct,
            accuracy=attempt_data.accuracy,
            confidence=attempt_data.confidence,
            time_spent=attempt_data.time_spent,
            response_time=attempt_data.response_time,
            problem_type=attempt_data.problem_type,
            difficulty_level=attempt_data.difficulty_level,
            learning_style_used=attempt_data.learning_style_used,
            interest_context=attempt_data.interest_context,
        )
        
        # Get updated profile
        profile = ProfilingService.get_profile(db, user.id)
        
        # Check if strategy should switch
        strategy_switch = ProfilingService.should_switch_strategy(db, user.id)
        
        return {
            "success": True,
            "message": "Attempt recorded",
            "attempt_id": attempt.id,
            "profile": profile,
            "strategy_recommendation": strategy_switch,
        }
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/profile")
def get_learning_profile(token: str = None, db: Session = Depends(get_db)):
    """Get current user's learning profile"""
    user = get_current_user(token, db)
    
    profile = ProfilingService.get_profile(db, user.id)
    
    return {
        "success": True,
        "profile": profile,
    }

@router.get("/check-strategy")
def check_strategy(token: str = None, db: Session = Depends(get_db)):
    """Check if user needs strategy switch (frustrated or bored)"""
    user = get_current_user(token, db)
    
    recommendation = ProfilingService.should_switch_strategy(db, user.id)
    
    return {
        "success": True,
        "recommendation": recommendation,
    }

@router.get("/history")
def get_attempt_history(
    limit: int = 20,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get user's recent attempt history"""
    user = get_current_user(token, db)
    
    from backend.models.attempt import Attempt
    attempts = db.query(Attempt).filter(
        Attempt.user_id == user.id
    ).order_by(Attempt.created_at.desc()).limit(limit).all()
    
    return {
        "success": True,
        "attempts": [
            {
                "id": a.id,
                "concept_id": a.concept_id,
                "is_correct": a.is_correct,
                "accuracy": a.accuracy,
                "difficulty": a.difficulty_level,
                "learning_style": a.learning_style_used,
                "created_at": a.created_at,
            }
            for a in attempts
        ]
    }