"""
FastAPI Main Application
Face Detection & Recognition System
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logger import logger
from app.db.database import init_db
from app.api import health, detect, recognize, register, faces

# Initialize database
init_db()
logger.info("Database initialized")

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="Face Detection and Recognition API using YOLOv8-face and InsightFace"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers with /api prefix
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(detect.router, prefix="/api", tags=["Detection"])
app.include_router(recognize.router, prefix="/api", tags=["Recognition"])
app.include_router(register.router, prefix="/api", tags=["Registration"])
app.include_router(faces.router, prefix="/api", tags=["Face Management"])

logger.info(f"FastAPI application started: {settings.API_TITLE} v{settings.API_VERSION}")


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("=" * 50)
    logger.info("Face Recognition API Starting...")
    logger.info(f"Models Directory: {settings.MODELS_DIR}")
    logger.info(f"Data Directory: {settings.DATA_DIR}")
    logger.info(f"Database: {settings.DATABASE_URL}")
    logger.info("=" * 50)


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("Face Recognition API Shutting Down...")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True,
        log_level="info"
    )
