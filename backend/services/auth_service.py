from sqlalchemy.orm import Session
from backend.models.user import User
from backend.schemas.user import UserCreate, UserLogin
from backend.utils.security import hash_password, verify_password, create_access_token
from backend.utils.constants import ERROR_MESSAGES, SUCCESS_MESSAGES

class AuthService:
    @staticmethod
    def register_user(db: Session, user_data: UserCreate) -> dict:
        """Register new user"""
        # Check if user exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            return {"success": False, "message": ERROR_MESSAGES["USER_EXISTS"]}
        
        # Check if username exists
        existing_username = db.query(User).filter(User.username == user_data.username).first()
        if existing_username:
            return {"success": False, "message": "Username already exists"}
        
        # Create new user
        hashed_password = hash_password(user_data.password)
        new_user = User(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return {
            "success": True,
            "message": SUCCESS_MESSAGES["SIGNUP_SUCCESS"],
            "user_id": new_user.id,
            "email": new_user.email,
        }
    
    @staticmethod
    def login_user(db: Session, login_data: UserLogin) -> dict:
        """Login user and return token"""
        # Find user by email
        user = db.query(User).filter(User.email == login_data.email).first()
        
        if not user:
            return {"success": False, "message": ERROR_MESSAGES["INVALID_CREDENTIALS"]}
        
        # Verify password
        if not verify_password(login_data.password, user.hashed_password):
            return {"success": False, "message": ERROR_MESSAGES["INVALID_CREDENTIALS"]}
        
        # Create token
        access_token = create_access_token(data={"sub": user.email})
        
        return {
            "success": True,
            "message": SUCCESS_MESSAGES["LOGIN_SUCCESS"],
            "access_token": access_token,
            "token_type": "bearer",
            "user_id": user.id,
            "email": user.email,
        }
    
    @staticmethod
    def get_user_by_email(db: Session, email: str):
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int):
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()