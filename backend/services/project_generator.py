from backend.services.llm_client import LLMClient
import json

class ProjectGenerator:
    """Generate real-world projects for applying concepts"""

    def __init__(self):
        self.llm = LLMClient()

    def generate_project(
        self,
        concept: str,
        concepts_involved: list = None,
        difficulty: str = "medium",
        interest: str = None,
    ) -> dict:
        """Generate a real-world project to apply concepts"""

        concepts_str = ", ".join(concepts_involved) if concepts_involved else concept
        interest_context = f"\nProject should heavily involve {interest}." if interest else ""

        difficulty_hint = {
            "easy": "Make it achievable in 5-10 hours",
            "medium": "Make it achievable in 10-20 hours",
            "hard": "Make it a challenge requiring 20-40 hours",
        }.get(difficulty, "medium")

        prompt = f"""Design a real-world project that applies these concepts: {concepts_str}

Difficulty: {difficulty}
{difficulty_hint}
{interest_context}

The project should:
1. Solve a real problem
2. Require applying the concepts
3. Have clear deliverables
4. Be motivating and interesting
5. Build a portfolio piece

Format as JSON:
{{
    "project_title": "Catchy project name",
    "project_description": "2-3 sentences about what they'll build",
    "learning_objectives": [
        "Objective 1",
        "Objective 2",
        "Objective 3"
    ],
    "problem_statement": "The real problem being solved",
    "project_scope": "What's included and what's not",
    "deliverables": [
        "Deliverable 1 (e.g., working application)",
        "Deliverable 2 (e.g., documentation)"
    ],
    "estimated_hours": 15,
    "difficulty_level": "{difficulty}",
    "prerequisites": ["Concept 1", "Concept 2"],
    "tools_needed": ["Tool 1", "Tool 2"],
    "steps": [
        {{
            "step_number": 1,
            "step_title": "Step title",
            "description": "What to do",
            "concepts_applied": ["Concept used here"]
        }}
    ],
    "success_criteria": "How to know if the project is successful",
    "portfolio_value": "Why this is valuable for their portfolio",
    "real_world_impact": "How this connects to real jobs"
}}

Return ONLY valid JSON."""

        try:
            project_data = self.llm.generate_json(prompt, max_tokens=2500)

            return {
                "success": True,
                "project": project_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_project_rubric(
        self,
        project_title: str,
        learning_objectives: list = None,
    ) -> dict:
        """Generate evaluation rubric for project"""

        objectives_str = ", ".join(learning_objectives) if learning_objectives else "project goals"

        prompt = f"""Create an evaluation rubric for this project: {project_title}

Learning Objectives: {objectives_str}

Design rubric that:
1. Has clear criteria
2. Multiple proficiency levels
3. Fair and measurable
4. Motivates quality work

Format as JSON:
{{
    "project_title": "{project_title}",
    "rubric_criteria": [
        {{
            "criterion": "Criterion name (e.g., Functionality)",
            "description": "What this criterion measures",
            "proficiency_levels": {{
                "excellent": "4 points - Exceptional quality",
                "good": "3 points - Meets requirements",
                "acceptable": "2 points - Partially meets",
                "needs_improvement": "1 point - Minimal effort"
            }}
        }}
    ],
    "total_points": 20,
    "grading_scale": {{
        "18-20": "A (Excellent)",
        "16-17": "B (Good)",
        "14-15": "C (Acceptable)",
        "below_14": "Needs Revision"
    }}
}}

Return ONLY valid JSON."""

        try:
            rubric_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "rubric": rubric_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_project_ideas_list(
        self,
        concepts: list,
        skill_level: str = "intermediate",
    ) -> dict:
        """Generate multiple project ideas for concepts"""

        concepts_str = ", ".join(concepts)

        prompt = f"""Generate project ideas for learning: {concepts_str}

Skill Level: {skill_level}

Create 5 DIFFERENT project ideas that apply these concepts.

Format as JSON:
{{
    "concepts": {concepts},
    "skill_level": "{skill_level}",
    "project_ideas": [
        {{
            "project_name": "Project name",
            "difficulty": "easy/medium/hard",
            "description": "One sentence description",
            "key_concepts_used": ["Concept 1", "Concept 2"],
            "estimated_hours": 12,
            "why_interesting": "Why a student would want to build this"
        }}
    ]
}}

Return ONLY valid JSON."""

        try:
            ideas_data = self.llm.generate_json(prompt, max_tokens=2000)

            return {
                "success": True,
                "ideas": ideas_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def provide_project_feedback(
        self,
        project_title: str,
        student_submission: str,
        rubric_criteria: list = None,
    ) -> dict:
        """Provide AI feedback on project submission"""

        criteria_str = ", ".join(rubric_criteria) if rubric_criteria else "standard criteria"

        prompt = f"""Evaluate this project submission.

Project: {project_title}
Student Work Summary: {student_submission}
Evaluation Criteria: {criteria_str}

Provide constructive, encouraging feedback that:
1. Highlights what they did well
2. Areas for improvement
3. Specific suggestions
4. Motivates continued learning

Format as JSON:
{{
    "overall_assessment": "Summary of quality",
    "strengths": [
        "Strength 1",
        "Strength 2"
    ],
    "areas_for_improvement": [
        "Area 1 with suggestion",
        "Area 2 with suggestion"
    ],
    "specific_feedback": "Detailed feedback",
    "suggested_next_steps": [
        "Next step 1",
        "Next step 2"
    ],
    "encouragement": "Motivating message",
    "estimated_grade": "A/B/C/D"
}}

Return ONLY valid JSON."""

        try:
            feedback_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "feedback": feedback_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }
