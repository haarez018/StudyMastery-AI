from backend.services.llm_client import LLMClient
import json

class CareerGuidanceService:
    """Connect learning concepts to real careers and opportunities"""

    def __init__(self):
        self.llm = LLMClient()

    def map_concept_to_careers(
        self,
        concept: str,
        concept_definition: str = None,
    ) -> dict:
        """Map a concept to relevant careers"""

        prompt = f"""For the learning concept: {concept}

Definition: {concept_definition if concept_definition else "Standard definition"}

Identify careers where this concept is essential or valuable.

Format as JSON:
{{
    "concept": "{concept}",
    "relevant_careers": [
        {{
            "career_name": "Career Title",
            "industry": "Industry/Field",
            "how_concept_used": "Specific way this concept is used in this career",
            "importance_level": "critical/high/medium",
            "job_examples": ["Specific job role 1", "Specific job role 2"],
            "salary_range": "$50,000 - $120,000",
            "growth_outlook": "Positive/Stable/Growing",
            "required_skills": ["Skill 1", "Skill 2", "Skill 3"]
        }}
    ],
    "key_takeaway": "Why this concept matters in the job market"
}}

Provide 4-5 relevant careers. Return ONLY valid JSON."""

        try:
            careers_data = self.llm.generate_json(prompt, max_tokens=2000)

            return {
                "success": True,
                "careers": careers_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_career_narrative(
        self,
        concept: str,
        student_interests: list = None,
    ) -> dict:
        """Generate inspiring narrative about career relevance"""

        interests_str = ", ".join(student_interests) if student_interests else "various fields"

        prompt = f"""Create an inspiring narrative showing why learning {concept} matters for careers.

Student's Interests: {interests_str}

Write a SHORT (2-3 paragraphs) narrative that:
1. Shows real career applications
2. Makes it exciting and relevant
3. Motivates the student
4. Connects to their interests

Format as JSON:
{{
    "narrative": "The inspiring story (2-3 paragraphs)",
    "headline": "Catchy headline",
    "key_message": "Main takeaway",
    "career_insights": [
        "Insight 1 about how this is used",
        "Insight 2 about opportunities",
        "Insight 3 about growth"
    ]
}}

Return ONLY valid JSON."""

        try:
            narrative_data = self.llm.generate_json(prompt, max_tokens=1000)

            return {
                "success": True,
                "narrative": narrative_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def suggest_learning_path_for_career(
        self,
        target_career: str,
        current_skills: list = None,
    ) -> dict:
        """Suggest learning path to reach a specific career"""

        skills_str = ", ".join(current_skills) if current_skills else "basic skills"

        prompt = f"""Create a learning roadmap for someone wanting to pursue: {target_career}

Current Skills/Knowledge: {skills_str}

Design a clear learning progression that:
1. Builds from basics to advanced
2. Shows what to learn first, next, and finally
3. Includes realistic timelines
4. Lists key concepts to master

Format as JSON:
{{
    "career_target": "{target_career}",
    "learning_phases": [
        {{
            "phase_number": 1,
            "phase_name": "Foundation (Weeks 1-4)",
            "concepts_to_learn": ["Concept 1", "Concept 2", "Concept 3"],
            "skills_to_develop": ["Skill 1", "Skill 2"],
            "estimated_hours": 40,
            "milestones": ["Learn X", "Build Y", "Master Z"]
        }},
        {{
            "phase_number": 2,
            "phase_name": "Intermediate (Weeks 5-12)",
            "concepts_to_learn": ["Concept 4", "Concept 5"],
            "skills_to_develop": ["Skill 3", "Skill 4"],
            "estimated_hours": 60,
            "milestones": ["Apply X", "Create Y"]
        }},
        {{
            "phase_number": 3,
            "phase_name": "Advanced (Weeks 13-24)",
            "concepts_to_learn": ["Concept 6", "Concept 7"],
            "skills_to_develop": ["Skill 5", "Professional skills"],
            "estimated_hours": 80,
            "milestones": ["Master all", "Build portfolio"]
        }}
    ],
    "total_learning_hours": 180,
    "estimated_timeline": "6 months",
    "success_indicators": ["Can do X", "Can build Y", "Ready for Z"],
    "job_titles_to_target": ["Job 1", "Job 2", "Job 3"]
}}

Return ONLY valid JSON."""

        try:
            roadmap_data = self.llm.generate_json(prompt, max_tokens=2000)

            return {
                "success": True,
                "roadmap": roadmap_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def calculate_career_match_score(
        self,
        student_interests: list,
        student_strengths: list,
        target_career: str,
    ) -> dict:
        """Calculate how well a student matches a career"""

        interests_str = ", ".join(student_interests) if student_interests else "general"
        strengths_str = ", ".join(student_strengths) if student_strengths else "general"

        prompt = f"""Evaluate career match for a student.

Student's Interests: {interests_str}
Student's Strengths: {strengths_str}
Target Career: {target_career}

Analyze the match and provide honest assessment.

Format as JSON:
{{
    "career": "{target_career}",
    "match_percentage": 85,
    "match_level": "Strong Match / Good Match / Moderate Match / Poor Match",
    "why_good_fit": "Why they're suited for this",
    "why_challenging": "Any challenges they might face",
    "strengths_alignment": "How their strengths align",
    "interest_alignment": "How their interests align",
    "next_steps": [
        "Step 1 to pursue this career",
        "Step 2",
        "Step 3"
    ],
    "alternative_careers": [
        "Similar career 1",
        "Similar career 2"
    ]
}}

Return ONLY valid JSON."""

        try:
            match_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "match": match_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def get_industry_insights(
        self,
        industry: str,
        concept: str = None,
    ) -> dict:
        """Get insights about a specific industry"""

        concept_str = f"especially related to {concept}" if concept else ""

        prompt = f"""Provide career and industry insights for: {industry}
{concept_str}

Format as JSON:
{{
    "industry": "{industry}",
    "overview": "Brief description of the industry",
    "growth_outlook": "Is it growing? Declining? Stable?",
    "salary_trends": "How are salaries trending?",
    "in_demand_skills": [
        "Skill 1 (High demand)",
        "Skill 2 (High demand)",
        "Skill 3 (Growing)"
    ],
    "emerging_technologies": [
        "Tech 1 changing the industry",
        "Tech 2"
    ],
    "top_companies": ["Company 1", "Company 2", "Company 3"],
    "entry_level_opportunities": "How to start in this industry",
    "career_progression": "How to advance",
    "challenges": "What makes this industry challenging",
    "opportunities": "What makes it exciting"
}}

Return ONLY valid JSON."""

        try:
            industry_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "industry_insights": industry_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_learning_motivation_message(
        self,
        concept: str,
        target_career: str = None,
        student_name: str = None,
    ) -> dict:
        """Generate personalized motivation message"""

        name_str = f"{student_name}," if student_name else "Friend,"
        career_str = f"to work toward becoming a {target_career}" if target_career else "for your future career"

        prompt = f"""Write a SHORT, personalized, motivating message.

"{name_str} Learning {concept} is crucial {career_str}!"

Make it:
1. Personal and encouraging
2. Show real-world relevance
3. Exciting and inspiring
4. Not too long (2-3 sentences)

Format as JSON:
{{
    "message": "The motivating message",
    "key_point": "Main takeaway",
    "call_to_action": "What they should do next"
}}

Return ONLY valid JSON."""

        try:
            motivation_data = self.llm.generate_json(prompt, max_tokens=500)

            return {
                "success": True,
                "motivation": motivation_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }
