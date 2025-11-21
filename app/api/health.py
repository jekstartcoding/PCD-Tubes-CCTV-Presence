"""
Health check endpoint
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    Health check endpoint
    
    Returns:
        Status message
    """
    return {
        "status": "healthy",
        "message": "Face Recognition API is running"
    }


@router.get("/")
async def root():
    """
    Root endpoint
    
    Returns:
        Welcome message
    """
    return {
        "message": "Face Recognition API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "detect": "/detect",
            "recognize": "/recognize",
            "register": "/register",
            "faces": "/faces"
        }
    }
