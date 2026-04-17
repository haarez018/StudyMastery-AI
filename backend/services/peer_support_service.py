from sqlalchemy.orm import Session
from backend.models.user import User
from datetime import datetime

class PeerSupportService:
    """Manage peer support, forums, and Q&A"""
    
    @staticmethod
    def create_forum_post(
        user_id: int,
        concept_id: int,
        title: str,
        description: str,
    ) -> dict:
        """Create a forum post"""
        return {
            "post_id": f"POST_{user_id}_{int(datetime.utcnow().timestamp())}",
            "title": title,
            "description": description,
            "author_id": user_id,
            "concept_id": concept_id,
            "created_at": datetime.utcnow().isoformat(),
            "replies": 0,
            "upvotes": 0,
            "status": "published",
        }
    
    @staticmethod
    def create_question(
        user_id: int,
        concept_id: int,
        question: str,
        context: str = None,
    ) -> dict:
        """Post a question for peers"""
        return {
            "question_id": f"Q_{user_id}_{int(datetime.utcnow().timestamp())}",
            "question": question,
            "context": context,
            "asked_by": user_id,
            "concept_id": concept_id,
            "answers": 0,
            "helpful_votes": 0,
            "created_at": datetime.utcnow().isoformat(),
        }
    
    @staticmethod
    def answer_question(
        question_id: str,
        user_id: int,
        answer: str,
    ) -> dict:
        """Answer a peer's question"""
        return {
            "answer_id": f"A_{question_id}_{user_id}",
            "question_id": question_id,
            "answered_by": user_id,
            "answer": answer,
            "helpful_count": 0,
            "created_at": datetime.utcnow().isoformat(),
            "posted": True,
        }
    
    @staticmethod
    def get_forum_topics(concept_id: int = None) -> dict:
        """Get forum topics"""
        return {
            "topics": [
                {
                    "topic_id": 1,
                    "title": "Common misconceptions",
                    "posts": 12,
                    "active_users": 5,
                    "last_activity": "2 hours ago",
                },
                {
                    "topic_id": 2,
                    "title": "Real-world applications",
                    "posts": 8,
                    "active_users": 3,
                    "last_activity": "30 mins ago",
                },
            ],
            "total_topics": 2,
        }
    
    @staticmethod
    def get_trending_discussions() -> dict:
        """Get trending forum discussions"""
        return {
            "trending": [
                {
                    "post_id": "POST_1",
                    "title": "How to master this concept?",
                    "views": 250,
                    "replies": 15,
                    "upvotes": 45,
                },
                {
                    "post_id": "POST_2",
                    "title": "Real-world examples",
                    "views": 180,
                    "replies": 12,
                    "upvotes": 38,
                },
            ]
        }
    
    @staticmethod
    def create_study_group(
        creator_id: int,
        group_name: str,
        concept_ids: list,
    ) -> dict:
        """Create a study group"""
        return {
            "group_id": f"GROUP_{creator_id}_{int(datetime.utcnow().timestamp())}",
            "name": group_name,
            "creator": creator_id,
            "members": [creator_id],
            "concepts": concept_ids,
            "created_at": datetime.utcnow().isoformat(),
            "message": "Study group created!",
        }
    
    @staticmethod
    def join_study_group(group_id: str, user_id: int) -> dict:
        """Join a study group"""
        return {
            "group_id": group_id,
            "user_id": user_id,
            "joined": True,
            "message": "You've joined the group!",
        }
    
    @staticmethod
    def get_peer_reputation(db: Session, user_id: int) -> dict:
        """Get user's peer reputation"""
        return {
            "user_id": user_id,
            "reputation_score": 250,
            "helpful_answers": 12,
            "questions_answered": 8,
            "forum_posts": 15,
            "badge_level": "Expert Helper",
            "badges": ["Helpful", "Active", "Mentor"],
        }
    
    @staticmethod
    def get_study_groups(user_id: int) -> dict:
        """Get user's study groups"""
        return {
            "groups": [
                {
                    "group_id": "GROUP_1",
                    "name": "Calculus Masters",
                    "members": 5,
                    "concepts": ["Derivatives", "Integrals"],
                    "active": True,
                },
            ],
            "total_groups": 1,
        }