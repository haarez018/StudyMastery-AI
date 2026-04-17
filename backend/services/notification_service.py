from datetime import datetime, timedelta
import json

class NotificationService:
    """Handle notifications and reminders"""
    
    @staticmethod
    def generate_learning_reminder(
        user_name: str,
        days_since_last_activity: int,
    ) -> dict:
        """Generate personalized learning reminder"""
        
        if days_since_last_activity == 1:
            message = f"Hey {user_name}! Ready to continue your learning journey? 📚"
            urgency = "low"
        elif days_since_last_activity <= 3:
            message = f"{user_name}, let's keep the momentum going! 🚀"
            urgency = "medium"
        else:
            message = f"{user_name}, we miss you! Come back and start learning! 💪"
            urgency = "high"
        
        return {
            "type": "reminder",
            "title": "Continue Learning",
            "message": message,
            "urgency": urgency,
            "action": "Start Studying",
            "action_url": "/study",
        }
    
    @staticmethod
    def generate_achievement_notification(
        achievement_name: str,
        achievement_icon: str,
    ) -> dict:
        """Generate achievement notification"""
        
        return {
            "type": "achievement",
            "title": f"Achievement Unlocked! 🏆",
            "message": f"You earned the '{achievement_name}' badge!",
            "icon": achievement_icon,
            "action": "View Achievements",
            "action_url": "/achievements",
            "show_confetti": True,
        }
    
    @staticmethod
    def generate_milestone_notification(
        milestone: str,
        progress: int,
    ) -> dict:
        """Generate milestone notification"""
        
        return {
            "type": "milestone",
            "title": "Milestone Reached! 🎉",
            "message": f"You've reached {milestone}! You're {progress}% of the way there!",
            "action": "Keep Going",
            "urgency": "medium",
        }
    
    @staticmethod
    def generate_daily_goal_notification(
        goal_minutes: int,
        completed_minutes: int,
    ) -> dict:
        """Generate daily goal notification"""
        
        remaining = goal_minutes - completed_minutes
        percentage = (completed_minutes / goal_minutes) * 100
        
        if percentage >= 100:
            message = f"🎉 You've completed your daily goal of {goal_minutes} minutes!"
            title = "Daily Goal Completed!"
        elif percentage >= 75:
            message = f"Almost there! Just {remaining} more minutes to go! 💪"
            title = "Almost at Your Goal!"
        elif percentage >= 50:
            message = f"Halfway there! {remaining} minutes left. Keep going! 📈"
            title = "Halfway to Your Goal!"
        else:
            message = f"Don't forget about your learning! {remaining} minutes left today."
            title = "Daily Goal Reminder"
        
        return {
            "type": "goal",
            "title": title,
            "message": message,
            "progress": int(percentage),
            "action": "Continue Learning",
            "action_url": "/study",
        }
    
    @staticmethod
    def generate_streak_notification(current_streak: int) -> dict:
        """Generate streak notification"""
        
        if current_streak == 1:
            message = "You're on fire! Keep the streak alive! 🔥"
            title = "Streak Started!"
        elif current_streak == 7:
            message = "Amazing! 7 day streak! You're unstoppable! 🚀"
            title = "7-Day Streak!"
        elif current_streak == 30:
            message = "30 day streak! You're a learning legend! 👑"
            title = "30-Day Streak!"
        else:
            message = f"{current_streak} day streak! Keep it going! 🔥"
            title = f"{current_streak}-Day Streak!"
        
        return {
            "type": "streak",
            "title": title,
            "message": message,
            "streak_count": current_streak,
            "show_celebration": current_streak % 7 == 0,
        }
    
    @staticmethod
    def generate_concept_mastery_notification(
        concept_name: str,
        mastery_percentage: int,
    ) -> dict:
        """Generate concept mastery notification"""
        
        if mastery_percentage >= 90:
            message = f"🌟 Excellent! You've mastered {concept_name}!"
            title = "Concept Mastered!"
            action = "View Your Progress"
        elif mastery_percentage >= 70:
            message = f"Great progress on {concept_name}! Keep practicing! 💪"
            title = "Strong Understanding!"
            action = "Continue Learning"
        else:
            message = f"You're making progress on {concept_name}. Keep going! 📈"
            title = "Keep Practicing!"
            action = "More Practice"
        
        return {
            "type": "mastery",
            "title": title,
            "message": message,
            "concept": concept_name,
            "mastery_percentage": mastery_percentage,
            "action": action,
        }
    
    @staticmethod
    def generate_career_insight_notification(
        concept: str,
        career: str,
    ) -> dict:
        """Generate career-related insight notification"""
        
        return {
            "type": "career_insight",
            "title": "Did You Know? 💡",
            "message": f"The concept '{concept}' is crucial in the {career} field!",
            "action": "Explore Career",
            "action_url": "/career/explore",
        }
    
    @staticmethod
    def generate_simulation_available_notification(
        concept_name: str,
    ) -> dict:
        """Generate simulation available notification"""
        
        return {
            "type": "simulation",
            "title": "Interactive Simulation Ready! 🎮",
            "message": f"You can now practice {concept_name} with our interactive lab!",
            "action": "Start Simulation",
            "action_url": "/simulations",
        }
    
    @staticmethod
    def get_notification_preferences() -> dict:
        """Get user notification preferences"""
        
        return {
            "learning_reminders": True,
            "achievement_notifications": True,
            "daily_goals": True,
            "streak_updates": True,
            "career_insights": True,
            "new_content": True,
            "email_notifications": True,
            "push_notifications": True,
            "quiet_hours_start": "22:00",
            "quiet_hours_end": "08:00",
        }
    
    @staticmethod
    def schedule_notifications(user_id: int) -> dict:
        """Schedule optimal notification times"""
        
        return {
            "morning_reminder": {
                "time": "08:00",
                "message_type": "motivation",
                "enabled": True,
            },
            "afternoon_nudge": {
                "time": "14:00",
                "message_type": "goal_progress",
                "enabled": True,
            },
            "evening_celebration": {
                "time": "19:00",
                "message_type": "achievement",
                "enabled": True,
            },
        }
    
    @staticmethod
    def batch_notifications(notifications: list) -> dict:
        """Batch multiple notifications"""
        
        return {
            "count": len(notifications),
            "notifications": notifications,
            "priority": "high" if any(n.get("urgency") == "high" for n in notifications) else "normal",
        }