from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.attempt import Attempt
from backend.models.concept import Concept
from backend.models.learning_profile import LearningProfile
from datetime import datetime, timedelta
import statistics
import math

class AssessmentService:
    """Track knowledge and predict understanding"""
    
    @staticmethod
    def calculate_mastery_level(
        db: Session,
        user_id: int,
        concept_id: int,
    ) -> dict:
        """Calculate mastery level for a specific concept"""
        
        # Get all attempts for this concept
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id == concept_id,
        ).all()
        
        if not attempts:
            return {
                "concept_id": concept_id,
                "mastery_level": 0,
                "mastery_percentage": 0,
                "attempts_count": 0,
                "status": "Not started",
            }
        
        # Calculate metrics
        correct_count = sum(1 for a in attempts if a.is_correct)
        total_count = len(attempts)
        accuracy = correct_count / total_count if total_count > 0 else 0
        
        # Mastery = accuracy × confidence × consistency
        accuracies = [a.accuracy for a in attempts if a.accuracy]
        consistency = 1.0 if len(accuracies) < 2 else min(accuracies) / max(accuracies)
        
        confidences = [a.confidence for a in attempts if a.confidence]
        avg_confidence = statistics.mean(confidences) if confidences else 0.5
        
        mastery = accuracy * avg_confidence * consistency
        mastery_percentage = int(mastery * 100)
        
        # Determine status
        if mastery_percentage >= 80:
            status = "Mastered"
        elif mastery_percentage >= 60:
            status = "Proficient"
        elif mastery_percentage >= 40:
            status = "Developing"
        else:
            status = "Beginning"
        
        return {
            "concept_id": concept_id,
            "mastery_level": round(mastery, 3),
            "mastery_percentage": mastery_percentage,
            "accuracy": round(accuracy, 3),
            "confidence": round(avg_confidence, 3),
            "consistency": round(consistency, 3),
            "attempts_count": total_count,
            "correct_count": correct_count,
            "status": status,
        }
    
    @staticmethod
    def predict_retention(
        db: Session,
        user_id: int,
        concept_id: int,
        days_ahead: int = 7,
    ) -> dict:
        """Predict retention using Ebbinghaus forgetting curve"""
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id == concept_id,
        ).order_by(Attempt.created_at.desc()).all()
        
        if not attempts:
            return {
                "concept_id": concept_id,
                "prediction": "Unknown - no data",
                "retention_percentage": 0,
                "days_ahead": days_ahead,
            }
        
        # Get last attempt
        last_attempt = attempts[0]
        current_accuracy = last_attempt.accuracy
        
        # Ebbinghaus forgetting curve: R = e^(-t/S)
        # R = retention, t = time, S = strength of memory (related to accuracy)
        # Higher accuracy = stronger memory (slower forgetting)
        
        memory_strength = 1 + (current_accuracy * 10)  # 1-11 scale
        retention_factor = math.exp(-days_ahead / memory_strength)
        retention_percentage = int(retention_factor * current_accuracy * 100)
        retention_percentage = max(0, retention_percentage)  # Can't be negative
        
        return {
            "concept_id": concept_id,
            "current_accuracy": round(current_accuracy, 3),
            "retention_percentage": retention_percentage,
            "days_ahead": days_ahead,
            "memory_strength": round(memory_strength, 2),
            "prediction": f"{retention_percentage}% retention in {days_ahead} days",
        }
    
    @staticmethod
    def predict_exam_performance(
        db: Session,
        user_id: int,
        concept_ids: list = None,
    ) -> dict:
        """Predict exam score based on current mastery"""
        
        if not concept_ids:
            # Get all concepts user has attempted
            concept_ids = db.query(func.distinct(Attempt.concept_id)).filter(
                Attempt.user_id == user_id
            ).all()
            concept_ids = [c[0] for c in concept_ids]
        
        if not concept_ids:
            return {
                "predicted_score": 0,
                "confidence": "Low - no data",
                "predicted_grade": "N/A",
            }
        
        # Calculate mastery for each concept
        masteries = []
        for concept_id in concept_ids:
            mastery = AssessmentService.calculate_mastery_level(db, user_id, concept_id)
            masteries.append(mastery["mastery_level"])
        
        # Predicted score = average mastery
        avg_mastery = statistics.mean(masteries) if masteries else 0
        predicted_score = int(avg_mastery * 100)
        
        # Grade conversion (standard)
        if predicted_score >= 90:
            grade = "A"
        elif predicted_score >= 80:
            grade = "B"
        elif predicted_score >= 70:
            grade = "C"
        elif predicted_score >= 60:
            grade = "D"
        else:
            grade = "F"
        
        # Confidence based on number of attempts
        total_attempts = db.query(func.count(Attempt.id)).filter(
            Attempt.user_id == user_id,
            Attempt.concept_id.in_(concept_ids)
        ).scalar()
        
        if total_attempts >= 30:
            confidence = "High"
        elif total_attempts >= 15:
            confidence = "Medium"
        else:
            confidence = "Low"
        
        return {
            "predicted_score": predicted_score,
            "predicted_grade": grade,
            "confidence": confidence,
            "concepts_assessed": len(concept_ids),
            "total_attempts": total_attempts,
            "average_mastery": round(avg_mastery, 3),
        }
    
    @staticmethod
    def get_knowledge_dashboard(
        db: Session,
        user_id: int,
    ) -> dict:
        """Get comprehensive knowledge dashboard"""
        
        # Get all concepts
        concepts = db.query(Concept).filter(Concept.user_id == user_id).all()
        
        if not concepts:
            return {
                "user_id": user_id,
                "total_concepts": 0,
                "overall_mastery": 0,
                "concepts": [],
                "dashboard_data": {},
            }
        
        # Calculate mastery for each concept
        concept_data = []
        masteries = []
        
        for concept in concepts:
            mastery = AssessmentService.calculate_mastery_level(db, user_id, concept.id)
            retention = AssessmentService.predict_retention(db, user_id, concept.id, days_ahead=7)
            
            concept_data.append({
                "concept_id": concept.id,
                "concept_name": concept.concept_name,
                "mastery": mastery["mastery_percentage"],
                "status": mastery["status"],
                "accuracy": mastery["accuracy"],
                "attempts": mastery["attempts_count"],
                "retention_7days": retention["retention_percentage"],
            })
            
            masteries.append(mastery["mastery_level"])
        
        # Overall stats
        overall_mastery = int(statistics.mean(masteries) * 100) if masteries else 0
        
        # Exam prediction
        exam_prediction = AssessmentService.predict_exam_performance(
            db, user_id, [c.id for c in concepts]
        )
        
        # Breakdown by status
        status_breakdown = {
            "mastered": len([c for c in concept_data if c["status"] == "Mastered"]),
            "proficient": len([c for c in concept_data if c["status"] == "Proficient"]),
            "developing": len([c for c in concept_data if c["status"] == "Developing"]),
            "beginning": len([c for c in concept_data if c["status"] == "Beginning"]),
        }
        
        return {
            "user_id": user_id,
            "total_concepts": len(concepts),
            "overall_mastery": overall_mastery,
            "status_breakdown": status_breakdown,
            "concepts": concept_data,
            "exam_prediction": exam_prediction,
            "dashboard_generated_at": datetime.utcnow().isoformat(),
        }
    
    @staticmethod
    def identify_weak_areas(
        db: Session,
        user_id: int,
        threshold: int = 50,
    ) -> dict:
        """Identify concepts where student struggles"""
        
        concepts = db.query(Concept).filter(Concept.user_id == user_id).all()
        
        weak_areas = []
        for concept in concepts:
            mastery = AssessmentService.calculate_mastery_level(db, user_id, concept.id)
            
            if mastery["mastery_percentage"] < threshold:
                weak_areas.append({
                    "concept_id": concept.id,
                    "concept_name": concept.concept_name,
                    "mastery": mastery["mastery_percentage"],
                    "status": mastery["status"],
                    "attempts": mastery["attempts_count"],
                    "recommendation": f"Focus more on {concept.concept_name}",
                })
        
        return {
            "user_id": user_id,
            "weak_areas_found": len(weak_areas),
            "threshold": threshold,
            "weak_areas": sorted(weak_areas, key=lambda x: x["mastery"]),
        }
    
    @staticmethod
    def get_progress_report(
        db: Session,
        user_id: int,
        days: int = 7,
    ) -> dict:
        """Get progress report over time period"""
        
        # Get attempts in time period
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.created_at >= cutoff_date,
        ).all()
        
        if not attempts:
            return {
                "user_id": user_id,
                "period_days": days,
                "total_attempts": 0,
                "progress": "No activity",
            }
        
        # Calculate progress
        correct_count = sum(1 for a in attempts if a.is_correct)
        accuracy = correct_count / len(attempts)
        
        # Trend (improving?)
        first_half = attempts[:len(attempts)//2]
        second_half = attempts[len(attempts)//2:]
        
        first_half_accuracy = (
            sum(1 for a in first_half if a.is_correct) / len(first_half)
            if first_half else 0
        )
        second_half_accuracy = (
            sum(1 for a in second_half if a.is_correct) / len(second_half)
            if second_half else 0
        )
        
        trend = "Improving" if second_half_accuracy > first_half_accuracy else "Needs focus"
        
        # Unique concepts
        unique_concepts = len(set(a.concept_id for a in attempts))
        
        return {
            "user_id": user_id,
            "period_days": days,
            "total_attempts": len(attempts),
            "correct_attempts": correct_count,
            "accuracy": round(accuracy, 3),
            "unique_concepts": unique_concepts,
            "trend": trend,
            "recommendation": "Keep up the good work!" if trend == "Improving" else "Try focusing on weak areas",
        }