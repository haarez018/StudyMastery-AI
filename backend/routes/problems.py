from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.problem_generator import ProblemGenerator
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/problems", tags=["problems"])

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

class GenerateProblemRequest(BaseModel):
    concept: str
    difficulty: Optional[int] = 2
    interest: Optional[str] = None

class GenerateSequenceRequest(BaseModel):
    concept: str
    interest: Optional[str] = None

@router.post("/generate")
def generate_problem(
    request: GenerateProblemRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate a single problem tailored to user"""
    user = get_current_user(token, db)
    
    generator = ProblemGenerator()
    result = generator.generate_problem(
        db=db,
        user_id=user.id,
        concept=request.concept,
        difficulty=request.difficulty,
        interest=request.interest,
    )
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "problem": result["problem"],
    }

@router.post("/generate-multiple")
def generate_multiple_problems(
    request: GenerateProblemRequest,
    count: int = 3,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate multiple problems for practice"""
    user = get_current_user(token, db)
    
    generator = ProblemGenerator()
    result = generator.generate_multiple_problems(
        db=db,
        user_id=user.id,
        concept=request.concept,
        count=count,
        difficulty=request.difficulty,
        interest=request.interest,
    )
    
    return {
        "success": True,
        "problems_generated": result["problems_generated"],
        "problems": result["problems"],
    }

@router.post("/generate-sequence")
def generate_adaptive_sequence(
    request: GenerateSequenceRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate adaptive problem sequence (increasing difficulty)"""
    user = get_current_user(token, db)
    
    generator = ProblemGenerator()
    result = generator.generate_adaptive_sequence(
        db=db,
        user_id=user.id,
        concept=request.concept,
        interest=request.interest,
    )
    
    return result

@router.get("/difficulty-recommendation/{recent_accuracy}")
def get_difficulty_recommendation(
    recent_accuracy: float,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get recommended difficulty based on recent performance"""
    user = get_current_user(token, db)
    
    from backend.models.learning_profile import LearningProfile
    profile = db.query(LearningProfile).filter(LearningProfile.user_id == user.id).first()
    
    if not profile:
        current_difficulty = 2
    else:
        current_difficulty = int(profile.preferred_difficulty)
    
    generator = ProblemGenerator()
    recommended = generator.adjust_difficulty(
        db=db,
        user_id=user.id,
        concept="any",
        current_difficulty=current_difficulty,
        recent_accuracy=recent_accuracy,
    )
    
    return {
        "success": True,
        "current_difficulty": current_difficulty,
        "recommended_difficulty": recommended,
        "recommendation": (
            "Increase difficulty - you're doing great!" if recommended > current_difficulty
            else "Decrease difficulty - need more practice" if recommended < current_difficulty
            else "Keep current difficulty"
        ),
    }