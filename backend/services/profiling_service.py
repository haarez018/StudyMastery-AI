from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.attempt import Attempt
from backend.models.learning_profile import LearningProfile
from backend.models.user import User
import statistics

class ProfilingService:
    """Passive neural profiling - learn how the user thinks"""
    
    @staticmethod
    def initialize_profile(db: Session, user_id: int) -> LearningProfile:
        """Create initial learning profile for user"""
        existing = db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()
        if existing:
            return existing
        
        profile = LearningProfile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile
    
    @staticmethod
    def record_attempt(
        db: Session,
        user_id: int,
        concept_id: int,
        is_correct: bool,
        accuracy: float,
        confidence: float = None,
        time_spent: int = None,
        response_time: int = None,
        problem_type: str = "multiple_choice",
        difficulty_level: int = 1,
        learning_style_used: str = None,
        interest_context: str = None,
    ) -> Attempt:
        """Record a single attempt and update profile"""
        
        # Create attempt record
        attempt = Attempt(
            user_id=user_id,
            concept_id=concept_id,
            is_correct=is_correct,
            accuracy=accuracy,
            confidence=confidence,
            time_spent_seconds=time_spent,
            response_time_seconds=response_time,
            problem_type=problem_type,
            difficulty_level=difficulty_level,
            learning_style_used=learning_style_used,
            interest_context=interest_context,
        )
        
        db.add(attempt)
        db.commit()
        db.refresh(attempt)
        
        # Update profile with new attempt
        ProfilingService.update_profile(db, user_id)
        
        return attempt
    
    @staticmethod
    def update_profile(db: Session, user_id: int) -> LearningProfile:
        """Update profile based on all attempts so far"""
        
        profile = db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()
        if not profile:
            profile = ProfilingService.initialize_profile(db, user_id)
        
        # Get all attempts
        attempts = db.query(Attempt).filter(Attempt.user_id == user_id).all()
        
        if not attempts:
            return profile
        
        # Calculate basic stats
        profile.total_attempts = len(attempts)
        profile.total_correct = sum(1 for a in attempts if a.is_correct)
        
        # Get unique concepts
        unique_concepts = db.query(func.count(func.distinct(Attempt.concept_id))).filter(
            Attempt.user_id == user_id
        ).scalar()
        profile.total_concepts_explored = unique_concepts or 0
        
        # Calculate averages
        accuracies = [a.accuracy for a in attempts if a.accuracy is not None]
        if accuracies:
            profile.average_accuracy = statistics.mean(accuracies)
        
        confidences = [a.confidence for a in attempts if a.confidence is not None]
        if confidences:
            profile.average_confidence = statistics.mean(confidences)
        
        response_times = [a.response_time_seconds for a in attempts if a.response_time_seconds]
        if response_times:
            profile.average_response_time = statistics.mean(response_times)
        
        # Detect learning styles from attempt data
        ProfilingService._detect_learning_styles(db, profile, attempts)
        
        # Detect emotional patterns
        ProfilingService._detect_emotional_patterns(profile, attempts)
        
        # Calculate profile strength (confidence in this profile)
        profile.profile_strength = min(profile.total_attempts / 50.0, 1.0)  # 50 attempts = 100% confidence
        
        db.commit()
        db.refresh(profile)
        return profile
    
    @staticmethod
    def _detect_learning_styles(db: Session, profile: LearningProfile, attempts: list) -> None:
        """Detect which learning styles work best for this user"""
        
        # Group attempts by learning style
        style_data = {}
        for style in ["visual", "spatial", "logical", "emotional", "kinesthetic"]:
            style_attempts = [a for a in attempts if a.learning_style_used == style]
            if style_attempts:
                accuracy = statistics.mean([a.accuracy for a in style_attempts])
                style_data[style] = accuracy
        
        # Normalize scores to 0-100
        if style_data:
            max_accuracy = max(style_data.values())
            for style, accuracy in style_data.items():
                normalized = (accuracy / max_accuracy) * 100 if max_accuracy > 0 else 50
                setattr(profile, f"{style}_score", normalized)
        
        # Set primary style (highest score)
        if style_data:
            primary = max(style_data.items(), key=lambda x: x[1])[0]
            profile.primary_style = primary
    
    @staticmethod
    def _detect_emotional_patterns(profile: LearningProfile, attempts: list) -> None:
        """Detect frustration and boredom patterns"""
        
        if not attempts:
            return
        
        # Frustration: happens after repeated failures
        recent_attempts = attempts[-10:] if len(attempts) >= 10 else attempts
        failures_in_row = 0
        max_failures = 0
        
        for attempt in recent_attempts:
            if not attempt.is_correct:
                failures_in_row += 1
                max_failures = max(max_failures, failures_in_row)
            else:
                failures_in_row = 0
        
        profile.frustration_threshold = max(1.0 - (max_failures / 5.0), 0.0)
        
        # Engagement: if accuracy too high, they're bored
        if profile.average_accuracy > 0.95:
            profile.boredom_threshold = 0.3
        elif profile.average_accuracy < 0.50:
            profile.frustration_threshold = min(profile.frustration_threshold, 0.3)
        
        # Confidence calibration: do they know when they're right?
        if profile.average_confidence and profile.average_accuracy:
            profile.confidence_accuracy_ratio = profile.average_confidence / profile.average_accuracy if profile.average_accuracy > 0 else 0
    
    @staticmethod
    def get_profile(db: Session, user_id: int) -> dict:
        """Get user's current learning profile"""
        profile = db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()
        
        if not profile:
            profile = ProfilingService.initialize_profile(db, user_id)
        
        return {
            "user_id": user_id,
            "primary_style": profile.primary_style,
            "styles": {
                "visual": profile.visual_score,
                "spatial": profile.spatial_score,
                "logical": profile.logical_score,
                "emotional": profile.emotional_score,
                "kinesthetic": profile.kinesthetic_score,
            },
            "stats": {
                "total_attempts": profile.total_attempts,
                "accuracy": round(profile.average_accuracy, 3),
                "confidence": round(profile.average_confidence, 3),
                "avg_response_time": round(profile.average_response_time, 2),
                "concepts_explored": profile.total_concepts_explored,
            },
            "emotional": {
                "frustration_level": round(1.0 - profile.frustration_threshold, 3),
                "boredom_level": round(1.0 - profile.boredom_threshold, 3),
                "confidence_level": round(profile.confidence_level, 3),
            },
            "profile_strength": round(profile.profile_strength, 3),
        }
    
    @staticmethod
    def should_switch_strategy(db: Session, user_id: int, recent_attempts: int = 5) -> dict:
        """Detect if user is frustrated or bored and needs strategy switch"""
        
        profile = db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()
        if not profile:
            return {"should_switch": False, "reason": "No data"}
        
        # Get recent attempts
        recent = db.query(Attempt).filter(
            Attempt.user_id == user_id
        ).order_by(Attempt.created_at.desc()).limit(recent_attempts).all()
        
        if not recent:
            return {"should_switch": False, "reason": "No recent attempts"}
        
        recent_accuracy = statistics.mean([a.accuracy for a in recent])
        
        # Too many failures - frustrated
        failures = sum(1 for a in recent if not a.is_correct)
        if failures >= recent_attempts * 0.7:  # 70% failure rate
            return {
                "should_switch": True,
                "reason": "frustration",
                "recommendation": "Simplify approach, switch to easier style",
            }
        
        # Too many successes - bored
        if recent_accuracy > 0.95:
            return {
                "should_switch": True,
                "reason": "boredom",
                "recommendation": "Increase difficulty, add challenge",
            }
        
        return {"should_switch": False, "reason": "Optimal engagement"}