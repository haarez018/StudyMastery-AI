import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application settings loaded from environment variables"""
    
    # ==================== APP CONFIG ====================
    APP_NAME: str = "StudyMasteryAI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # ==================== SERVER CONFIG ====================
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    RELOAD: bool = DEBUG
    
    # ==================== DATABASE ====================
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./studymastery.db")
    DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", 10))
    DATABASE_MAX_OVERFLOW: int = int(os.getenv("DATABASE_MAX_OVERFLOW", 20))
    DATABASE_POOL_RECYCLE: int = int(os.getenv("DATABASE_POOL_RECYCLE", 3600))
    
    # ==================== SECURITY ====================
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # ==================== CORS ====================
    ALLOWED_ORIGINS: list = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"
    ).split(",")
    ALLOW_CREDENTIALS: bool = True
    ALLOW_METHODS: list = ["*"]
    ALLOW_HEADERS: list = ["*"]
    
    # ==================== OLLAMA (LOCAL LLM) ====================
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    OLLAMA_MAX_TOKENS: int = int(os.getenv("OLLAMA_MAX_TOKENS", 2000))
    OLLAMA_TIMEOUT: int = int(os.getenv("OLLAMA_TIMEOUT", 120))
    
    # ==================== EMAIL ====================
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", 587))
    SMTP_EMAIL: str = os.getenv("SMTP_EMAIL", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM_NAME: str = "StudyMasteryAI"
    SMTP_TLS: bool = True
    
    # ==================== LOGGING ====================
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/app.log")
    
    # ==================== RATE LIMITING ====================
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "True").lower() == "true"
    RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", 100))
    RATE_LIMIT_PERIOD: int = int(os.getenv("RATE_LIMIT_PERIOD", 60))
    
    # ==================== FILE UPLOAD ====================
    MAX_UPLOAD_SIZE: int = int(os.getenv("MAX_UPLOAD_SIZE", 50)) * 1024 * 1024  # 50MB
    ALLOWED_FILE_TYPES: list = ["pdf", "txt", "doc", "docx"]
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")
    
    # ==================== CACHE ====================
    CACHE_ENABLED: bool = os.getenv("CACHE_ENABLED", "True").lower() == "true"
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", 3600))
    
    # ==================== FEATURES ====================
    FEATURES_ENABLED: dict = {
        "story_learning": True,
        "misconception_detection": True,
        "assessment": True,
        "gamification": True,
        "adaptive_pathways": True,
        "simulations": True,
        "career_guidance": True,
        "stuck_detection": True,
        "scheduling": True,
        "focus_mode": True,
        "peer_support": True,
        "ai_tutor": True,
        "analytics": True,
        "notifications": True,
        "motivation": True,
        "content_curation": True,
        "projects": True,
    }
    
    # ==================== VALIDATION ====================
    VERIFY_EMAIL_ON_SIGNUP: bool = os.getenv("VERIFY_EMAIL_ON_SIGNUP", "True").lower() == "true"
    PASSWORD_MIN_LENGTH: int = 8
    PASSWORD_REQUIRE_UPPERCASE: bool = True
    PASSWORD_REQUIRE_NUMBERS: bool = True
    PASSWORD_REQUIRE_SPECIAL: bool = False
    
    # ==================== TIMEOUTS ====================
    REQUEST_TIMEOUT: int = 30
    PDF_PROCESSING_TIMEOUT: int = 60
    AI_RESPONSE_TIMEOUT: int = 120
    
    # ==================== ENVIRONMENT ====================
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    IS_PRODUCTION: bool = ENVIRONMENT == "production"
    
    @property
    def database_url(self) -> str:
        """Get database URL with pool settings"""
        if self.DATABASE_URL.startswith("sqlite"):
            return self.DATABASE_URL
        # For PostgreSQL, include pool settings
        if "?" in self.DATABASE_URL:
            return self.DATABASE_URL
        return f"{self.DATABASE_URL}?pool_size={self.DATABASE_POOL_SIZE}&max_overflow={self.DATABASE_MAX_OVERFLOW}"
    
    def __init__(self):
        """Validate critical settings on initialization"""
        
        if self.IS_PRODUCTION:
            if self.SECRET_KEY == "your-secret-key-change-in-production":
                raise ValueError("SECRET_KEY must be changed in production")
            if not self.SMTP_EMAIL or not self.SMTP_PASSWORD:
                raise ValueError("Email credentials required in production")

# Create settings instance
settings = Settings()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)