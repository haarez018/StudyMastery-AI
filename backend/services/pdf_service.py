import os
from pathlib import Path
import pdfplumber
from backend.config import settings

class PDFService:
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
            return text
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    @staticmethod
    def save_uploaded_file(file, filename: str) -> str:
        """Save uploaded file to disk"""
        try:
            # Create uploads folder if it doesn't exist
            os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

            # Create file path
            file_path = os.path.join(settings.UPLOAD_DIR, filename)
            
            # Save file
            with open(file_path, "wb") as f:
                f.write(file.file.read())
            
            return file_path
        except Exception as e:
            raise Exception(f"Error saving file: {str(e)}")
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """Delete file from disk"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            raise Exception(f"Error deleting file: {str(e)}")
    
    @staticmethod
    def validate_file(filename: str, file_size: int) -> tuple[bool, str]:
        """Validate uploaded file"""
        # Check file size
        if file_size > settings.MAX_UPLOAD_SIZE:
            return False, "File too large"
        
        # Check file extension
        file_ext = Path(filename).suffix.lower()
        if file_ext.lstrip('.') not in settings.ALLOWED_FILE_TYPES:
            return False, "Invalid file type"
        
        return True, "Valid"