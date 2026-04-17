from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.assessment_service import AssessmentService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/assessment", tags=["assessment"])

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

@router.get("/mastery/{concept_id}")
def get_mastery_level(
    concept_id: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get mastery level for a specific concept"""
    user = get_current_user(token, db)
    
    mastery = AssessmentService.calculate_mastery_level(db, user.id, concept_id)
    
    return {
        "success": True,
        "mastery": mastery,
    }

@router.get("/retention/{concept_id}")
def get_retention_prediction(
    concept_id: int,
    days_ahead: Optional[int] = 7,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Predict retention for a concept"""
    user = get_current_user(token, db)
    
    retention = AssessmentService.predict_retention(db, user.id, concept_id, days_ahead)
    
    return {
        "success": True,
        "retention": retention,
    }

@router.post("/exam-prediction")
def predict_exam_performance(
    concept_ids: Optional[List[int]] = None,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Predict exam performance"""
    user = get_current_user(token, db)
    
    prediction = AssessmentService.predict_exam_performance(db, user.id, concept_ids)
    
    return {
        "success": True,
        "exam_prediction": prediction,
    }

@router.get("/dashboard")
def get_knowledge_dashboard(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get complete knowledge dashboard"""
    user = get_current_user(token, db)
    
    dashboard = AssessmentService.get_knowledge_dashboard(db, user.id)
    
    return {
        "success": True,
        "dashboard": dashboard,
    }

@router.get("/weak-areas")
def identify_weak_areas(
    threshold: Optional[int] = 50,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Identify weak areas"""
    user = get_current_user(token, db)
    
    weak_areas = AssessmentService.identify_weak_areas(db, user.id, threshold)
    
    return {
        "success": True,
        "weak_areas": weak_areas,
    }

@router.get("/progress")
def get_progress_report(
    days: Optional[int] = 7,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get progress report"""
    user = get_current_user(token, db)
    
    progress = AssessmentService.get_progress_report(db, user.id, days)
    
    return {
        "success": True,
        "progress": progress,
    }

@router.get("/comprehensive-report")
def get_comprehensive_report(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get comprehensive assessment report"""
    user = get_current_user(token, db)
    
    dashboard = AssessmentService.get_knowledge_dashboard(db, user.id)
    weak_areas = AssessmentService.identify_weak_areas(db, user.id)
    progress = AssessmentService.get_progress_report(db, user.id, days=7)
    
    return {
        "success": True,
        "comprehensive_report": {
            "dashboard": dashboard,
            "weak_areas": weak_areas,
            "progress": progress,
            "report_type": "comprehensive",
        }
    }