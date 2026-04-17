from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
import logging
from datetime import datetime
from contextlib import asynccontextmanager

from backend.config import settings
from backend.database import init_db, get_db
from backend.routes import (
    auth_router,
    documents_router,
    concepts_router,
    interests_router,
    attempts_router,
    problems_router,
    stories_router,
    misconceptions_router,
    assessment_router,
    sessions_router,
    simulations_router,
    pathways_router,
    career_router,
    stuck_detection_router,
    scheduling_router,
    focus_mode_router,
    peer_support_router,
    ai_tutor_router,
    analytics_router,
    motivation_router,
    notifications_router,
    projects_router,
    curation_router,
)

# Setup logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting StudyMasteryAI Server")
    init_db()
    logger.info("Database initialized")
    yield
    # Shutdown
    logger.info("Shutting down StudyMasteryAI Server")

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered learning system that personalizes to how YOUR brain learns",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    logger.error(f"Validation error on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": exc.errors(),
        },
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    logger.error(f"HTTP exception: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "error_id": datetime.utcnow().timestamp(),
        },
    )

# Include routers - NO extra prefix since each router already defines /api/...
logger.info("Loading API routes...")
app.include_router(auth_router, tags=["authentication"])
app.include_router(documents_router, tags=["documents"])
app.include_router(concepts_router, tags=["concepts"])
app.include_router(interests_router, tags=["interests"])
app.include_router(attempts_router, tags=["attempts"])
app.include_router(problems_router, tags=["problems"])
app.include_router(stories_router, tags=["stories"])
app.include_router(misconceptions_router, tags=["misconceptions"])
app.include_router(assessment_router, tags=["assessment"])
app.include_router(sessions_router, tags=["sessions"])
app.include_router(simulations_router, tags=["simulations"])
app.include_router(pathways_router, tags=["pathways"])
app.include_router(career_router, tags=["career"])
app.include_router(stuck_detection_router, tags=["stuck-detection"])
app.include_router(scheduling_router, tags=["scheduling"])
app.include_router(focus_mode_router, tags=["focus-mode"])
app.include_router(peer_support_router, tags=["peer-support"])
app.include_router(ai_tutor_router, tags=["ai-tutor"])
app.include_router(analytics_router, tags=["analytics"])
app.include_router(motivation_router, tags=["motivation"])
app.include_router(notifications_router, tags=["notifications"])
app.include_router(projects_router, tags=["projects"])
app.include_router(curation_router, tags=["curation"])
logger.info("All routes loaded")

# Root endpoint
@app.get("/", tags=["root"])
def read_root():
    """Root endpoint - Welcome message"""
    return {
        "message": "Welcome to StudyMasteryAI",
        "description": "AI-powered learning system",
        "version": settings.APP_VERSION,
        "status": "healthy",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "health": "/health",
        }
    }

# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint - returns server and database status"""
    try:
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "database": db_status,
                "timestamp": datetime.utcnow().isoformat(),
            },
        )

    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": db_status,
        "debug": settings.DEBUG,
        "timestamp": datetime.utcnow().isoformat(),
    }

# API Info endpoint
@app.get("/api/info", tags=["info"])
def api_info():
    """Get API information"""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "features": 17,
        "endpoints": 50,
        "ai_model": settings.OLLAMA_MODEL,
        "database": "SQLite",
        "authentication": "JWT",
    }

# Metrics endpoint (for monitoring)
@app.get("/api/metrics", tags=["monitoring"])
def get_metrics():
    """Get basic metrics"""
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": "calculated_from_startup",
        "requests_processed": "tracked_by_middleware",
        "database_status": "healthy",
    }

if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting {settings.APP_NAME} on http://0.0.0.0:8000")
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
