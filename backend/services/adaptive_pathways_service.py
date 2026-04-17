from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.concept import Concept
from backend.models.learning_profile import LearningProfile
from backend.models.attempt import Attempt
from backend.services.assessment_service import AssessmentService
from backend.services.llm_client import LLMClient
import json
import statistics

class AdaptivePathwaysService:
    """Generate personalized learning pathways for each student"""

    def __init__(self):
        self.llm = LLMClient()

    @staticmethod
    def calculate_concept_readiness(
        db: Session,
        user_id: int,
        concept_id: int,
    ) -> dict:
        """Calculate if student is ready for this concept"""

        concept = db.query(Concept).filter(Concept.id == concept_id).first()
        if not concept:
            return {"ready": False, "reason": "Concept not found"}

        # Get student profile
        profile = db.query(LearningProfile).filter(
            LearningProfile.user_id == user_id
        ).first()

        if not profile:
            return {"ready": True, "reason": "No profile yet - start with basics"}

        # Check prerequisites (if any)
        # For now, simple: if student has attempted similar concepts, they're ready
        prerequisite_attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id != concept_id,
        ).count()

        # Calculate readiness score
        readiness_score = 0

        # Factor 1: Has experience with similar concepts
        if prerequisite_attempts > 0:
            readiness_score += 30

        # Factor 2: Appropriate difficulty level
        recent_accuracy = profile.average_accuracy if hasattr(profile, 'average_accuracy') else 0.5
        if 0.4 <= recent_accuracy <= 0.9:
            readiness_score += 40

        # Factor 3: Emotional state (not too frustrated)
        if profile.frustration_threshold >= 0.3:
            readiness_score += 30

        ready = readiness_score >= 60

        return {
            "ready": ready,
            "readiness_score": readiness_score,
            "concept_id": concept_id,
            "concept_name": concept.concept_name,
            "recommendation": "Student is ready for this concept" if ready else "Student should focus on fundamentals first",
        }

    @staticmethod
    def recommend_next_concept(
        db: Session,
        user_id: int,
        current_concept_id: int = None,
    ) -> dict:
        """Recommend what student should learn next"""

        # Get all concepts
        all_concepts = db.query(Concept).filter(
            Concept.user_id == user_id
        ).all()

        if not all_concepts:
            return {
                "recommendation": "No concepts available",
                "next_concept_id": None,
                "reason": "Upload a document to extract concepts",
            }

        # Get attempted concepts
        attempted_concepts = db.query(Attempt.concept_id).filter(
            Attempt.user_id == user_id
        ).distinct().all()
        attempted_ids = [a[0] for a in attempted_concepts]

        # Get profile
        profile = db.query(LearningProfile).filter(
            LearningProfile.user_id == user_id
        ).first()

        # Score each concept
        concept_scores = []

        for concept in all_concepts:
            score = 0

            # Factor 1: Not yet attempted (prioritize new concepts)
            if concept.id not in attempted_ids:
                score += 50
            else:
                # Has been attempted - check mastery
                mastery = AssessmentService.calculate_mastery_level(
                    db, user_id, concept.id
                )
                if mastery["mastery_percentage"] < 70:
                    score += 30  # Needs more work
                elif mastery["mastery_percentage"] < 90:
                    score += 10  # Almost there
                # else: mastered, skip it

            # Factor 2: Readiness
            readiness = AdaptivePathwaysService.calculate_concept_readiness(
                db, user_id, concept.id
            )
            if readiness["ready"]:
                score += 20

            # Factor 3: Not current concept
            if concept.id != current_concept_id:
                score += 10

            if score > 0:
                concept_scores.append({
                    "concept_id": concept.id,
                    "concept_name": concept.concept_name,
                    "score": score,
                })

        # Sort by score
        concept_scores.sort(key=lambda x: x["score"], reverse=True)

        if not concept_scores:
            return {
                "recommendation": "All concepts mastered!",
                "next_concept_id": None,
                "reason": "Congratulations! Time for advanced topics",
            }

        next_concept = concept_scores[0]

        return {
            "recommendation": f"Learn {next_concept['concept_name']}",
            "next_concept_id": next_concept["concept_id"],
            "concept_name": next_concept["concept_name"],
            "reason": "Optimal next step in your learning journey",
            "score": next_concept["score"],
        }

    def generate_custom_pathway(
        self,
        db: Session,
        user_id: int,
        learning_style: str = None,
        num_concepts: int = 5,
    ) -> dict:
        """Generate personalized learning pathway"""

        # Get profile
        profile = db.query(LearningProfile).filter(
            LearningProfile.user_id == user_id
        ).first()

        if not profile:
            return {
                "success": False,
                "error": "No learning profile found",
            }

        # Get all concepts
        concepts = db.query(Concept).filter(
            Concept.user_id == user_id
        ).all()

        if not concepts:
            return {
                "success": False,
                "error": "No concepts available",
            }

        # Build pathway
        pathway = []
        current_concept_id = None

        for i in range(min(num_concepts, len(concepts))):
            recommendation = self.recommend_next_concept(
                db, user_id, current_concept_id
            )

            if recommendation["next_concept_id"]:
                current_concept_id = recommendation["next_concept_id"]

                # Get mastery for this concept
                mastery = AssessmentService.calculate_mastery_level(
                    db, user_id, current_concept_id
                )

                pathway.append({
                    "order": i + 1,
                    "concept_id": current_concept_id,
                    "concept_name": recommendation["concept_name"],
                    "current_mastery": mastery["mastery_percentage"],
                    "status": mastery["status"],
                    "difficulty_recommendation": self._get_difficulty_level(
                        mastery["accuracy"]
                    ),
                })

        return {
            "success": True,
            "user_id": user_id,
            "learning_style": learning_style or profile.primary_style,
            "pathway_length": len(pathway),
            "pathway": pathway,
            "instructions": "Follow this pathway at your own pace. Adjust based on your understanding.",
        }

    def adjust_difficulty(
        self,
        db: Session,
        user_id: int,
        concept_id: int,
        feedback: str = None,
    ) -> dict:
        """Adjust difficulty based on performance"""

        # Get recent attempts
        recent_attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id == concept_id,
        ).order_by(Attempt.created_at.desc()).limit(5).all()

        if not recent_attempts:
            return {
                "adjustment": "No data",
                "new_difficulty": "medium",
                "reason": "Start with medium difficulty",
            }

        # Calculate success rate
        correct = sum(1 for a in recent_attempts if a.is_correct)
        success_rate = correct / len(recent_attempts)

        # Get current difficulty
        current_difficulty = "medium"
        if success_rate > 0.85:
            new_difficulty = "hard"
            adjustment = "increase"
            reason = "You're crushing it! Time for a bigger challenge!"
        elif success_rate > 0.70:
            new_difficulty = "medium"
            adjustment = "maintain"
            reason = "Good progress! Keep going at this level."
        elif success_rate > 0.50:
            new_difficulty = "easy"
            adjustment = "decrease"
            reason = "Let's build confidence with easier problems first."
        else:
            new_difficulty = "very_easy"
            adjustment = "decrease"
            reason = "Let's slow down and master the basics."

        return {
            "success": True,
            "current_success_rate": round(success_rate, 3),
            "current_difficulty": current_difficulty,
            "new_difficulty": new_difficulty,
            "adjustment": adjustment,
            "reason": reason,
            "recommendation": f"Your next problems will be {new_difficulty}",
        }

    def generate_pathway_narrative(
        self,
        db: Session,
        user_id: int,
        pathway: list,
    ) -> dict:
        """Generate story-based explanation of pathway"""

        concepts_str = ", ".join([c["concept_name"] for c in pathway])
        profile = db.query(LearningProfile).filter(
            LearningProfile.user_id == user_id
        ).first()

        prompt = f"""Create an inspiring narrative for a student's personalized learning pathway.

Student's Learning Style: {profile.primary_style if profile else 'visual'}
Concepts to Learn: {concepts_str}
Number of Concepts: {len(pathway)}

Write a SHORT (2-3 paragraphs) story-like explanation of:
1. Why these concepts matter
2. How they connect to each other
3. What the student will be able to do after mastering them
4. An inspiring message

Format as JSON:
{{
    "title": "Your Learning Journey",
    "narrative": "The full narrative",
    "milestones": ["Milestone 1", "Milestone 2", "Milestone 3"],
    "final_goal": "What you'll achieve"
}}

Return ONLY valid JSON."""

        try:
            narrative_data = self.llm.generate_json(prompt, max_tokens=800)

            return {
                "success": True,
                "narrative": narrative_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @staticmethod
    def _get_difficulty_level(accuracy: float) -> str:
        """Convert accuracy to difficulty recommendation"""
        if accuracy >= 0.85:
            return "hard"
        elif accuracy >= 0.70:
            return "medium"
        elif accuracy >= 0.50:
            return "easy"
        else:
            return "very_easy"

    @staticmethod
    def calculate_optimal_pace(
        db: Session,
        user_id: int,
    ) -> dict:
        """Calculate optimal learning pace for student"""

        # Get recent attempts
        recent_attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
        ).order_by(Attempt.created_at.desc()).limit(20).all()

        if len(recent_attempts) < 5:
            return {
                "pace": "moderate",
                "recommendations_per_day": 3,
                "reason": "Building momentum - start with moderate pace",
            }

        # Calculate pace metrics
        response_times = [a.response_time_seconds for a in recent_attempts if a.response_time_seconds]
        accuracies = [a.accuracy for a in recent_attempts if a.accuracy]

        avg_response_time = statistics.mean(response_times) if response_times else 60
        avg_accuracy = statistics.mean(accuracies) if accuracies else 0.5

        # Determine pace
        if avg_accuracy > 0.80 and avg_response_time < 30:
            pace = "fast"
            recommendations_per_day = 5
            reason = "You're quick and accurate! Challenge yourself more."
        elif avg_accuracy > 0.70:
            pace = "moderate"
            recommendations_per_day = 3
            reason = "Good balance - maintain this steady pace."
        else:
            pace = "slow"
            recommendations_per_day = 2
            reason = "Take your time to build strong foundations."

        return {
            "pace": pace,
            "recommendations_per_day": recommendations_per_day,
            "avg_accuracy": round(avg_accuracy, 3),
            "avg_response_time_seconds": round(avg_response_time, 1),
            "reason": reason,
        }
