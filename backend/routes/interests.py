from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.models.interest import Interest
from backend.schemas.interest import InterestCreate
from backend.services.auth_service import AuthService
from backend.utils.security import decode_token
from backend.utils.constants import INTERESTS as AVAILABLE_INTERESTS

router = APIRouter(prefix="/api/interests", tags=["interests"])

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

@router.get("/available")
def get_available_interests():
    """Get list of available interests"""
    return {
        "success": True,
        "interests": AVAILABLE_INTERESTS,
    }

@router.post("/select")
def select_interests(
    interests: list[str],
    token: str = None,
    db: Session = Depends(get_db)
):
    """Select user interests"""
    user = get_current_user(token, db)
    
    # Clear existing interests
    db.query(Interest).filter(Interest.user_id == user.id).delete()
    
    # Add new interests
    saved_interests = []
    for interest_name in interests:
        if interest_name not in AVAILABLE_INTERESTS:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid interest: {interest_name}")
        
        interest = Interest(
            user_id=user.id,
            interest_name=interest_name,
        )
        db.add(interest)
        saved_interests.append(interest_name)
    
    # Update user interests as comma-separated string
    user.interests = ",".join(interests)
    
    db.commit()
    
    return {
        "success": True,
        "message": "Interests saved successfully",
        "interests": saved_interests,
    }

@router.get("/my-interests")
def get_user_interests(token: str = None, db: Session = Depends(get_db)):
    """Get current user's interests"""
    user = get_current_user(token, db)
    
    interests = db.query(Interest).filter(Interest.user_id == user.id).all()
    
    return {
        "success": True,
        "interests": [i.interest_name for i in interests],
    }