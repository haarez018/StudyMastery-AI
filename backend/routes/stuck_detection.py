from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.stuck_detection_service import StuckDetectionService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/stuck", tags=["stuck-detection"])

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

class DetectStrugglingRequest(BaseModel):
    concept_id: int

class MicroHintRequest(BaseModel):
    concept: str
    problem: str
    student_answer: Optional[str] = None

class StrategyChangeRequest(BaseModel):
    concept: str
    current_strategy: str

@router.post("/detect-struggling/{concept_id}")
def detect_struggling(
    concept_id: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Detect if student is struggling"""
    user = get_current_user(token, db)
    result = StuckDetectionService.detect_struggling(db, user.id, concept_id)
    return {"success": True, "detection": result}

@router.post("/get-hint")
def get_micro_hint(
    request: MicroHintRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get a micro-hint to help"""
    user = get_current_user(token, db)
    service = StuckDetectionService()
    result = service.generate_micro_hint(request.concept, request.problem, request.student_answer)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "hint": result["hint"]}

@router.post("/escalate-mentor/{concept_id}")
def escalate_to_mentor(
    concept_id: int,
    problem_description: str = None,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Escalate to mentor"""
    user = get_current_user(token, db)
    result = StuckDetectionService.escalate_to_mentor(user.id, concept_id, problem_description or "")
    return {"success": True, "request": result}

@router.get("/similar-problems/{concept_id}")
def find_similar_problems(
    concept_id: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Find similar problems"""
    user = get_current_user(token, db)
    result = StuckDetectionService.find_similar_problems(db, user.id, concept_id)
    return {"success": True, "problems": result}

@router.post("/change-strategy")
def get_strategy_change(
    request: StrategyChangeRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get different learning strategy"""
    user = get_current_user(token, db)
    service = StuckDetectionService()
    result = service.provide_strategy_change(request.concept, request.current_strategy)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "strategy": result["strategy"]}

@router.get("/help-summary/{concept_id}")
def get_help_summary(
    concept_id: int,
    frustration_level: str = "medium",
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get help summary"""
    user = get_current_user(token, db)
    result = StuckDetectionService.get_help_summary(True, frustration_level)
    return {"success": True, "summary": result}