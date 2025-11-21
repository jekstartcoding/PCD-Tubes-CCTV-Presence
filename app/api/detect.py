"""
Face detection endpoint
"""
from fastapi import APIRouter, File, UploadFile, HTTPException
from pydantic import BaseModel
import numpy as np
import cv2

from ..services.face_service import FaceService
from ..core.logger import logger

router = APIRouter()
face_service = FaceService()


class DetectRequest(BaseModel):
    """Request model for base64 image detection"""
    image: str  # Base64 encoded image


@router.post("/detect")
async def detect_faces(file: UploadFile = File(...)):
    """
    Detect faces in uploaded image
    
    Args:
        file: Uploaded image file
        
    Returns:
        List of detected faces with bounding boxes and confidence scores
    """
    try:
        # Read image file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Detect faces
        detections = face_service.detect_faces(image)
        
        logger.info(f"Detection request: found {len(detections)} face(s)")
        
        return {
            "status": "success",
            "count": len(detections),
            "faces": detections
        }
        
    except Exception as e:
        logger.error(f"Error in detect endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/detect/base64")
async def detect_faces_base64(request: DetectRequest):
    """
    Detect faces in base64 encoded image
    
    Args:
        request: Request containing base64 image
        
    Returns:
        List of detected faces
    """
    try:
        from ..utils.image_utils import base64_to_image
        
        # Decode base64 to image
        image = base64_to_image(request.image)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid base64 image")
        
        # Detect faces
        detections = face_service.detect_faces(image)
        
        logger.info(f"Detection request (base64): found {len(detections)} face(s)")
        
        return {
            "status": "success",
            "count": len(detections),
            "faces": detections
        }
        
    except Exception as e:
        logger.error(f"Error in detect base64 endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))
