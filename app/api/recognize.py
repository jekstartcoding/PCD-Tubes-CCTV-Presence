"""
Face recognition endpoint
"""
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
import numpy as np
import cv2

from ..services.face_service import FaceService
from ..db.database import get_db
from ..core.logger import logger

router = APIRouter()
face_service = FaceService()


class RecognizeRequest(BaseModel):
    """Request model for face recognition"""
    image: str  # Base64 encoded image


@router.post("/recognize")
async def recognize_face(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Recognize face in uploaded image
    
    Args:
        file: Image file containing face
        db: Database session
        
    Returns:
        Recognition result with name, score, and bbox
    """
    try:
        # Read image file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Recognize face
        result = face_service.recognize_face(image, db)
        
        logger.info(f"Recognition request: {result.get('name', 'unknown')}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error in recognize endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/recognize/base64")
async def recognize_face_base64(
    request: RecognizeRequest,
    db: Session = Depends(get_db)
):
    """
    Recognize face in base64 encoded image
    
    Args:
        request: Request containing base64 image
        db: Database session
        
    Returns:
        Recognition result
    """
    try:
        from ..utils.image_utils import base64_to_image
        
        # Decode base64 to image
        image = base64_to_image(request.image)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid base64 image")
        
        # Recognize face
        result = face_service.recognize_face(image, db)
        
        logger.info(f"Recognition request (base64): {result.get('name', 'unknown')}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error in recognize base64 endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/recognize/multiple")
async def recognize_multiple_faces(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Recognize multiple faces in uploaded image
    
    Args:
        file: Image file containing faces
        db: Database session
        
    Returns:
        List of recognition results
    """
    try:
        # Read image file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Recognize faces
        results = face_service.recognize_multiple_faces(image, db)
        
        logger.info(f"Multiple recognition request: found {len(results)} face(s)")
        
        return {
            "status": "success",
            "count": len(results),
            "faces": results
        }
        
    except Exception as e:
        logger.error(f"Error in recognize multiple endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))
