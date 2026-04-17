from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.project_generator import ProjectGenerator
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/projects", tags=["projects"])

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

class GenerateProjectRequest(BaseModel):
    concepts: List[str]
    difficulty: Optional[str] = "medium"
    interest: Optional[str] = None

class ProjectRubricRequest(BaseModel):
    project_title: str
    learning_objectives: Optional[List[str]] = None

class ProjectFeedbackRequest(BaseModel):
    project_title: str
    student_submission: str
    rubric_criteria: Optional[List[str]] = None

@router.post("/generate")
def generate_project(
    request: GenerateProjectRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate a real-world project"""
    user = get_current_user(token, db)
    
    generator = ProjectGenerator()
    result = generator.generate_project(
        concept=request.concepts[0] if request.concepts else "Learning",
        concepts_involved=request.concepts,
        difficulty=request.difficulty,
        interest=request.interest,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "project": result["project"],
    }

@router.post("/ideas")
def get_project_ideas(
    request: GenerateProjectRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get multiple project ideas"""
    user = get_current_user(token, db)
    
    generator = ProjectGenerator()
    result = generator.generate_project_ideas_list(
        concepts=request.concepts,
        skill_level=request.difficulty,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "ideas": result["ideas"],
    }

@router.post("/rubric")
def generate_rubric(
    request: ProjectRubricRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate evaluation rubric"""
    user = get_current_user(token, db)
    
    generator = ProjectGenerator()
    result = generator.generate_project_rubric(
        project_title=request.project_title,
        learning_objectives=request.learning_objectives,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "rubric": result["rubric"],
    }

@router.post("/feedback")
def get_project_feedback(
    request: ProjectFeedbackRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get AI feedback on project submission"""
    user = get_current_user(token, db)
    
    generator = ProjectGenerator()
    result = generator.provide_project_feedback(
        project_title=request.project_title,
        student_submission=request.student_submission,
        rubric_criteria=request.rubric_criteria,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "feedback": result["feedback"],
    }

@router.get("/templates")
def get_project_templates():
    """Get project templates"""
    return {
        "success": True,
        "templates": [
            {
                "id": 1,
                "name": "Web Application",
                "concepts": ["HTML", "CSS", "JavaScript"],
                "difficulty": "medium",
            },
            {
                "id": 2,
                "name": "Data Analysis",
                "concepts": ["Python", "Pandas", "Statistics"],
                "difficulty": "hard",
            },
            {
                "id": 3,
                "name": "Mobile App",
                "concepts": ["UI/UX", "React Native", "API Integration"],
                "difficulty": "hard",
            },
        ]
    }