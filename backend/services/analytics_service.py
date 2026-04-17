from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.attempt import Attempt
from backend.models.concept import Concept
from backend.models.learning_profile import LearningProfile
from datetime import datetime, timedelta
import statistics

class AnalyticsService:
    """Provide comprehensive learning analytics"""
    
    @staticmethod
    def get_learning_heatmap(
        db: Session,
        user_id: int,
        days: int = 30,
    ) -> dict:
        """Get heatmap of learning activity"""
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.created_at >= cutoff_date,
        ).all()
        
        if not attempts:
            return {
                "heatmap": {},
                "total_days_active": 0,
                "total_attempts": 0,
            }
        
        # Group by date
        daily_activity = {}
        for attempt in attempts:
            date_key = attempt.created_at.date().isoformat()
            if date_key not in daily_activity:
                daily_activity[date_key] = 0
            daily_activity[date_key] += 1
        
        return {
            "success": True,
            "heatmap": daily_activity,
            "total_days_active": len(daily_activity),
            "total_attempts": len(attempts),
            "average_attempts_per_day": len(attempts) / len(daily_activity) if daily_activity else 0,
            "most_active_day": max(daily_activity.items(), key=lambda x: x[1])[0] if daily_activity else None,
        }
    
    @staticmethod
    def get_concept_mastery_matrix(
        db: Session,
        user_id: int,
    ) -> dict:
        """Get mastery status for all concepts"""
        
        concepts = db.query(Concept).filter(Concept.user_id == user_id).all()
        
        if not concepts:
            return {
                "success": False,
                "error": "No concepts",
            }
        
        mastery_data = []
        for concept in concepts:
            attempts = db.query(Attempt).filter(
                Attempt.user_id == user_id,
                Attempt.concept_id == concept.id,
            ).all()
            
            if attempts:
                correct = sum(1 for a in attempts if a.is_correct)
                accuracy = correct / len(attempts)
                status = "Mastered" if accuracy >= 0.9 else "Proficient" if accuracy >= 0.7 else "Learning"
            else:
                accuracy = 0
                status = "Not Started"
            
            mastery_data.append({
                "concept_id": concept.id,
                "concept_name": concept.concept_name,
                "mastery_percentage": int(accuracy * 100),
                "status": status,
                "attempts": len(attempts),
            })
        
        return {
            "success": True,
            "mastery_matrix": mastery_data,
            "concepts_mastered": sum(1 for m in mastery_data if m["status"] == "Mastered"),
            "concepts_learning": sum(1 for m in mastery_data if m["status"] == "Learning"),
            "total_concepts": len(mastery_data),
        }
    
    @staticmethod
    def get_learning_trends(
        db: Session,
        user_id: int,
        days: int = 30,
    ) -> dict:
        """Get trending learning patterns"""
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.created_at >= cutoff_date,
        ).order_by(Attempt.created_at).all()
        
        if len(attempts) < 2:
            return {
                "success": False,
                "error": "Not enough data",
            }
        
        # Split into two halves
        mid = len(attempts) // 2
        first_half = attempts[:mid]
        second_half = attempts[mid:]
        
        # Calculate accuracy for each half
        first_accuracy = sum(1 for a in first_half if a.is_correct) / len(first_half) if first_half else 0
        second_accuracy = sum(1 for a in second_half if a.is_correct) / len(second_half) if second_half else 0
        
        # Determine trend
        if second_accuracy > first_accuracy + 0.1:
            trend = "Improving"
            trend_score = 1
        elif second_accuracy < first_accuracy - 0.1:
            trend = "Declining"
            trend_score = -1
        else:
            trend = "Stable"
            trend_score = 0
        
        # Speed trend
        first_speed = statistics.mean([a.response_time for a in first_half if a.response_time]) if first_half else 60
        second_speed = statistics.mean([a.response_time for a in second_half if a.response_time]) if second_half else 60
        
        speed_trend = "Faster" if second_speed < first_speed else "Slower" if second_speed > first_speed else "Same"
        
        return {
            "success": True,
            "accuracy_trend": trend,
            "accuracy_trend_score": trend_score,
            "first_half_accuracy": round(first_accuracy, 3),
            "second_half_accuracy": round(second_accuracy, 3),
            "speed_trend": speed_trend,
            "first_half_avg_speed": round(first_speed, 1),
            "second_half_avg_speed": round(second_speed, 1),
            "interpretation": f"Your accuracy is {trend.lower()}, and you're getting {speed_trend.lower()}",
        }
    
    @staticmethod
    def get_learning_style_effectiveness(
        db: Session,
        user_id: int,
    ) -> dict:
        """Measure effectiveness of different learning styles"""
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).all()
        
        if not attempts:
            return {
                "success": False,
                "error": "No data",
            }
        
        # Group by learning style
        style_data = {}
        for attempt in attempts:
            style = attempt.learning_style_used or "unknown"
            if style not in style_data:
                style_data[style] = []
            style_data[style].append(attempt.is_correct)
        
        # Calculate effectiveness
        effectiveness = []
        for style, results in style_data.items():
            accuracy = sum(results) / len(results) if results else 0
            effectiveness.append({
                "learning_style": style,
                "attempts": len(results),
                "accuracy": round(accuracy, 3),
                "effectiveness_score": round(accuracy * 100),
            })
        
        # Sort by effectiveness
        effectiveness.sort(key=lambda x: x["effectiveness_score"], reverse=True)
        
        best_style = effectiveness[0] if effectiveness else None
        
        return {
            "success": True,
            "effectiveness_by_style": effectiveness,
            "most_effective_style": best_style["learning_style"] if best_style else None,
            "recommendation": f"Focus on {best_style['learning_style']} learning for best results" if best_style else None,
        }
    
    @staticmethod
    def get_time_analytics(
        db: Session,
        user_id: int,
    ) -> dict:
        """Analyze time spent learning"""
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).all()
        
        if not attempts:
            return {
                "success": False,
                "error": "No data",
            }
        
        # Calculate time metrics
        total_time = sum(a.time_spent for a in attempts if a.time_spent)
        response_times = [a.response_time for a in attempts if a.response_time]
        
        avg_response_time = statistics.mean(response_times) if response_times else 0
        min_response_time = min(response_times) if response_times else 0
        max_response_time = max(response_times) if response_times else 0
        
        return {
            "success": True,
            "total_learning_time_minutes": round(total_time / 60, 1),
            "total_learning_time_hours": round(total_time / 3600, 1),
            "average_problem_time_seconds": round(avg_response_time, 1),
            "fastest_problem_seconds": round(min_response_time, 1),
            "slowest_problem_seconds": round(max_response_time, 1),
            "total_attempts": len(attempts),
            "average_time_per_attempt": round(total_time / len(attempts), 1) if attempts else 0,
        }
    
    @staticmethod
    def get_comprehensive_dashboard(
        db: Session,
        user_id: int,
    ) -> dict:
        """Get complete learning dashboard"""
        
        # Get all analytics
        heatmap = AnalyticsService.get_learning_heatmap(db, user_id)
        mastery = AnalyticsService.get_concept_mastery_matrix(db, user_id)
        trends = AnalyticsService.get_learning_trends(db, user_id)
        style_eff = AnalyticsService.get_learning_style_effectiveness(db, user_id)
        time_data = AnalyticsService.get_time_analytics(db, user_id)
        
        return {
            "success": True,
            "dashboard": {
                "activity_heatmap": heatmap,
                "concept_mastery": mastery,
                "learning_trends": trends,
                "style_effectiveness": style_eff,
                "time_analytics": time_data,
            },
            "generated_at": datetime.utcnow().isoformat(),
        }
    
    @staticmethod
    def get_growth_insights(
        db: Session,
        user_id: int,
    ) -> dict:
        """Generate insights about learning growth"""
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).all()
        
        if len(attempts) < 5:
            return {
                "success": False,
                "error": "Not enough data for growth analysis",
            }
        
        # Calculate growth
        first_5 = attempts[:5]
        last_5 = attempts[-5:]
        
        first_accuracy = sum(1 for a in first_5 if a.is_correct) / len(first_5)
        last_accuracy = sum(1 for a in last_5 if a.is_correct) / len(last_5)
        
        growth = ((last_accuracy - first_accuracy) / first_accuracy * 100) if first_accuracy > 0 else 0
        
        return {
            "success": True,
            "initial_accuracy": round(first_accuracy, 3),
            "current_accuracy": round(last_accuracy, 3),
            "growth_percentage": round(growth, 1),
            "growth_trend": "Growing" if growth > 5 else "Stable" if growth > -5 else "Declining",
            "interpretation": f"You've improved by {growth:.1f}% since you started!",
        }