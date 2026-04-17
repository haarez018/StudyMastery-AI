from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.career_guidance_service import CareerGuidanceService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/career", tags=["career"])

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

class ConceptToCareerRequest(BaseModel):
    concept: str
    concept_definition: Optional[str] = None

class CareerNarrativeRequest(BaseModel):
    concept: str
    student_interests: Optional[List[str]] = None

class LearningPathForCareerRequest(BaseModel):
    target_career: str
    current_skills: Optional[List[str]] = None

class CareerMatchRequest(BaseModel):
    student_interests: List[str]
    student_strengths: List[str]
    target_career: str

class MotivationMessageRequest(BaseModel):
    concept: str
    target_career: Optional[str] = None
    student_name: Optional[str] = None

@router.post("/concept-to-careers")
def map_concept_to_careers(
    request: ConceptToCareerRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Map a concept to relevant careers"""
    user = get_current_user(token, db)
    
    service = CareerGuidanceService()
    result = service.map_concept_to_careers(
        concept=request.concept,
        concept_definition=request.concept_definition,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "careers": result["careers"],
    }

@router.post("/narrative")
def generate_career_narrative(
    request: CareerNarrativeRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate inspiring career narrative"""
    user = get_current_user(token, db)
    
    service = CareerGuidanceService()
    result = service.generate_career_narrative(
        concept=request.concept,
        student_interests=request.student_interests,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "narrative": result["narrative"],
    }

@router.post("/learning-path")
def suggest_learning_path(
    request: LearningPathForCareerRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get learning path for target career"""
    user = get_current_user(token, db)
    
    service = CareerGuidanceService()
    result = service.suggest_learning_path_for_career(
        target_career=request.target_career,
        current_skills=request.current_skills,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "roadmap": result["roadmap"],
    }

@router.post("/match-score")
def calculate_career_match(
    request: CareerMatchRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Calculate career match score"""
    user = get_current_user(token, db)
    
    service = CareerGuidanceService()
    result = service.calculate_career_match_score(
        student_interests=request.student_interests,
        student_strengths=request.student_strengths,
        target_career=request.target_career,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "match": result["match"],
    }

@router.get("/industry-insights/{industry}")
def get_industry_insights(
    industry: str,
    concept: Optional[str] = None,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get insights about an industry"""
    user = get_current_user(token, db)
    
    service = CareerGuidanceService()
    result = service.get_industry_insights(
        industry=industry,
        concept=concept,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "insights": result["industry_insights"],
    }

@router.post("/motivation-message")
def get_motivation_message(
    request: MotivationMessageRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate personalized motivation message"""
    user = get_current_user(token, db)
    
    service = CareerGuidanceService()
    result = service.generate_learning_motivation_message(
        concept=request.concept,
        target_career=request.target_career,
        student_name=request.student_name,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "motivation": result["motivation"],
    }

@router.get("/popular-careers")
def get_popular_careers():
    """Get list of popular career paths"""
    return {
        "success": True,
        "careers": {
            "technology": ["Software Engineer", "Data Scientist", "AI/ML Engineer", "DevOps Engineer"],
            "business": ["Business Analyst", "Product Manager", "Management Consultant", "Finance Manager"],
            "healthcare": ["Doctor", "Nurse", "Pharmacist", "Health Data Analyst"],
            "creative": ["UX/UI Designer", "Content Creator", "Marketing Manager", "Brand Strategist"],
            "science": ["Research Scientist", "Biologist", "Physicist", "Environmental Scientist"],
            "engineering": ["Civil Engineer", "Electrical Engineer", "Mechanical Engineer", "Systems Engineer"],
        }
    }