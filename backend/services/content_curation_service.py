from sqlalchemy.orm import Session
from backend.models.attempt import Attempt
from backend.models.learning_profile import LearningProfile
from backend.models.concept import Concept
import json

class ContentCurationService:
    """Curate and organize learning content intelligently"""
    
    @staticmethod
    def calculate_concept_priority(
        db: Session,
        user_id: int,
        concept_id: int,
    ) -> dict:
        """Calculate priority score for a concept"""
        
        concept = db.query(Concept).filter(Concept.id == concept_id).first()
        if not concept:
            return {"priority_score": 0, "reason": "Concept not found"}
        
        # Get attempts for this concept
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id == concept_id,
        ).all()
        
        priority_score = 0
        
        # Factor 1: Not yet attempted (new content gets high priority)
        if len(attempts) == 0:
            priority_score += 40
        elif len(attempts) < 3:
            priority_score += 20  # Some attempts but not mastered
        elif len(attempts) >= 3:
            # Has been attempted - check if mastered
            correct = sum(1 for a in attempts if a.is_correct)
            accuracy = correct / len(attempts)
            if accuracy < 0.7:
                priority_score += 30  # Needs more work
            elif accuracy < 0.9:
                priority_score += 10  # Almost there
            # else: mastered, low priority
        
        # Factor 2: Prerequisites covered
        priority_score += 20  # Assume prerequisites met
        
        # Factor 3: Related to interests
        profile = db.query(LearningProfile).filter(
            LearningProfile.user_id == user_id
        ).first()
        if profile:
            priority_score += 10
        
        # Factor 4: Difficulty appropriate
        if attempts:
            avg_accuracy = sum(a.accuracy for a in attempts if a.accuracy) / len([a for a in attempts if a.accuracy])
            if 0.4 <= avg_accuracy <= 0.9:
                priority_score += 20
        
        return {
            "concept_id": concept_id,
            "concept_name": concept.concept_name,
            "priority_score": priority_score,
            "reason": "Optimal next concept based on mastery and readiness",
        }
    
    @staticmethod
    def curate_daily_learning_plan(
        db: Session,
        user_id: int,
        max_concepts: int = 3,
    ) -> dict:
        """Create a curated daily learning plan"""
        
        # Get all concepts
        all_concepts = db.query(Concept).filter(
            Concept.user_id == user_id
        ).all()
        
        if not all_concepts:
            return {
                "success": False,
                "error": "No concepts available",
            }
        
        # Score each concept
        concept_scores = []
        for concept in all_concepts:
            priority = ContentCurationService.calculate_concept_priority(
                db, user_id, concept.id
            )
            concept_scores.append({
                "concept_id": concept.id,
                "concept_name": concept.concept_name,
                "priority_score": priority["priority_score"],
            })
        
        # Sort by priority (highest first)
        concept_scores.sort(key=lambda x: x["priority_score"], reverse=True)
        
        # Select top N
        daily_plan = concept_scores[:max_concepts]
        
        return {
            "success": True,
            "date": "Today",
            "concepts_to_focus_on": daily_plan,
            "total_recommendations": len(daily_plan),
            "focus_message": f"Focus on these {len(daily_plan)} concepts today for optimal learning",
            "estimated_time": len(daily_plan) * 30,  # 30 min per concept
        }
    
    @staticmethod
    def filter_content_by_readiness(
        db: Session,
        user_id: int,
        all_content: list,
    ) -> dict:
        """Filter content based on student readiness"""
        
        filtered_content = []
        hidden_content = []
        
        for content in all_content:
            concept_id = content.get("concept_id")
            
            # Check if student is ready
            attempts = db.query(Attempt).filter(
                Attempt.user_id == user_id,
                Attempt.concept_id == concept_id,
            ).all()
            
            if len(attempts) == 0:
                # New content - always show
                filtered_content.append(content)
            else:
                # Has attempts - show only if not fully mastered
                correct = sum(1 for a in attempts if a.is_correct)
                accuracy = correct / len(attempts) if attempts else 0
                
                if accuracy < 0.95:  # Not fully mastered
                    filtered_content.append(content)
                else:
                    hidden_content.append(content)  # Hide mastered content
        
        return {
            "success": True,
            "visible_content": filtered_content,
            "hidden_content_count": len(hidden_content),
            "total_visible": len(filtered_content),
            "message": f"Showing {len(filtered_content)} relevant topics. {len(hidden_content)} mastered topics hidden.",
        }
    
    @staticmethod
    def get_focused_learning_view(
        db: Session,
        user_id: int,
    ) -> dict:
        """Get simplified, focused learning view"""
        
        # Get the top priority concept
        all_concepts = db.query(Concept).filter(
            Concept.user_id == user_id
        ).all()
        
        if not all_concepts:
            return {
                "success": False,
                "error": "No concepts to learn",
            }
        
        # Find highest priority
        best_concept = None
        best_score = -1
        
        for concept in all_concepts:
            priority = ContentCurationService.calculate_concept_priority(
                db, user_id, concept.id
            )
            if priority["priority_score"] > best_score:
                best_score = priority["priority_score"]
                best_concept = {
                    "id": concept.id,
                    "name": concept.concept_name,
                    "priority_score": priority["priority_score"],
                }
        
        return {
            "success": True,
            "focus_concept": best_concept,
            "message": "Here's your ONE focus for optimal learning today",
            "why_this": "This concept is the best use of your learning time right now",
            "other_concepts_available": len(all_concepts) - 1,
            "recommendation": "Master this first, then move on to other concepts",
        }
    
    @staticmethod
    def recommend_content_order(
        db: Session,
        user_id: int,
    ) -> dict:
        """Recommend optimal order to learn concepts"""
        
        concepts = db.query(Concept).filter(
            Concept.user_id == user_id
        ).all()
        
        if not concepts:
            return {
                "success": False,
                "error": "No concepts available",
            }
        
        # Score all concepts
        concept_scores = []
        for concept in concepts:
            priority = ContentCurationService.calculate_concept_priority(
                db, user_id, concept.id
            )
            concept_scores.append({
                "concept_id": concept.id,
                "concept_name": concept.concept_name,
                "priority_score": priority["priority_score"],
            })
        
        # Sort by priority
        concept_scores.sort(key=lambda x: x["priority_score"], reverse=True)
        
        # Add learning order
        ordered_concepts = []
        for i, concept in enumerate(concept_scores):
            ordered_concepts.append({
                "learning_order": i + 1,
                "concept_id": concept["concept_id"],
                "concept_name": concept["concept_name"],
                "priority_score": concept["priority_score"],
                "focus_level": "High" if i < 3 else "Medium" if i < 6 else "Low",
            })
        
        return {
            "success": True,
            "recommended_learning_order": ordered_concepts,
            "total_concepts": len(ordered_concepts),
            "high_priority_count": sum(1 for c in ordered_concepts if c["focus_level"] == "High"),
            "message": "Follow this order for optimal learning progression",
        }
    
    @staticmethod
    def reduce_cognitive_load(
        db: Session,
        user_id: int,
        daily_concepts: int = 1,
    ) -> dict:
        """Reduce overwhelm by focusing on fewer concepts"""
        
        # Get top N by priority
        all_concepts = db.query(Concept).filter(
            Concept.user_id == user_id
        ).all()
        
        if not all_concepts:
            return {"success": False, "error": "No concepts"}
        
        # Score and sort
        concept_scores = []
        for concept in all_concepts:
            priority = ContentCurationService.calculate_concept_priority(
                db, user_id, concept.id
            )
            concept_scores.append({
                "concept_id": concept.id,
                "concept_name": concept.concept_name,
                "priority_score": priority["priority_score"],
            })
        
        concept_scores.sort(key=lambda x: x["priority_score"], reverse=True)
        
        # Show only daily concepts
        focused_concepts = concept_scores[:daily_concepts]
        hidden_count = len(all_concepts) - daily_concepts
        
        return {
            "success": True,
            "show_these_concepts": focused_concepts,
            "other_concepts_hidden": hidden_count,
            "message": f"Focus on {daily_concepts} concept(s) today. {hidden_count} others are hidden to reduce overwhelm.",
            "cognitive_load_reduction": True,
            "recommendation": "Master these first, then reveal more",
        }