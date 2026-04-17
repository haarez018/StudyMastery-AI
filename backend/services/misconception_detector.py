from sqlalchemy.orm import Session
from backend.models.attempt import Attempt
from backend.services.llm_client import LLMClient
import json
import statistics

class MisconceptionDetector:
    """Detect and surgically fix false beliefs in learning"""

    def __init__(self):
        self.llm = LLMClient()

    def analyze_error_patterns(
        self,
        db: Session,
        user_id: int,
        concept_id: int,
        recent_attempts: int = 5,
    ) -> dict:
        """Analyze error patterns to detect misconceptions"""

        # Get recent attempts for this concept
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id == concept_id,
        ).order_by(Attempt.created_at.desc()).limit(recent_attempts).all()

        if not attempts:
            return {
                "misconception_detected": False,
                "reason": "No attempts recorded",
            }

        # Analyze patterns
        errors = [a for a in attempts if not a.is_correct]

        if len(errors) < 2:
            return {
                "misconception_detected": False,
                "reason": "Not enough errors to detect pattern",
            }

        # Look for systematic errors (same type of mistake)
        error_rate = len(errors) / len(attempts)

        if error_rate >= 0.6:  # 60% error rate = likely misconception
            return {
                "misconception_detected": True,
                "error_rate": error_rate,
                "errors_count": len(errors),
                "attempts_count": len(attempts),
                "error_pattern": "Systematic errors detected",
                "attempts": [
                    {
                        "id": a.id,
                        "is_correct": a.is_correct,
                        "accuracy": a.accuracy,
                        "user_response": a.user_response,
                        "correct_response": a.correct_response,
                        "created_at": a.created_at,
                    }
                    for a in attempts
                ]
            }

        return {
            "misconception_detected": False,
            "reason": "Error rate too low for misconception detection",
            "error_rate": error_rate,
        }

    def identify_misconception(
        self,
        concept: str,
        concept_definition: str,
        error_pattern: str,
        user_responses: list,
        correct_responses: list,
    ) -> dict:
        """Use LLM to identify the specific misconception"""

        responses_context = "\n".join([
            f"Student answered: {user_responses[i]}, Correct answer: {correct_responses[i]}"
            for i in range(min(len(user_responses), len(correct_responses)))
        ])

        prompt = f"""Analyze these student errors to identify the underlying misconception.

Concept: {concept}
Correct Definition: {concept_definition}

Error Pattern: {error_pattern}

Student Responses vs Correct Answers:
{responses_context}

Identify:
1. The false belief the student has
2. Why they might have this misconception
3. The fundamental misunderstanding
4. How serious this misconception is (1-10 scale)

Format as JSON:
{{
    "misconception": "The false belief",
    "why_they_think_this": "Root cause of misconception",
    "fundamental_misunderstanding": "Core error in thinking",
    "severity": 8,
    "impact": "How this hurts their learning",
    "common_misconception": true,
    "age_appropriate_reason": "Why students at this age often have this misconception"
}}

Return ONLY valid JSON."""

        try:
            misconception_data = self.llm.generate_json(prompt, max_tokens=1000)

            return {
                "success": True,
                "misconception": misconception_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_surgical_fix(
        self,
        concept: str,
        concept_definition: str,
        misconception: str,
        user_age_group: str = "teenager",
    ) -> dict:
        """Generate surgical intervention to fix misconception"""

        prompt = f"""Create a surgical intervention to fix this misconception.

Concept: {concept}
Correct Definition: {concept_definition}
Student's False Belief: {misconception}
Student Age: {user_age_group}

Design an intervention that:
1. Acknowledges the misconception (validates their thinking)
2. Shows why it's wrong (counterexample)
3. Explains the correct understanding
4. Builds intuition for why the correct version is true
5. Provides memorable analogy

Format as JSON:
{{
    "title": "Intervention title",
    "acknowledgement": "Acknowledging their belief",
    "counterexample": "A clear counterexample showing they're wrong",
    "explanation": "Clear explanation of correct understanding",
    "intuition_builder": "Why the correct version makes sense",
    "memorable_analogy": "Analogy they'll remember",
    "verification_test": "A question to verify they understand now",
    "confidence_level": 0.85
}}

Return ONLY valid JSON."""

        try:
            fix_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "fix": fix_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_verification_problems(
        self,
        concept: str,
        misconception: str,
        correct_understanding: str,
        count: int = 3,
    ) -> dict:
        """Generate problems to verify misconception is fixed"""

        prompt = f"""Create verification problems to confirm the student no longer has this misconception.

Concept: {concept}
Former Misconception: {misconception}
Correct Understanding: {correct_understanding}

Generate {count} problems that would reveal if the student still has the misconception.
They should be:
1. Tricky (would be failed if misconception remains)
2. Clear (obvious if understanding is correct)
3. Varied (different angles of the concept)

Format as JSON:
{{
    "verification_problems": [
        {{
            "problem": "The problem text",
            "distractor_options": ["wrong answer 1", "wrong answer 2"],
            "correct_answer": "right answer",
            "reveals_misconception": "Why this catches the false belief",
            "difficulty": 3
        }},
        ... {count} problems total
    ],
    "verification_strategy": "How to interpret results"
}}

Return ONLY valid JSON with all {count} problems."""

        try:
            problems_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "problems": problems_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def check_misconception_fixed(
        self,
        db: Session,
        user_id: int,
        concept_id: int,
        recent_attempts: int = 3,
    ) -> dict:
        """Check if misconception has been fixed"""

        # Get most recent attempts
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id == concept_id,
        ).order_by(Attempt.created_at.desc()).limit(recent_attempts).all()

        if not attempts:
            return {
                "misconception_fixed": False,
                "reason": "No recent attempts",
            }

        # Calculate accuracy
        correct_count = sum(1 for a in attempts if a.is_correct)
        accuracy = correct_count / len(attempts) if attempts else 0

        if accuracy >= 0.8:  # 80% accuracy = misconception fixed
            return {
                "misconception_fixed": True,
                "accuracy": accuracy,
                "correct_attempts": correct_count,
                "total_attempts": len(attempts),
                "confidence": "High - misconception appears to be fixed",
            }
        elif accuracy >= 0.6:
            return {
                "misconception_fixed": False,
                "reason": "Partial improvement - misconception still partially present",
                "accuracy": accuracy,
                "correct_attempts": correct_count,
                "total_attempts": len(attempts),
                "recommendation": "Need more targeted intervention",
            }
        else:
            return {
                "misconception_fixed": False,
                "reason": "No improvement - misconception still strong",
                "accuracy": accuracy,
                "correct_attempts": correct_count,
                "total_attempts": len(attempts),
                "recommendation": "Different approach needed",
            }
