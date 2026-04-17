from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.adaptive_pathways_service import AdaptivePathwaysService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/pathways", tags=["pathways"])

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

class GeneratePathwayRequest(BaseModel):
    learning_style: Optional[str] = None
    num_concepts: Optional[int] = 5

@router.post("/generate")
def generate_custom_pathway(
    request: GeneratePathwayRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate personalized learning pathway"""
    user = get_current_user(token, db)
    
    service = AdaptivePathwaysService()
    result = service.generate_custom_pathway(
        db,
        user.id,
        learning_style=request.learning_style,
        num_concepts=request.num_concepts,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
    
    return {
        "success": True,
        "pathway": result,
    }

@router.get("/recommend-next")
def recommend_next_concept(
    current_concept_id: Optional[int] = None,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get recommendation for next concept to learn"""
    user = get_current_user(token, db)
    
    recommendation = AdaptivePathwaysService.recommend_next_concept(
        db, user.id, current_concept_id
    )
    
    return {
        "success": True,
        "recommendation": recommendation,
    }

@router.get("/readiness/{concept_id}")
def check_concept_readiness(
    concept_id: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Check if student is ready for a concept"""
    user = get_current_user(token, db)
    
    readiness = AdaptivePathwaysService.calculate_concept_readiness(
        db, user.id, concept_id
    )
    
    return {
        "success": True,
        "readiness": readiness,
    }

@router.post("/adjust-difficulty/{concept_id}")
def adjust_difficulty(
    concept_id: int,
    feedback: Optional[str] = None,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Adjust difficulty based on performance"""
    user = get_current_user(token, db)
    
    service = AdaptivePathwaysService()
    adjustment = service.adjust_difficulty(
        db, user.id, concept_id, feedback
    )
    
    return {
        "success": True,
        "adjustment": adjustment,
    }

@router.get("/pathway-narrative")
def get_pathway_narrative(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get story-based explanation of learning pathway"""
    user = get_current_user(token, db)
    
    service = AdaptivePathwaysService()
    
    # First generate pathway
    pathway_result = service.generate_custom_pathway(db, user.id)
    
    if not pathway_result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not generate pathway")
    
    pathway = pathway_result["pathway"]
    
    # Then generate narrative
    narrative_result = service.generate_pathway_narrative(db, user.id, pathway)
    
    if not narrative_result.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not generate narrative")
    
    return {
        "success": True,
        "pathway": pathway,
        "narrative": narrative_result["narrative"],
    }

@router.get("/optimal-pace")
def get_optimal_pace(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get personalized learning pace recommendation"""
    user = get_current_user(token, db)
    
    pace = AdaptivePathwaysService.calculate_optimal_pace(db, user.id)
    
    return {
        "success": True,
        "pace_recommendation": pace,
    }

@router.get("/my-pathway")
def get_my_pathway(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get current personalized pathway"""
    user = get_current_user(token, db)
    
    service = AdaptivePathwaysService()
    pathway = service.generate_custom_pathway(db, user.id)
    
    if not pathway.get("success"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not generate pathway")
    
    return {
        "success": True,
        "my_pathway": pathway,
    }