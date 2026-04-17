from backend.database import SessionLocal, init_db
from backend.models.user import User
from backend.models.concept import Concept
from backend.models.learning_profile import LearningProfile
from backend.services.auth_service import AuthService
from datetime import datetime

def seed_database():
    """Populate database with real sample data"""
    db = SessionLocal()
    
    try:
        # Create a test user
        hashed_password = AuthService.hash_password("test123456")
        user = User(
            email="demo@studymastery.ai",
            name="Demo Learner",
            hashed_password=hashed_password,
            created_at=datetime.utcnow()
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✅ Created user: {user.email}")
        
        # Create learning profile
        profile = LearningProfile(
            user_id=user.id,
            learning_style="visual",
            preferred_difficulty="intermediate",
            topics_of_interest=["Mathematics", "Science", "Technology"],
            created_at=datetime.utcnow()
        )
        db.add(profile)
        db.commit()
        print(f"✅ Created learning profile")
        
        # Create sample concepts
        concepts_data = [
            {
                "name": "Algebra Fundamentals",
                "description": "Learn the basics of algebraic equations",
                "difficulty": "beginner",
                "category": "Mathematics",
            },
            {
                "name": "Calculus Derivatives",
                "description": "Understand derivatives and their applications",
                "difficulty": "advanced",
                "category": "Mathematics",
            },
            {
                "name": "Photosynthesis",
                "description": "How plants convert sunlight into energy",
                "difficulty": "intermediate",
                "category": "Biology",
            },
            {
                "name": "Machine Learning Basics",
                "description": "Introduction to ML and neural networks",
                "difficulty": "intermediate",
                "category": "Technology",
            },
            {
                "name": "Quantum Physics",
                "description": "The nature of matter and energy at atomic level",
                "difficulty": "advanced",
                "category": "Physics",
            },
        ]
        
        for concept_data in concepts_data:
            concept = Concept(
                name=concept_data["name"],
                description=concept_data["description"],
                difficulty=concept_data["difficulty"],
                category=concept_data["category"],
                created_at=datetime.utcnow()
            )
            db.add(concept)
        
        db.commit()
        print(f"✅ Created {len(concepts_data)} sample concepts")
        
        print("\n🎉 Database seeded successfully!")
        print(f"Test login: demo@studymastery.ai / test123456")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
    seed_database()