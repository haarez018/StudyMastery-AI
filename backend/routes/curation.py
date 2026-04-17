from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.content_curation_service import ContentCurationService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/curation", tags=["curation"])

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

@router.get("/daily-plan")
def get_daily_learning_plan(
    max_concepts: int = 3,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get curated daily learning plan"""
    user = get_current_user(token, db)
    
    result = ContentCurationService.curate_daily_learning_plan(
        db, user.id, max_concepts
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "plan": result,
    }

@router.get("/focused-view")
def get_focused_learning_view(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get simplified single-focus learning view"""
    user = get_current_user(token, db)
    
    result = ContentCurationService.get_focused_learning_view(db, user.id)
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "focused_view": result,
    }

@router.get("/recommended-order")
def get_recommended_learning_order(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get recommended concept learning order"""
    user = get_current_user(token, db)
    
    result = ContentCurationService.recommend_content_order(db, user.id)
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "learning_order": result,
    }

@router.get("/reduce-overwhelm")
def reduce_cognitive_load(
    daily_concepts: int = 1,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get simplified view to reduce overwhelm"""
    user = get_current_user(token, db)
    
    result = ContentCurationService.reduce_cognitive_load(
        db, user.id, daily_concepts
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "simplified_view": result,
    }

@router.get("/concept-priority/{concept_id}")
def get_concept_priority(
    concept_id: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get priority score for a concept"""
    user = get_current_user(token, db)
    
    priority = ContentCurationService.calculate_concept_priority(
        db, user.id, concept_id
    )
    
    return {
        "success": True,
        "priority": priority,
    }

@router.get("/curation-settings")
def get_curation_settings():
    """Get content curation settings"""
    return {
        "success": True,
        "settings": {
            "max_daily_concepts": 3,
            "overwhelm_reduction_enabled": True,
            "smart_ordering_enabled": True,
            "personalized_sequencing_enabled": True,
            "cognitive_load_management": "adaptive",
        }
    }