from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.schemas.user import UserCreate, UserLogin, UserResponse
from backend.services.auth_service import AuthService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/signup")
def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register new user"""
    result = AuthService.register_user(db, user_data)
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"])
    
    return result

@router.post("/login")
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """Login user"""
    result = AuthService.login_user(db, login_data)
    
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=result["message"])
    
    return result

@router.get("/me")
def get_current_user(token: str = None, db: Session = Depends(get_db)):
    """Get current user info"""
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No token provided")
    
    # Extract email from token
    email = decode_token(token)
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    # Get user
    user = AuthService.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "full_name": user.full_name,
        "interests": user.interests,
        "learning_style": user.learning_style,
    }