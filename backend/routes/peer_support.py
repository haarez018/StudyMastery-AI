from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.peer_support_service import PeerSupportService
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/peer", tags=["peer-support"])

def get_current_user(token: str = None, db: Session = Depends(get_db)) -> User:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No token")
    email = decode_token(token)
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = AuthService.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

class CreatePostRequest(BaseModel):
    concept_id: int
    title: str
    description: str

class CreateQuestionRequest(BaseModel):
    concept_id: int
    question: str
    context: Optional[str] = None

class AnswerQuestionRequest(BaseModel):
    question_id: str
    answer: str

class CreateGroupRequest(BaseModel):
    group_name: str
    concept_ids: List[int]

@router.post("/forum/post")
def create_forum_post(
    request: CreatePostRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Create forum post"""
    user = get_current_user(token, db)
    result = PeerSupportService.create_forum_post(user.id, request.concept_id, request.title, request.description)
    return {"success": True, "post": result}

@router.post("/question/ask")
def ask_question(
    request: CreateQuestionRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Post a question"""
    user = get_current_user(token, db)
    result = PeerSupportService.create_question(user.id, request.concept_id, request.question, request.context)
    return {"success": True, "question": result}

@router.post("/question/answer")
def answer_question(
    request: AnswerQuestionRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Answer a question"""
    user = get_current_user(token, db)
    result = PeerSupportService.answer_question(request.question_id, user.id, request.answer)
    return {"success": True, "answer": result}

@router.get("/forum/topics")
def get_forum_topics(
    concept_id: Optional[int] = None,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get forum topics"""
    user = get_current_user(token, db)
    result = PeerSupportService.get_forum_topics(concept_id)
    return {"success": True, "topics": result}

@router.get("/forum/trending")
def get_trending(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get trending discussions"""
    user = get_current_user(token, db)
    result = PeerSupportService.get_trending_discussions()
    return {"success": True, "trending": result}

@router.post("/group/create")
def create_study_group(
    request: CreateGroupRequest,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Create study group"""
    user = get_current_user(token, db)
    result = PeerSupportService.create_study_group(user.id, request.group_name, request.concept_ids)
    return {"success": True, "group": result}

@router.post("/group/join/{group_id}")
def join_group(
    group_id: str,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Join study group"""
    user = get_current_user(token, db)
    result = PeerSupportService.join_study_group(group_id, user.id)
    return {"success": True, "joined": result}

@router.get("/reputation")
def get_reputation(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get peer reputation"""
    user = get_current_user(token, db)
    result = PeerSupportService.get_peer_reputation(db, user.id)
    return {"success": True, "reputation": result}

@router.get("/my-groups")
def get_my_groups(
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get user's study groups"""
    user = get_current_user(token, db)
    result = PeerSupportService.get_study_groups(user.id)
    return {"success": True, "groups": result}