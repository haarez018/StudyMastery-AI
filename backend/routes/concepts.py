from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.schemas.concept import ConceptCreate
from backend.services.auth_service import AuthService
from backend.services.concept_service import ConceptService
from backend.services.content_generator import ContentGenerator
from backend.utils.security import decode_token

router = APIRouter(prefix="/api/concepts", tags=["concepts"])

def get_current_user(token: str = None, db: Session = Depends(get_db)) -> User:
    """Get current user from token"""
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No token provided")
    
    email = decode_token(token)
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    user = AuthService.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    return user

@router.post("/extract-from-document/{document_id}")
def extract_concepts_from_document(
    document_id: int,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Extract concepts from document using Claude"""
    user = get_current_user(token, db)
    
    # Get document
    from backend.models.document import Document
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    try:
        # Extract concepts using Claude
        generator = ContentGenerator()
        result = generator.extract_concepts(document.raw_content)
        
        if not result["success"]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result.get("error"))
        
        # Save concepts to database
        saved_concepts = []
        for concept_data in result["concepts"]:
            concept = ConceptService.create_concept(
                db,
                ConceptCreate(
                    concept_name=concept_data["name"],
                    definition=concept_data["definition"]
                ),
                user.id,
                document_id
            )
            saved_concepts.append({
                "id": concept.id,
                "name": concept.concept_name,
                "definition": concept.definition,
            })
        
        return {
            "success": True,
            "message": "Concepts extracted successfully",
            "concepts": saved_concepts,
        }
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/list")
def list_concepts(token: str = None, db: Session = Depends(get_db)):
    """Get all concepts for current user"""
    user = get_current_user(token, db)
    
    concepts = ConceptService.get_concepts_by_user(db, user.id)
    
    return {
        "success": True,
        "concepts": [
            {
                "id": c.id,
                "name": c.concept_name,
                "definition": c.definition,
                "created_at": c.created_at,
            }
            for c in concepts
        ]
    }

@router.get("/{concept_id}/explain/{learning_style}")
def get_concept_explanation(
    concept_id: int,
    learning_style: str,
    token: str = None,
    db: Session = Depends(get_db)
):
    """Get concept explanation in specific learning style"""
    user = get_current_user(token, db)
    
    # Get concept
    concept = ConceptService.get_concept_by_id(db, concept_id)
    if not concept or concept.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Concept not found")
    
    try:
        generator = ContentGenerator()
        explanation = generator.generate_explanation(concept.concept_name, learning_style)
        
        return {
            "success": True,
            "concept_name": concept.concept_name,
            "learning_style": learning_style,
            "explanation": explanation,
        }
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))