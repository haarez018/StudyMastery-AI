from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.models.document import Document
from backend.services.auth_service import AuthService
from backend.services.pdf_service import PDFService
from backend.services.content_generator import ContentGenerator
from backend.utils.security import decode_token
from backend.utils.constants import ERROR_MESSAGES
import uuid

router = APIRouter(prefix="/api/documents", tags=["documents"])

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

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    token: str = None,
    db: Session = Depends(get_db)
):
    """Upload and process document"""
    # Get current user
    user = get_current_user(token, db)
    
    # Validate file
    is_valid, message = PDFService.validate_file(file.filename, file.size or 0)
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    
    try:
        # Save file
        unique_filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = PDFService.save_uploaded_file(file, unique_filename)
        
        # Extract text from PDF
        raw_content = PDFService.extract_text_from_pdf(file_path)
        
        # Save document to database
        document = Document(
            user_id=user.id,
            filename=unique_filename,
            file_path=file_path,
            original_filename=file.filename,
            raw_content=raw_content,
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        return {
            "success": True,
            "message": "Document uploaded successfully",
            "document_id": document.id,
            "filename": file.filename,
            "content_preview": raw_content[:200] + "..." if len(raw_content) > 200 else raw_content,
        }
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/list")
def list_documents(token: str = None, db: Session = Depends(get_db)):
    """Get all documents for current user"""
    user = get_current_user(token, db)
    
    documents = db.query(Document).filter(Document.user_id == user.id).all()
    
    return {
        "success": True,
        "documents": [
            {
                "id": doc.id,
                "filename": doc.original_filename,
                "uploaded_at": doc.uploaded_at,
            }
            for doc in documents
        ]
    }

@router.get("/{document_id}")
def get_document(document_id: int, token: str = None, db: Session = Depends(get_db)):
    """Get document details"""
    user = get_current_user(token, db)
    
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    return {
        "id": document.id,
        "filename": document.original_filename,
        "uploaded_at": document.uploaded_at,
        "content": document.raw_content,
    }