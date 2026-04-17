from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from backend.models.attempt import Attempt
from backend.models.learning_profile import LearningProfile
import statistics

class EngagementService:
    """Track and optimize student engagement"""
    
    # Format types that cycle every 10-15 minutes
    FORMATS = [
        "reading",      # Text explanation
        "problems",     # Practice problems
        "video",        # Video explanation
        "project",      # Hands-on project
        "game",         # Gamified quiz
        "story",        # Narrative learning
    ]
    
    ACHIEVEMENTS = {
        "first_attempt": {"name": "First Step", "description": "Completed first attempt", "points": 10},
        "5_correct": {"name": "Getting Started", "description": "5 correct answers", "points": 25},
        "10_correct": {"name": "On a Roll", "description": "10 correct answers", "points": 50},
        "perfect_session": {"name": "Perfect Session", "description": "100% accuracy in session", "points": 100},
        "speed_demon": {"name": "Speed Demon", "description": "Answered 10 questions in < 5 min", "points": 75},
        "consistent": {"name": "Consistent Learner", "description": "7-day study streak", "points": 200},
        "expert": {"name": "Expert", "description": "Mastered a concept", "points": 250},
        "teacher": {"name": "Teacher", "description": "Helped 3 other learners", "points": 150},
    }
    
    @staticmethod
    def get_next_format(
        db: Session,
        user_id: int,
        current_format: str = None,
    ) -> dict:
        """Get next format to switch to (every 10-15 min)"""
        
        if not current_format:
            return {
                "next_format": EngagementService.FORMATS[0],
                "reason": "Starting fresh",
                "recommendation": "Start with reading to understand",
            }
        
        # Get profile to detect emotion
        profile = db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()
        
        current_index = EngagementService.FORMATS.index(current_format) if current_format in EngagementService.FORMATS else 0
        next_index = (current_index + 1) % len(EngagementService.FORMATS)
        next_format = EngagementService.FORMATS[next_index]
        
        # Adapt based on emotion
        if profile:
            if profile.frustration_threshold < 0.3:  # Student is frustrated
                # Switch to easier format
                next_format = "story"  # Stories are comforting
                return {
                    "next_format": next_format,
                    "reason": "Frustration detected",
                    "recommendation": "Switch to story-based learning to reduce stress",
                }
            elif profile.boredom_threshold < 0.3:  # Student is bored
                # Switch to harder format
                next_format = "game"  # Games are more engaging
                return {
                    "next_format": next_format,
                    "reason": "Boredom detected",
                    "recommendation": "Switch to gamified quiz to increase challenge",
                }
        
        return {
            "current_format": current_format,
            "next_format": next_format,
            "reason": "Variety prevents boredom",
            "recommendation": f"Switch from {current_format} to {next_format}",
        }
    
    @staticmethod
    def track_session_progress(
        db: Session,
        user_id: int,
        session_id: str = None,
    ) -> dict:
        """Track progress in current session"""
        
        if not session_id:
            return {
                "session_started": True,
                "session_id": "new_session",
                "elapsed_time": 0,
                "attempts_in_session": 0,
            }
        
        # Get attempts in this session (rough estimate by time)
        cutoff_time = datetime.utcnow() - timedelta(hours=2)
        
        session_attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.created_at >= cutoff_time,
        ).all()
        
        correct_count = sum(1 for a in session_attempts if a.is_correct)
        accuracy = (correct_count / len(session_attempts)) if session_attempts else 0
        
        return {
            "session_id": session_id,
            "attempts_in_session": len(session_attempts),
            "correct_in_session": correct_count,
            "accuracy_in_session": round(accuracy, 3),
            "concepts_covered": len(set(a.concept_id for a in session_attempts)),
        }
    
    @staticmethod
    def calculate_engagement_score(
        db: Session,
        user_id: int,
        days: int = 7,
    ) -> dict:
        """Calculate overall engagement score"""
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id,
            Attempt.created_at >= cutoff_date,
        ).all()
        
        if not attempts:
            return {
                "engagement_score": 0,
                "level": "None - no activity",
                "interpretation": "Start studying!",
            }
        
        # Engagement factors
        # 1. Frequency (attempts per day)
        frequency = len(attempts) / days
        frequency_score = min(frequency / 10, 1.0)  # Max out at 10/day
        
        # 2. Consistency (how spread out?)
        dates = sorted(set(a.created_at.date() for a in attempts))
        consistency_score = len(dates) / days  # Days studied / total days
        
        # 3. Accuracy (are they successful?)
        correct_count = sum(1 for a in attempts if a.is_correct)
        accuracy_score = correct_count / len(attempts) if attempts else 0
        
        # 4. Confidence (are they confident AND right?)
        confidences = [a.confidence for a in attempts if a.confidence]
        confidence_score = statistics.mean(confidences) if confidences else 0.5
        
        # Overall engagement = weighted average
        engagement_score = (
            frequency_score * 0.3 +
            consistency_score * 0.3 +
            accuracy_score * 0.2 +
            confidence_score * 0.2
        )
        
        engagement_percentage = int(engagement_score * 100)
        
        # Levels
        if engagement_percentage >= 80:
            level = "Highly Engaged"
            interpretation = "Amazing dedication! Keep it up!"
        elif engagement_percentage >= 60:
            level = "Engaged"
            interpretation = "Great effort! You're making progress."
        elif engagement_percentage >= 40:
            level = "Moderate"
            interpretation = "Good start. Push for consistency."
        elif engagement_percentage >= 20:
            level = "Low"
            interpretation = "Try studying more regularly."
        else:
            level = "Minimal"
            interpretation = "Time to start your journey!"
        
        return {
            "engagement_score": engagement_percentage,
            "level": level,
            "interpretation": interpretation,
            "frequency_score": round(frequency_score, 2),
            "consistency_score": round(consistency_score, 2),
            "accuracy_score": round(accuracy_score, 2),
            "confidence_score": round(confidence_score, 2),
        }
    
    @staticmethod
    def get_earned_achievements(
        db: Session,
        user_id: int,
    ) -> dict:
        """Get achievements earned by user"""
        
        attempts = db.query(Attempt).filter(Attempt.user_id == user_id).all()
        
        earned = []
        
        # Check for achievements
        if len(attempts) >= 1:
            earned.append(EngagementService.ACHIEVEMENTS["first_attempt"])
        
        correct_count = sum(1 for a in attempts if a.is_correct)
        
        if correct_count >= 5:
            earned.append(EngagementService.ACHIEVEMENTS["5_correct"])
        if correct_count >= 10:
            earned.append(EngagementService.ACHIEVEMENTS["10_correct"])
        
        # Perfect session (all correct in recent attempts)
        recent = attempts[-10:] if len(attempts) >= 10 else attempts
        if recent and all(a.is_correct for a in recent):
            earned.append(EngagementService.ACHIEVEMENTS["perfect_session"])
        
        # Consistency (study multiple days)
        days_studied = len(set(a.created_at.date() for a in attempts))
        if days_studied >= 7:
            earned.append(EngagementService.ACHIEVEMENTS["consistent"])
        
        # Check for mastery
        from backend.models.learning_profile import LearningProfile
        profile = db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()
        if profile and profile.profile_strength >= 0.8:
            earned.append(EngagementService.ACHIEVEMENTS["expert"])
        
        return {
            "achievements_earned": len(earned),
            "total_points": sum(a["points"] for a in earned),
            "achievements": earned,
        }
    
    @staticmethod
    def generate_celebration_message(
        accuracy: float,
        attempts_in_session: int,
        concepts_covered: int,
    ) -> dict:
        """Generate celebration message at session end"""
        
        messages = {
            "excellent": [
                "🌟 Outstanding work! You're on fire!",
                "🎯 Perfect accuracy! You're a master!",
                "⚡ Incredible performance!",
            ],
            "great": [
                "🎉 Great job! Keep it up!",
                "💪 Solid progress! Well done!",
                "👏 Excellent work!",
            ],
            "good": [
                "👍 Good effort! You're improving!",
                "📈 Nice progress! Keep going!",
                "✨ Good session!",
            ],
            "ok": [
                "📚 Keep practicing! You'll get there!",
                "💡 Every attempt helps you learn!",
                "🌱 You're growing! Don't give up!",
            ],
        }
        
        # Determine level
        if accuracy >= 0.9:
            level = "excellent"
        elif accuracy >= 0.75:
            level = "great"
        elif accuracy >= 0.6:
            level = "good"
        else:
            level = "ok"
        
        import random
        celebration = random.choice(messages[level])
        
        return {
            "celebration": celebration,
            "accuracy": round(accuracy, 3),
            "concepts_covered": concepts_covered,
            "attempts": attempts_in_session,
            "level": level,
            "unlocked_features": ["streaks", "badges", "leaderboard"] if level == "excellent" else [],
        }
    
    @staticmethod
    def get_engagement_recommendations(
        db: Session,
        user_id: int,
    ) -> dict:
        """Get personalized recommendations to boost engagement"""
        
        engagement = EngagementService.calculate_engagement_score(db, user_id)
        achievements = EngagementService.get_earned_achievements(db, user_id)
        
        recommendations = []
        
        # Based on engagement level
        if engagement["engagement_score"] < 40:
            recommendations.append({
                "action": "Build habit",
                "suggestion": "Study for just 15 minutes daily to build momentum",
                "reward": "2x points for 7-day streak",
            })
        
        if engagement["consistency_score"] < 0.5:
            recommendations.append({
                "action": "Be consistent",
                "suggestion": "Study at the same time each day",
                "reward": "Consistency badge after 5 days",
            })
        
        if engagement["accuracy_score"] < 0.6:
            recommendations.append({
                "action": "Focus on weak areas",
                "suggestion": "Review concepts where you're struggling",
                "reward": "Mastery badge for 80%+ accuracy",
            })
        
        # Suggest next challenge
        if achievements["achievements_earned"] < 5:
            recommendations.append({
                "action": "Unlock achievements",
                "suggestion": f"You've earned {achievements['achievements_earned']}/8 achievements",
                "reward": "Work towards 'Expert' badge",
            })
        
        return {
            "engagement_level": engagement["level"],
            "recommendations": recommendations,
            "next_milestone": "10 correct answers" if sum(1 for a in db.query(Attempt).filter(Attempt.user_id == user_id).all() if a.is_correct) < 10 else "Perfect session",
        }