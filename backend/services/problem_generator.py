from sqlalchemy.orm import Session
from backend.models.learning_profile import LearningProfile
from backend.services.llm_client import LLMClient
import json

class ProblemGenerator:
    """Generate adaptive problems based on user's learning profile"""

    def __init__(self):
        self.llm = LLMClient()

    def generate_problem(
        self,
        db: Session,
        user_id: int,
        concept: str,
        difficulty: int = 2,
        interest: str = None,
    ) -> dict:
        """Generate a problem tailored to user's learning profile"""

        # Get user's learning profile
        profile = db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()

        # Determine learning style
        learning_style = profile.primary_style if profile else "logical"

        # Build prompt based on learning style
        style_prompts = {
            "visual": "Create a problem with visual/diagram descriptions. Use color, shape, spatial relationships.",
            "spatial": "Create a problem involving 3D space, positions, movement, or spatial reasoning.",
            "logical": "Create a step-by-step logical problem with clear sequential reasoning.",
            "emotional": "Create a problem wrapped in a story or narrative context.",
            "kinesthetic": "Create a problem involving hands-on, physical, or practical application.",
        }

        style_hint = style_prompts.get(learning_style, style_prompts["logical"])

        # Difficulty descriptions
        difficulty_descriptions = {
            1: "Very easy, foundational understanding",
            2: "Easy to moderate, basic application",
            3: "Moderate, requires understanding",
            4: "Hard, requires deeper application",
            5: "Very hard, requires synthesis and creativity",
        }

        difficulty_desc = difficulty_descriptions.get(difficulty, difficulty_descriptions[2])

        # Interest context
        interest_hint = f"\nTie the problem to {interest} if possible." if interest else ""

        prompt = f"""Generate a {difficulty_desc} problem about: {concept}

Learning Style: {learning_style}
{style_hint}

{interest_hint}

Format the response as JSON with this structure:
{{
    "problem_text": "The actual problem to solve",
    "problem_type": "multiple_choice",
    "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
    "correct_answer": "A",
    "explanation": "Why this answer is correct",
    "difficulty_level": {difficulty},
    "learning_style": "{learning_style}",
    "concepts": ["concept1", "concept2"],
    "estimated_time_seconds": 60
}}

Return ONLY valid JSON, no other text."""

        try:
            problem_data = self.llm.generate_json(prompt, max_tokens=1000)

            return {
                "success": True,
                "problem": problem_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_multiple_problems(
        self,
        db: Session,
        user_id: int,
        concept: str,
        count: int = 3,
        difficulty: int = 2,
        interest: str = None,
    ) -> dict:
        """Generate multiple problems for practice"""

        problems = []
        for i in range(count):
            result = self.generate_problem(db, user_id, concept, difficulty, interest)
            if result["success"]:
                problems.append(result["problem"])

        return {
            "success": True,
            "problems_generated": len(problems),
            "problems": problems,
        }

    def adjust_difficulty(
        self,
        db: Session,
        user_id: int,
        concept: str,
        current_difficulty: int,
        recent_accuracy: float,
        interest: str = None,
    ) -> int:
        """Adjust problem difficulty based on performance"""

        # If accuracy > 85%, increase difficulty
        if recent_accuracy > 0.85 and current_difficulty < 5:
            return current_difficulty + 1

        # If accuracy < 50%, decrease difficulty
        if recent_accuracy < 0.50 and current_difficulty > 1:
            return current_difficulty - 1

        # Otherwise keep same
        return current_difficulty

    def generate_adaptive_sequence(
        self,
        db: Session,
        user_id: int,
        concept: str,
        interest: str = None,
    ) -> dict:
        """Generate a sequence of problems with adaptive difficulty"""

        profile = db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()

        # Start at user's preferred difficulty
        current_difficulty = int(profile.preferred_difficulty) if profile else 2

        sequence = []

        # Generate 5 problems with increasing difficulty
        for i in range(5):
            result = self.generate_problem(
                db,
                user_id,
                concept,
                difficulty=current_difficulty,
                interest=interest,
            )

            if result["success"]:
                sequence.append({
                    "problem_number": i + 1,
                    "difficulty": current_difficulty,
                    "problem": result["problem"],
                })

                # Difficulty increases gradually
                if i < 4:
                    current_difficulty = min(current_difficulty + 1, 5)

        return {
            "success": True,
            "concept": concept,
            "learning_style": profile.primary_style if profile else "logical",
            "problems_count": len(sequence),
            "sequence": sequence,
        }
