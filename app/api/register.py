"""
Face registration endpoint
"""
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, Form
from pydantic import BaseModel
from sqlalchemy.orm import Session
import numpy as np
import cv2
import uuid
from pathlib import Path

from ..services.face_service import FaceService
from ..db.database import get_db
from ..core.config import settings
from ..core.logger import logger

router = APIRouter()
face_service = FaceService()


class RegisterRequest(BaseModel):
    """Request model for face registration"""
    name: str
    image: str  # Base64 encoded image


@router.post("/register")
async def register_face(
    name: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Register a new face
    
    Args:
        name: Person's name
        file: Face image file
        db: Database session
        
    Returns:
        Registration result with ID and status
    """
    try:
        # Read image file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Save image
        image_filename = f"{name}_{uuid.uuid4().hex[:8]}.jpg"
        image_path = settings.REGISTERED_FACES_DIR / image_filename
        cv2.imwrite(str(image_path), image)
        
        # Register face
        result = face_service.register_face(image, name, db)
        
        if result["status"] == "error":
            raise HTTPException(status_code=400, detail=result["message"])
        
        logger.info(f"Registered face: {name}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in register endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/register/base64")
async def register_face_base64(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new face from base64 image
    
    Args:
        request: Registration request with name and base64 image
        db: Database session
        
    Returns:
        Registration result
    """
    try:
        from ..utils.image_utils import base64_to_image
        
        # Decode base64 to image
        image = base64_to_image(request.image)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid base64 image")
        
        # Save image
        image_filename = f"{request.name}_{uuid.uuid4().hex[:8]}.jpg"
        image_path = settings.REGISTERED_FACES_DIR / image_filename
        cv2.imwrite(str(image_path), image)
        
        # Register face
        result = face_service.register_face(image, request.name, db)
        
        if result["status"] == "error":
            raise HTTPException(status_code=400, detail=result["message"])
        
        logger.info(f"Registered face (base64): {request.name}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in register base64 endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))
