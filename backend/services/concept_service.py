from sqlalchemy.orm import Session
from backend.models.concept import Concept
from backend.schemas.concept import ConceptCreate

class ConceptService:
    @staticmethod
    def create_concept(db: Session, concept_data: ConceptCreate, user_id: int, document_id: int = None) -> Concept:
        """Create a new concept"""
        concept = Concept(
            concept_name=concept_data.concept_name,
            definition=concept_data.definition,
            user_id=user_id,
            document_id=document_id,
        )
        db.add(concept)
        db.commit()
        db.refresh(concept)
        return concept
    
    @staticmethod
    def get_concepts_by_user(db: Session, user_id: int) -> list:
        """Get all concepts for a user"""
        return db.query(Concept).filter(Concept.user_id == user_id).all()
    
    @staticmethod
    def get_concepts_by_document(db: Session, document_id: int) -> list:
        """Get all concepts for a document"""
        return db.query(Concept).filter(Concept.document_id == document_id).all()
    
    @staticmethod
    def get_concept_by_id(db: Session, concept_id: int) -> Concept:
        """Get concept by ID"""
        return db.query(Concept).filter(Concept.id == concept_id).first()
    
    @staticmethod
    def delete_concept(db: Session, concept_id: int) -> bool:
        """Delete a concept"""
        concept = db.query(Concept).filter(Concept.id == concept_id).first()
        if concept:
            db.delete(concept)
            db.commit()
            return True
        return False