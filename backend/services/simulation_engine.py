from backend.services.llm_client import LLMClient
from sqlalchemy.orm import Session
from backend.models.concept import Concept
from backend.models.attempt import Attempt
import json
from datetime import datetime

class SimulationEngine:
    """Create and manage interactive skill simulations"""

    def __init__(self):
        self.llm = LLMClient()

    def generate_simulation_scenario(
        self,
        concept: str,
        concept_definition: str = None,
        interest: str = None,
        difficulty: str = "medium",
    ) -> dict:
        """Generate an interactive scenario for practicing a concept"""

        difficulty_hint = {
            "easy": "Make this very accessible and straightforward",
            "medium": "Make this moderately challenging but achievable",
            "hard": "Make this complex and require deep understanding",
        }.get(difficulty, "medium")

        interest_context = f"\nMake the scenario heavily involve {interest} themes." if interest else ""

        prompt = f"""Create an interactive skill simulation scenario for learning: {concept}

Concept Definition: {concept_definition if concept_definition else "Explain as you teach"}
Difficulty Level: {difficulty}
{difficulty_hint}
{interest_context}

Design a scenario where:
1. Student is placed in a realistic situation
2. They must make decisions to solve a problem
3. Each decision has consequences
4. They learn by experimenting

Format as JSON:
{{
    "scenario_title": "Catchy title for the scenario",
    "scenario_description": "2-3 paragraphs describing the situation",
    "learning_objective": "What student will learn",
    "initial_state": {{
        "status": "Current situation description",
        "variables": {{"variable1": value1, "variable2": value2}},
        "question": "What's the first decision the student must make?"
    }},
    "possible_actions": [
        {{
            "action_id": "action_1",
            "action_text": "Option 1: Do this",
            "consequence": "If they choose this, what happens?",
            "learning_point": "What concept does this reinforce?"
        }},
        {{
            "action_id": "action_2",
            "action_text": "Option 2: Do that",
            "consequence": "If they choose this, what happens?",
            "learning_point": "What concept does this teach?"
        }},
        {{
            "action_id": "action_3",
            "action_text": "Option 3: Try another approach",
            "consequence": "If they choose this, what happens?",
            "learning_point": "What concept does this demonstrate?"
        }}
    ],
    "success_criteria": "What indicates mastery?",
    "time_estimate_minutes": 10
}}

Return ONLY valid JSON."""

        try:
            scenario_data = self.llm.generate_json(prompt, max_tokens=2000)

            return {
                "success": True,
                "scenario": scenario_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def evaluate_student_action(
        self,
        concept: str,
        scenario_title: str,
        student_action: str,
        correct_approach: str = None,
    ) -> dict:
        """Evaluate student's action and provide feedback"""

        prompt = f"""Evaluate this student's action in a learning scenario.

Concept Being Learned: {concept}
Scenario: {scenario_title}
Student's Action: {student_action}
Correct/Optimal Approach: {correct_approach if correct_approach else "Multiple approaches valid"}

Provide:
1. Was this a good decision? (yes/partially/no)
2. What happens as a result?
3. What did they learn from this?
4. What should they try next?
5. Feedback (encouraging but honest)

Format as JSON:
{{
    "quality": "good/acceptable/needs_improvement",
    "correctness_percentage": 75,
    "consequence": "What happens when they choose this",
    "learning_gained": "What concept did they practice?",
    "feedback": "Encouraging feedback about their choice",
    "next_step": "What should they try next?",
    "points_earned": 25,
    "explanation": "Why this was a good/bad choice"
}}

Return ONLY valid JSON."""

        try:
            evaluation = self.llm.generate_json(prompt, max_tokens=1000)

            return {
                "success": True,
                "evaluation": evaluation,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_lab_simulation(
        self,
        concept: str,
        concept_definition: str = None,
        interest: str = None,
    ) -> dict:
        """Generate a virtual lab/experiment scenario"""

        interest_context = f"Use {interest} examples throughout." if interest else ""

        prompt = f"""Design a virtual lab/experiment for learning: {concept}

Concept: {concept}
Definition: {concept_definition if concept_definition else "Standard definition"}
{interest_context}

Create an interactive lab where student can:
1. Adjust variables
2. Run experiments
3. Observe results
4. Learn by discovery

Format as JSON:
{{
    "lab_name": "Name of the lab",
    "lab_description": "What students will do",
    "experiment_name": "What they're experimenting with",
    "variables": [
        {{
            "variable_name": "Temperature",
            "min_value": 0,
            "max_value": 100,
            "unit": "°C",
            "default_value": 25
        }},
        {{
            "variable_name": "Light Intensity",
            "min_value": 0,
            "max_value": 1000,
            "unit": "lux",
            "default_value": 500
        }}
    ],
    "expected_outcome": "What should happen",
    "learning_points": ["Point 1", "Point 2", "Point 3"],
    "discussion_questions": [
        "Why did the outcome happen?",
        "What would happen if you changed X?",
        "How does this apply to real life?"
    ]
}}

Return ONLY valid JSON."""

        try:
            lab_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "lab": lab_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def calculate_simulation_result(
        self,
        db: Session,
        user_id: int,
        concept_id: int,
        simulation_type: str,
        choices_made: list,
        outcome_quality: str,
    ) -> dict:
        """Calculate learning outcome from simulation"""

        # Record the attempt
        attempt = Attempt(
            user_id=user_id,
            concept_id=concept_id,
            is_correct=outcome_quality in ["good", "excellent"],
            accuracy=0.8 if outcome_quality in ["good", "excellent"] else 0.5,
            confidence=0.7,
            learning_style_used="kinesthetic",  # Simulations are kinesthetic
            time_spent=len(choices_made) * 2,  # Rough estimate
        )
        db.add(attempt)
        db.commit()

        # Calculate score
        if outcome_quality == "excellent":
            score = 100
            message = "Perfect! You mastered this scenario!"
        elif outcome_quality == "good":
            score = 75
            message = "Great job! You understood the concept!"
        elif outcome_quality == "acceptable":
            score = 50
            message = "Good effort! Practice more to master this."
        else:
            score = 25
            message = "Keep trying! Each attempt teaches you more."

        return {
            "success": True,
            "simulation_type": simulation_type,
            "score": score,
            "quality": outcome_quality,
            "message": message,
            "choices_made": len(choices_made),
            "learning_recorded": True,
            "attempt_id": attempt.id,
        }

    def generate_real_world_application(
        self,
        concept: str,
        concept_definition: str = None,
        interest: str = None,
    ) -> dict:
        """Generate real-world application scenario"""

        interest_context = f"In the context of {interest}." if interest else ""

        prompt = f"""Create a real-world application scenario for: {concept}

Concept: {concept}
Definition: {concept_definition if concept_definition else "Standard definition"}
{interest_context}

Show how this concept applies to solving real problems.

Format as JSON:
{{
    "application_title": "Real-world use case",
    "industry": "Industry or field",
    "problem_statement": "The real problem being solved",
    "scenario": "Detailed scenario description",
    "student_role": "What role does the student play?",
    "steps": [
        {{
            "step_number": 1,
            "step_description": "First action",
            "concept_application": "How the concept applies here"
        }}
    ],
    "success_criteria": "How to know if it worked",
    "real_world_impact": "Why this matters in the real world"
}}

Return ONLY valid JSON."""

        try:
            application_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "application": application_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }
