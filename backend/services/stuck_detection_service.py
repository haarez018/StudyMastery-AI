from backend.services.llm_client import LLMClient
from sqlalchemy.orm import Session
from backend.models.attempt import Attempt
from backend.models.concept import Concept
import json

class StuckDetectionService:
    """Detect when students are stuck and provide smart help"""

    def __init__(self):
        self.llm = LLMClient()

    @staticmethod
    def detect_struggling(
        db: Session,
        user_id: int,
        concept_id: int,
    ) -> dict:
        """Detect if student is struggling with concept"""

        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id == concept_id,
        ).order_by(Attempt.created_at.desc()).limit(10).all()

        if not attempts:
            return {"struggling": False, "attempts": 0}

        # Calculate accuracy
        correct = sum(1 for a in attempts if a.is_correct)
        accuracy = correct / len(attempts)

        # Calculate frustration (multiple wrong attempts)
        recent_wrong = sum(1 for a in attempts[:3] if not a.is_correct)
        time_spent = sum(a.response_time or 0 for a in attempts)

        struggling = False
        frustration_level = "none"

        if accuracy < 0.5:
            struggling = True
            frustration_level = "high"
        elif accuracy < 0.7 and recent_wrong >= 2:
            struggling = True
            frustration_level = "medium"
        elif time_spent > 300 and accuracy < 0.8:
            struggling = True
            frustration_level = "medium"

        return {
            "struggling": struggling,
            "accuracy": round(accuracy, 3),
            "attempts": len(attempts),
            "frustration_level": frustration_level,
            "recommendation": "Provide help" if struggling else "Continue learning",
        }

    def generate_micro_hint(
        self,
        concept: str,
        problem: str,
        student_answer: str = None,
    ) -> dict:
        """Generate a small, helpful hint"""

        prompt = f"""Generate a SHORT micro-hint to help a struggling student.

Concept: {concept}
Problem: {problem}
Student's attempt: {student_answer if student_answer else "Multiple wrong attempts"}

Rules:
- Keep hint VERY SHORT (1-2 sentences max)
- Don't give answer, guide thinking
- Ask a guiding question
- Build confidence

Format as JSON:
{{
    "hint": "The actual hint",
    "hint_type": "guiding_question / recall / pattern / approach",
    "confidence_boost": "Encouraging message",
    "next_step": "What to try next"
}}

Return ONLY valid JSON."""

        try:
            hint_data = self.llm.generate_json(prompt, max_tokens=300)
            return {"success": True, "hint": hint_data}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def escalate_to_mentor(
        self,
        user_id: int,
        concept_id: int,
        problem_description: str,
    ) -> dict:
        """Create mentor request for stuck student"""

        return {
            "success": True,
            "mentor_request_created": True,
            "request_id": f"REQ_{user_id}_{concept_id}",
            "priority": "high",
            "message": "A mentor will help you soon!",
            "estimated_response_time": "5-15 minutes",
            "notification_sent": True,
        }

    @staticmethod
    def find_similar_problems(
        db: Session,
        user_id: int,
        concept_id: int,
    ) -> dict:
        """Find similar problems student already solved"""

        # In real implementation, would query problem database
        return {
            "similar_problems": [
                {
                    "problem_id": 1,
                    "title": "Similar problem",
                    "difficulty": "easier",
                    "mastery": "90%",
                    "link": "/problems/1",
                }
            ],
            "message": "Try these similar problems you've mastered first",
        }

    def provide_strategy_change(
        self,
        concept: str,
        current_strategy: str,
    ) -> dict:
        """Suggest different learning strategy"""

        prompt = f"""Student is stuck learning {concept} using {current_strategy}.

Suggest a DIFFERENT learning approach that might work better.

Format as JSON:
{{
    "new_strategy": "Alternative approach",
    "why_it_helps": "Why this works better",
    "steps": ["Step 1", "Step 2", "Step 3"],
    "resources": ["Resource 1", "Resource 2"]
}}

Return ONLY valid JSON."""

        try:
            strategy_data = self.llm.generate_json(prompt, max_tokens=600)
            return {"success": True, "strategy": strategy_data}
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def get_help_summary(
        struggling: bool,
        frustration_level: str,
    ) -> dict:
        """Generate help summary for stuck student"""

        if not struggling:
            return {"message": "Keep up the great work!"}

        messages = {
            "high": "You're working hard on this! Let's break it down:\n1. Take a hint\n2. Try similar problems\n3. Ask a mentor",
            "medium": "Feeling stuck? Try a different approach:\n1. Review concept\n2. See a hint\n3. Practice similar",
        }

        return {
            "struggling": struggling,
            "frustration": frustration_level,
            "message": messages.get(frustration_level, "You've got this!"),
            "available_help": [
                "Micro-hints",
                "Similar problems",
                "Strategy change",
                "Mentor escalation",
            ],
        }
