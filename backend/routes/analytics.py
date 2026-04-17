from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.analytics_service import AnalyticsService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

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

@router.get("/heatmap")
def get_learning_heatmap(
    days: int = 30,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get learning activity heatmap"""
    user = get_current_user(token, db)
    
    result = AnalyticsService.get_learning_heatmap(db, user.id, days)
    
    return {
        "success": True,
        "heatmap": result,
    }

@router.get("/mastery-matrix")
def get_mastery_matrix(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get concept mastery status for all concepts"""
    user = get_current_user(token, db)
    
    result = AnalyticsService.get_concept_mastery_matrix(db, user.id)
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "mastery": result,
    }

@router.get("/trends")
def get_learning_trends(
    days: int = 30,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get learning trends and patterns"""
    user = get_current_user(token, db)
    
    result = AnalyticsService.get_learning_trends(db, user.id, days)
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "trends": result,
    }

@router.get("/style-effectiveness")
def get_style_effectiveness(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get effectiveness of different learning styles"""
    user = get_current_user(token, db)
    
    result = AnalyticsService.get_learning_style_effectiveness(db, user.id)
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "effectiveness": result,
    }

@router.get("/time-analytics")
def get_time_analytics(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get time spent learning analytics"""
    user = get_current_user(token, db)
    
    result = AnalyticsService.get_time_analytics(db, user.id)
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "time_data": result,
    }

@router.get("/comprehensive-dashboard")
def get_comprehensive_dashboard(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get complete analytics dashboard"""
    user = get_current_user(token, db)
    
    result = AnalyticsService.get_comprehensive_dashboard(db, user.id)
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not generate dashboard")
    
    return {
        "success": True,
        "dashboard": result["dashboard"],
        "generated_at": result["generated_at"],
    }

@router.get("/growth-insights")
def get_growth_insights(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get insights about learning growth"""
    user = get_current_user(token, db)
    
    result = AnalyticsService.get_growth_insights(db, user.id)
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "insights": result,
    }

@router.get("/export")
def export_analytics(
    format: str = "json",
    token: str = None,
    db: Session = Depends(get_db)
):
    """Export analytics data"""
    user = get_current_user(token, db)
    
    result = AnalyticsService.get_comprehensive_dashboard(db, user.id)
    
    return {
        "success": True,
        "data": result["dashboard"],
        "format": format,
        "message": f"Analytics exported as {format}",
    }