from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.simulation_engine import SimulationEngine
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/simulations", tags=["simulations"])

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

class GenerateScenarioRequest(BaseModel):
    concept: str
    concept_definition: Optional[str] = None
    interest: Optional[str] = None
    difficulty: Optional[str] = "medium"

class EvaluateActionRequest(BaseModel):
    concept: str
    scenario_title: str
    student_action: str
    correct_approach: Optional[str] = None

class RecordSimulationRequest(BaseModel):
    concept_id: int
    simulation_type: str
    choices_made: List[str]
    outcome_quality: str

class RealWorldApplicationRequest(BaseModel):
    concept: str
    concept_definition: Optional[str] = None
    interest: Optional[str] = None

@router.post("/generate-scenario")
def generate_scenario(
    request: GenerateScenarioRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate interactive scenario for concept"""
    user = get_current_user(token, db)
    
    engine = SimulationEngine()
    result = engine.generate_simulation_scenario(
        concept=request.concept,
        concept_definition=request.concept_definition,
        interest=request.interest,
        difficulty=request.difficulty,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "scenario": result["scenario"],
    }

@router.post("/generate-lab")
def generate_lab(
    request: GenerateScenarioRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate virtual lab experiment"""
    user = get_current_user(token, db)
    
    engine = SimulationEngine()
    result = engine.generate_lab_simulation(
        concept=request.concept,
        concept_definition=request.concept_definition,
        interest=request.interest,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "lab": result["lab"],
    }

@router.post("/evaluate-action")
def evaluate_action(
    request: EvaluateActionRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Evaluate student's action in simulation"""
    user = get_current_user(token, db)
    
    engine = SimulationEngine()
    result = engine.evaluate_student_action(
        concept=request.concept,
        scenario_title=request.scenario_title,
        student_action=request.student_action,
        correct_approach=request.correct_approach,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "evaluation": result["evaluation"],
    }

@router.post("/record-completion")
def record_simulation_completion(
    request: RecordSimulationRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Record completion of simulation"""
    user = get_current_user(token, db)
    
    engine = SimulationEngine()
    result = engine.calculate_simulation_result(
        db=db,
        user_id=user.id,
        concept_id=request.concept_id,
        simulation_type=request.simulation_type,
        choices_made=request.choices_made,
        outcome_quality=request.outcome_quality,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "result": result,
    }

@router.post("/real-world-application")
def generate_real_world_application(
    request: RealWorldApplicationRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Generate real-world application scenario"""
    user = get_current_user(token, db)
    
    engine = SimulationEngine()
    result = engine.generate_real_world_application(
        concept=request.concept,
        concept_definition=request.concept_definition,
        interest=request.interest,
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=result.get("error"))
    
    return {
        "success": True,
        "application": result["application"],
    }

@router.get("/simulation-types")
def get_simulation_types():
    """Get available simulation types"""
    return {
        "success": True,
        "simulation_types": {
            "scenario": "Interactive decision-making scenario",
            "lab": "Virtual laboratory experiment",
            "real_world": "Real-world application challenge",
            "case_study": "Case study analysis",
        }
    }