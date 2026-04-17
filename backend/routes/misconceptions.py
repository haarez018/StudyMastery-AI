from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.models.attempt import Attempt
from backend.models.concept import Concept
from backend.services.auth_service import AuthService
from backend.services.misconception_detector import MisconceptionDetector
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/misconceptions", tags=["misconceptions"])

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

class IdentifyMisconceptionRequest(BaseModel):
    concept: str
    concept_definition: str
    error_pattern: str
    user_responses: List[str]
    correct_responses: List[str]

class GenerateSurgicalFixRequest(BaseModel):
    concept: str
    concept_definition: str
    misconception: str
    user_age_group: Optional[str] = "teenager"

class GenerateVerificationRequest(BaseModel):
    concept: str
    misconception: str
    correct_understanding: str
    count: Optional[int] = 3

@router.get("/analyze/{concept_id}")
def analyze_error_patterns(
    concept_id: int,
    recent_attempts: Optional[int] = 5,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Analyze error patterns for a concept"""
    user = get_current_user(token, db)
    
    detector = MisconceptionDetector()
    result = detector.analyze_error_patterns(db, user.id, concept_id, recent_attempts)
    
    return {
        "success": True,
        "analysis": result,
    }

@router.post("/identify")
def identify_misconception(
    request: IdentifyMisconceptionRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Identify the specific misconception"""
    user = get_current_user(token, db)
    
    detector = MisconceptionDetector()
    result = detector.identify_misconception(
        concept=request.concept,
        concept_definition=request.concept_definition,
        error_pattern=request.error_pattern,
        user_responses=request.user_responses,
        correct_responses=request.correct_responses,
    )
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "misconception": result["misconception"],
    }

@router.post("/generate-fix")
def generate_surgical_fix(
    request: GenerateSurgicalFixRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate surgical intervention to fix misconception"""
    user = get_current_user(token, db)
    
    detector = MisconceptionDetector()
    result = detector.generate_surgical_fix(
        concept=request.concept,
        concept_definition=request.concept_definition,
        misconception=request.misconception,
        user_age_group=request.user_age_group,
    )
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "surgical_fix": result["fix"],
    }

@router.post("/generate-verification")
def generate_verification_problems(
    request: GenerateVerificationRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate problems to verify misconception is fixed"""
    user = get_current_user(token, db)
    
    detector = MisconceptionDetector()
    result = detector.generate_verification_problems(
        concept=request.concept,
        misconception=request.misconception,
        correct_understanding=request.correct_understanding,
        count=request.count,
    )
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "verification_problems": result["problems"],
    }

@router.get("/check-fixed/{concept_id}")
def check_misconception_fixed(
    concept_id: int,
    recent_attempts: Optional[int] = 3,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Check if misconception has been fixed"""
    user = get_current_user(token, db)
    
    detector = MisconceptionDetector()
    result = detector.check_misconception_fixed(db, user.id, concept_id, recent_attempts)
    
    return {
        "success": True,
        "result": result,
    }

@router.get("/common-misconceptions/{concept_id}")
def get_common_misconceptions(
    concept_id: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get common misconceptions for a concept"""
    user = get_current_user(token, db)
    
    # Get concept info
    concept = db.query(Concept).filter(Concept.id == concept_id).first()
    if not concept:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Concept not found")
    
    # This would be populated from a database of common misconceptions
    # For now, return a template
    return {
        "success": True,
        "concept": concept.concept_name,
        "common_misconceptions": [
            {
                "misconception": "Students often confuse this concept with...",
                "why_common": "Because of similar terminology",
                "fix": "Here's how to correct it",
            }
        ],
    }