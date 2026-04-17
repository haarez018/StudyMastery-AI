import json
import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth_service import AuthService
from backend.services.ai_tutor_service import AITutorService, SYSTEM_PROMPT
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/tutor", tags=["ai-tutor"])


# ─────────────────────────────────────────────
# Auth helper
# ─────────────────────────────────────────────
def get_current_user(token: str = None, db: Session = Depends(get_db)) -> User:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No token provided")
    email = decode_token(token)
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    user = AuthService.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


# ─────────────────────────────────────────────
# Request models
# ─────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str       # "user" | "assistant"
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    subject: Optional[str] = None

class AskQuestionRequest(BaseModel):
    concept: str
    question: str
    context: Optional[str] = None

class ExplainConceptRequest(BaseModel):
    concept: str
    level: Optional[str] = "intermediate"

class StepByStepRequest(BaseModel):
    concept: str
    problem: str

class FeedbackRequest(BaseModel):
    problem: str
    student_answer: str
    correct_answer: Optional[str] = None

class QuizRequest(BaseModel):
    topic: str
    difficulty: Optional[str] = "medium"
    num_questions: Optional[int] = 5

class SolveRequest(BaseModel):
    problem: str
    subject: Optional[str] = "general"

class FlashcardRequest(BaseModel):
    content: str
    topic: Optional[str] = ""

class FeynmanRequest(BaseModel):
    topic: str
    explanation: str

class PracticeRequest(BaseModel):
    topic: str
    difficulty: Optional[str] = "medium"
    count: Optional[int] = 3


# ─────────────────────────────────────────────
# ★  STREAMING CHAT  (SSE — tokens as they come)
# ─────────────────────────────────────────────
@router.post("/chat-stream")
async def chat_stream(
    request: ChatRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    """
    Real-time streaming chat endpoint (Server-Sent Events).
    Returns tokens one-by-one as Ollama generates them.
    """
    get_current_user(token, db)

    from backend.config import settings

    system = SYSTEM_PROMPT
    if request.subject:
        system += f"\n\nCurrent subject/topic context: {request.subject}"

    llm_messages = [{"role": "system", "content": system}]
    for m in request.messages:
        if m.role in ("user", "assistant") and m.content.strip():
            llm_messages.append({"role": m.role, "content": m.content})

    async def ollama_sse():
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                async with client.stream(
                    "POST",
                    f"{settings.OLLAMA_BASE_URL}/api/chat",
                    json={
                        "model": settings.OLLAMA_MODEL,
                        "messages": llm_messages,
                        "stream": True,
                    },
                ) as resp:
                    async for line in resp.aiter_lines():
                        if not line:
                            continue
                        try:
                            data = json.loads(line)
                            tok = data.get("message", {}).get("content", "")
                            done = data.get("done", False)
                            if tok:
                                yield f"data: {json.dumps({'token': tok, 'done': False})}\n\n"
                            if done:
                                yield f"data: {json.dumps({'token': '', 'done': True})}\n\n"
                                return
                        except json.JSONDecodeError:
                            continue
        except httpx.ConnectError:
            yield f"data: {json.dumps({'error': 'Cannot connect to Ollama. Make sure it is running.', 'done': True})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'done': True})}\n\n"

    return StreamingResponse(
        ollama_sse(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
        },
    )


# ─────────────────────────────────────────────
# Standard (non-streaming) chat
# ─────────────────────────────────────────────
@router.post("/chat")
def chat_with_tutor(
    request: ChatRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    """Full-history chat — non-streaming fallback."""
    get_current_user(token, db)
    service = AITutorService()
    messages = [{"role": m.role, "content": m.content} for m in request.messages]
    result = service.chat_with_history(messages, subject=request.subject)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "AI service error"))
    return {"success": True, "response": result["response"]}


# ─────────────────────────────────────────────
# Explain
# ─────────────────────────────────────────────
@router.post("/explain")
def explain_concept(
    request: ExplainConceptRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    get_current_user(token, db)
    service = AITutorService()
    result = service.explain_concept(request.concept, request.level)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "response": result["explanation"]}


# ─────────────────────────────────────────────
# Step-by-step
# ─────────────────────────────────────────────
@router.post("/step-by-step")
def get_step_by_step(
    request: StepByStepRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    get_current_user(token, db)
    service = AITutorService()
    result = service.provide_step_by_step(request.problem, request.concept)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "response": result["steps"]}


# ─────────────────────────────────────────────
# Feedback
# ─────────────────────────────────────────────
@router.post("/feedback")
def get_feedback(
    request: FeedbackRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    get_current_user(token, db)
    service = AITutorService()
    result = service.provide_feedback_on_attempt(
        request.problem, request.student_answer, request.correct_answer
    )
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "response": result["feedback"]}


# ─────────────────────────────────────────────
# ★  QUIZ GENERATOR
# ─────────────────────────────────────────────
@router.post("/quiz")
def generate_quiz(
    request: QuizRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    get_current_user(token, db)
    service = AITutorService()
    result = service.generate_quiz(request.topic, request.difficulty, request.num_questions)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "quiz": result["quiz"]}


# ─────────────────────────────────────────────
# Solve
# ─────────────────────────────────────────────
@router.post("/solve")
def solve_problem(
    request: SolveRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    get_current_user(token, db)
    service = AITutorService()
    result = service.solve_problem(request.problem, request.subject)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "response": result["solution"]}


# ─────────────────────────────────────────────
# ★  FLASHCARD GENERATOR
# ─────────────────────────────────────────────
@router.post("/flashcards")
def generate_flashcards(
    request: FlashcardRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    """Generate Anki-style flashcards from any text content."""
    get_current_user(token, db)
    service = AITutorService()
    result = service.generate_flashcards(request.content, request.topic)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "flashcards": result["flashcards"]}


# ─────────────────────────────────────────────
# ★  FEYNMAN TECHNIQUE EVALUATOR
# ─────────────────────────────────────────────
@router.post("/teach-me")
def feynman_evaluate(
    request: FeynmanRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    """Evaluate a student's explanation of a topic (Feynman Technique)."""
    get_current_user(token, db)
    service = AITutorService()
    result = service.evaluate_explanation(request.topic, request.explanation)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "response": result["evaluation"]}


# ─────────────────────────────────────────────
# ★  PRACTICE PROBLEM GENERATOR
# ─────────────────────────────────────────────
@router.post("/practice")
def generate_practice(
    request: PracticeRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    """Generate practice problems with full worked solutions."""
    get_current_user(token, db)
    service = AITutorService()
    result = service.generate_practice_problems(request.topic, request.difficulty, request.count)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "problems": result["problems"]}


# ─────────────────────────────────────────────
# Legacy / Meta
# ─────────────────────────────────────────────
@router.post("/ask-question")
def ask_question(
    request: AskQuestionRequest,
    token: str = None,
    db: Session = Depends(get_db),
):
    get_current_user(token, db)
    service = AITutorService()
    result = service.answer_student_question(request.concept, request.question, request.context)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    return {"success": True, "response": result["response"]}


@router.get("/availability")
def check_availability(token: str = None, db: Session = Depends(get_db)):
    get_current_user(token, db)
    return {"success": True, "tutor": AITutorService.get_tutor_availability()}


@router.get("/features")
def get_features(token: str = None, db: Session = Depends(get_db)):
    get_current_user(token, db)
    return {
        "success": True,
        "features": [
            "Streaming Chat & Q&A",
            "Explain Concepts",
            "Step-by-step Solutions",
            "Answer Feedback",
            "Quiz Generation",
            "Problem Solving",
            "Flashcard Generator",
            "Feynman Technique Evaluator",
            "Practice Problems",
            "Voice Input",
            "Export Session Notes",
            "24/7 Availability",
        ],
    }
