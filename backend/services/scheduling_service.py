from backend.services.llm_client import LLMClient
from sqlalchemy.orm import Session
from backend.models.attempt import Attempt
from backend.models.learning_profile import LearningProfile
from datetime import datetime, timedelta
import json
import statistics

class SchedulingService:
    """Smart scheduling for optimal learning"""

    def __init__(self):
        self.llm = LLMClient()

    @staticmethod
    def detect_optimal_learning_times(
        db: Session,
        user_id: int,
    ) -> dict:
        """Detect when user performs best"""

        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).all()

        if len(attempts) < 5:
            return {
                "optimal_times": ["morning", "afternoon"],
                "reason": "Build more data for personalization",
            }

        # Group by hour
        hourly_performance = {}
        for attempt in attempts:
            hour = attempt.created_at.hour
            if hour not in hourly_performance:
                hourly_performance[hour] = []
            hourly_performance[hour].append(attempt.is_correct)

        # Calculate accuracy per hour
        hourly_accuracy = {}
        for hour, results in hourly_performance.items():
            accuracy = sum(results) / len(results)
            hourly_accuracy[hour] = accuracy

        # Find best hours
        best_hours = sorted(hourly_accuracy.items(), key=lambda x: x[1], reverse=True)[:3]
        best_hour_nums = [h[0] for h in best_hours]

        # Convert to time periods
        time_periods = []
        for hour in best_hour_nums:
            if 6 <= hour < 12:
                time_periods.append("morning")
            elif 12 <= hour < 17:
                time_periods.append("afternoon")
            elif 17 <= hour < 21:
                time_periods.append("evening")
            else:
                time_periods.append("night")

        time_periods = list(set(time_periods))

        return {
            "success": True,
            "optimal_times": time_periods,
            "best_hours": best_hour_nums,
            "hourly_accuracy": hourly_accuracy,
        }

    @staticmethod
    def detect_available_slots(user_preferences: dict) -> dict:
        """Detect available learning slots"""

        return {
            "available_slots": [
                {
                    "day": "weekdays",
                    "time": "morning",
                    "duration_minutes": 30,
                    "flexibility": "high",
                },
                {
                    "day": "weekdays",
                    "time": "lunch_break",
                    "duration_minutes": 15,
                    "flexibility": "medium",
                },
                {
                    "day": "weekends",
                    "time": "afternoon",
                    "duration_minutes": 60,
                    "flexibility": "high",
                },
            ],
        }

    def generate_personalized_schedule(
        self,
        db: Session,
        user_id: int,
        available_hours_per_week: int = 5,
    ) -> dict:
        """Generate optimal personalized learning schedule"""

        optimal_times = self.detect_optimal_learning_times(db, user_id)

        prompt = f"""Create an optimal weekly learning schedule.

Optimal Learning Times: {optimal_times.get('optimal_times', ['morning'])}
Available Hours: {available_hours_per_week} per week
Student ID: {user_id}

Generate a structured schedule that:
1. Spreads learning throughout the week
2. Uses optimal times
3. Includes breaks
4. Prevents burnout
5. Includes spaced repetition

Format as JSON:
{{
    "schedule": [
        {{
            "day": "Monday",
            "sessions": [
                {{
                    "time": "08:00-08:30",
                    "activity": "Learn new concept",
                    "duration_minutes": 30,
                    "type": "new_content"
                }},
                {{
                    "time": "12:15-12:30",
                    "activity": "Review yesterday's concept",
                    "duration_minutes": 15,
                    "type": "spaced_repetition"
                }}
            ]
        }}
    ],
    "total_weekly_hours": {available_hours_per_week},
    "sessions_per_week": 7,
    "breaks_included": True,
    "recommendations": ["Recommendation 1", "Recommendation 2"]
}}

Return ONLY valid JSON."""

        try:
            schedule_data = self.llm.generate_json(prompt, max_tokens=2000)

            return {
                "success": True,
                "schedule": schedule_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @staticmethod
    def calculate_daily_goal(
        db: Session,
        user_id: int,
        weekly_hours: int = 5,
    ) -> dict:
        """Calculate daily learning goal"""

        # Spread across 5-6 days
        days_per_week = 5
        minutes_per_day = (weekly_hours * 60) // days_per_week

        return {
            "daily_goal_minutes": minutes_per_day,
            "weekly_goal_hours": weekly_hours,
            "sessions_per_day": 2,
            "session_duration_minutes": minutes_per_day // 2,
            "breakdown": {
                "new_content": "60%",
                "practice": "25%",
                "review": "15%",
            },
        }

    def generate_session_suggestions(
        self,
        db: Session,
        user_id: int,
        current_time: datetime = None,
    ) -> dict:
        """Suggest learning sessions for today"""

        if not current_time:
            current_time = datetime.utcnow()

        prompt = f"""Suggest 2-3 learning sessions for today based on:
- Current time: {current_time.hour}:00
- Goal: 30 minutes of focused learning today
- Include breaks between sessions

Format as JSON:
{{
    "suggested_sessions": [
        {{
            "session_number": 1,
            "suggested_time": "14:00",
            "duration_minutes": 15,
            "type": "new_content",
            "focus": "Learn next concept"
        }},
        {{
            "session_number": 2,
            "suggested_time": "19:00",
            "duration_minutes": 15,
            "type": "practice",
            "focus": "Solve problems"
        }}
    ],
    "total_daily_time": 30,
    "best_session": 1,
    "reasoning": "Why this order is optimal"
}}

Return ONLY valid JSON."""

        try:
            suggestions = self.llm.generate_json(prompt, max_tokens=800)

            return {
                "success": True,
                "suggestions": suggestions,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @staticmethod
    def track_consistency(
        db: Session,
        user_id: int,
    ) -> dict:
        """Track learning consistency"""

        attempts = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).order_by(Attempt.created_at).all()

        if not attempts:
            return {
                "consistency_score": 0,
                "days_active": 0,
                "current_streak": 0,
            }

        # Calculate days active
        dates = set()
        for attempt in attempts:
            dates.add(attempt.created_at.date())

        days_active = len(dates)

        # Calculate current streak
        sorted_dates = sorted(dates, reverse=True)
        current_streak = 1
        for i in range(len(sorted_dates) - 1):
            if (sorted_dates[i] - sorted_dates[i + 1]).days == 1:
                current_streak += 1
            else:
                break

        consistency_score = (current_streak / 30) * 100 if current_streak < 30 else 100

        return {
            "success": True,
            "consistency_score": round(consistency_score, 1),
            "days_active": days_active,
            "current_streak": current_streak,
            "longest_streak": current_streak,  # Simplified
            "consistency_level": "Excellent" if current_streak >= 14 else "Good" if current_streak >= 7 else "Building",
        }

    @staticmethod
    def send_learning_reminder(user_id: int) -> dict:
        """Generate learning reminder"""

        return {
            "reminder_type": "scheduled_session",
            "message": "Time to learn! Your scheduled session is in 15 minutes.",
            "session_time": "14:00",
            "duration_minutes": 30,
            "action": "Start Learning",
            "urgency": "medium",
        }
