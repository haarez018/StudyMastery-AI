from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.attempt import Attempt
from backend.models.user import User
from datetime import datetime, timedelta
import json

class MotivationSystem:
    """Gamification and motivation features"""
    
    def __init__(self):
        pass
    
    @staticmethod
    def calculate_points(
        is_correct: bool,
        difficulty: str = "medium",
        time_spent: int = 0,
    ) -> int:
        """Calculate points earned from attempt"""
        
        base_points = {
            "easy": 10,
            "medium": 25,
            "hard": 50,
        }.get(difficulty, 25)
        
        # Bonus for correctness
        if is_correct:
            points = base_points
        else:
            points = base_points // 2  # Half points for incorrect
        
        # Speed bonus (faster = more points)
        if time_spent and time_spent < 30:
            points += 10
        elif time_spent and time_spent < 60:
            points += 5
        
        return points
    
    @staticmethod
    def check_achievement_unlocked(
        db: Session,
        user_id: int,
        achievement_type: str,
    ) -> dict:
        """Check if student unlocked an achievement"""
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).all()
        
        achievements = {
            "first_attempt": {
                "name": "First Step",
                "description": "Complete your first problem",
                "icon": "🎯",
                "requirement": len(attempts) >= 1,
            },
            "five_attempts": {
                "name": "Getting Started",
                "description": "Complete 5 problems",
                "icon": "⭐",
                "requirement": len(attempts) >= 5,
            },
            "ten_attempts": {
                "name": "Building Momentum",
                "description": "Complete 10 problems",
                "icon": "🚀",
                "requirement": len(attempts) >= 10,
            },
            "perfect_score": {
                "name": "Perfect!",
                "description": "Get 100% on a problem",
                "icon": "💯",
                "requirement": any(a.accuracy == 1.0 for a in attempts),
            },
            "streak_five": {
                "name": "On Fire!",
                "description": "5 correct answers in a row",
                "icon": "🔥",
                "requirement": MotivationSystem._check_streak(attempts, 5),
            },
            "high_accuracy": {
                "name": "Accuracy Master",
                "description": "Maintain 90%+ accuracy",
                "icon": "🎓",
                "requirement": MotivationSystem._check_high_accuracy(attempts, 0.9),
            },
            "consistent_learner": {
                "name": "Consistent",
                "description": "Learn 7 days in a row",
                "icon": "📅",
                "requirement": MotivationSystem._check_consistency(db, user_id, 7),
            },
        }
        
        achievement = achievements.get(achievement_type, {})
        
        if achievement.get("requirement"):
            return {
                "success": True,
                "unlocked": True,
                "achievement": achievement,
            }
        else:
            return {
                "success": True,
                "unlocked": False,
                "achievement": achievement,
            }
    
    @staticmethod
    def _check_streak(attempts: list, streak_length: int) -> bool:
        """Check if user has a streak"""
        if not attempts:
            return False
        
        current_streak = 0
        for attempt in reversed(attempts):
            if attempt.is_correct:
                current_streak += 1
                if current_streak >= streak_length:
                    return True
            else:
                current_streak = 0
        
        return False
    
    @staticmethod
    def _check_high_accuracy(attempts: list, threshold: float) -> bool:
        """Check if user has high accuracy"""
        if len(attempts) < 5:
            return False
        
        recent = attempts[-5:]
        accuracy = sum(1 for a in recent if a.is_correct) / len(recent)
        return accuracy >= threshold
    
    @staticmethod
    def _check_consistency(db: Session, user_id: int, days: int) -> bool:
        """Check if user learned on consecutive days"""
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).order_by(Attempt.created_at.desc()).all()
        
        if not attempts:
            return False
        
        consecutive_days = 1
        current_date = attempts[0].created_at.date()
        
        for attempt in attempts[1:]:
            attempt_date = attempt.created_at.date()
            if (current_date - attempt_date).days == 1:
                consecutive_days += 1
                current_date = attempt_date
            else:
                break
        
        return consecutive_days >= days
    
    @staticmethod
    def get_user_stats(
        db: Session,
        user_id: int,
    ) -> dict:
        """Get gamification statistics"""
        
        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).all()
        
        if not attempts:
            return {
                "points": 0,
                "level": 1,
                "attempts": 0,
                "accuracy": 0,
                "streak": 0,
            }
        
        # Calculate points
        total_points = sum(
            MotivationSystem.calculate_points(
                a.is_correct,
                difficulty="medium",
                time_spent=a.response_time or 0,
            )
            for a in attempts
        )
        
        # Calculate level
        level = 1 + (total_points // 100)
        
        # Calculate accuracy
        correct = sum(1 for a in attempts if a.is_correct)
        accuracy = (correct / len(attempts) * 100) if attempts else 0
        
        # Calculate streak
        current_streak = 0
        for attempt in reversed(attempts):
            if attempt.is_correct:
                current_streak += 1
            else:
                break
        
        return {
            "success": True,
            "points": total_points,
            "level": level,
            "attempts": len(attempts),
            "correct_answers": correct,
            "accuracy_percentage": round(accuracy, 1),
            "current_streak": current_streak,
            "next_level_points": (level + 1) * 100,
            "points_to_next_level": ((level + 1) * 100) - total_points,
        }
    
    @staticmethod
    def get_daily_challenge(
        db: Session,
        user_id: int,
    ) -> dict:
        """Generate daily learning challenge"""
        
        return {
            "success": True,
            "challenge_title": "Daily Master Challenge",
            "challenge_description": "Complete 3 problems with 100% accuracy today",
            "reward": {
                "points": 50,
                "badge": "Daily Master",
                "icon": "⭐",
            },
            "deadline": "End of today",
            "difficulty": "medium",
        }
    
    @staticmethod
    def generate_celebration_message(
        achievement: str,
        points_earned: int = 0,
    ) -> dict:
        """Generate celebratory message"""
        
        messages = {
            "first_attempt": "🎉 Welcome to your learning journey!",
            "perfect_score": "🌟 PERFECT SCORE! You're on fire!",
            "level_up": f"🚀 LEVEL UP! You earned {points_earned} points!",
            "achievement_unlock": "🏆 Achievement Unlocked! Great job!",
            "streak": "🔥 On Fire! Keep the streak alive!",
        }
        
        message = messages.get(achievement, "Great work! Keep learning!")
        
        return {
            "success": True,
            "message": message,
            "emoji": "🎉",
            "show_confetti": True,
        }
    
    @staticmethod
    def get_leaderboard(
        db: Session,
        limit: int = 10,
    ) -> dict:
        """Get top learners leaderboard"""
        
        # Get all users with their attempts
        user_attempts = db.query(
            User.id,
            User.full_name,
            func.count(Attempt.id).label("attempt_count"),
            func.avg(Attempt.accuracy).label("avg_accuracy"),
        ).join(Attempt).group_by(User.id).order_by(
            func.count(Attempt.id).desc()
        ).limit(limit).all()
        
        leaderboard = []
        for rank, (user_id, name, attempt_count, avg_accuracy) in enumerate(user_attempts, 1):
            # Calculate points
            points = attempt_count * 25  # Rough estimate
            
            leaderboard.append({
                "rank": rank,
                "name": name,
                "attempts": attempt_count,
                "accuracy": round(avg_accuracy * 100, 1) if avg_accuracy else 0,
                "points": points,
                "level": 1 + (points // 100),
            })
        
        return {
            "success": True,
            "leaderboard": leaderboard,
            "total_users": len(leaderboard),
        }
    
    @staticmethod
    def get_motivation_boost(
        user_performance: float,
    ) -> dict:
        """Generate personalized motivation"""
        
        if user_performance >= 0.9:
            message = "You're doing AMAZING! Keep up this incredible momentum! 🚀"
            emoji = "🌟"
        elif user_performance >= 0.7:
            message = "Great progress! You're on the right track! Keep going! 💪"
            emoji = "⭐"
        elif user_performance >= 0.5:
            message = "You're learning! Every attempt makes you stronger! 📈"
            emoji = "💡"
        else:
            message = "Don't give up! Learning takes practice. You've got this! 💪"
            emoji = "🎯"
        
        return {
            "success": True,
            "message": message,
            "emoji": emoji,
            "performance_level": user_performance,
        }