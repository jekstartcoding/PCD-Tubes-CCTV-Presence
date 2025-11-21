"""
Face CRUD endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from ..db.database import get_db
from ..db.repository import FaceRepository
from ..core.logger import logger

router = APIRouter()


class FaceResponse(BaseModel):
    """Response model for face data"""
    id: str
    name: str
    image_path: str = None
    created_at: str


@router.get("/faces")
async def get_all_faces(db: Session = Depends(get_db)):
    """
    Get all registered faces
    
    Args:
        db: Database session
        
    Returns:
        List of all registered faces
    """
    try:
        repo = FaceRepository(db)
        faces = repo.get_all_faces()
        
        result = []
        for face in faces:
            result.append({
                "id": face.id,
                "name": face.name,
                "image_path": face.image_path,
                "created_at": face.created_at.isoformat() if face.created_at else None
            })
        
        logger.info(f"Retrieved {len(result)} faces from database")
        
        return {
            "status": "success",
            "count": len(result),
            "faces": result
        }
        
    except Exception as e:
        logger.error(f"Error getting faces: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/faces/{face_id}")
async def get_face_by_id(face_id: str, db: Session = Depends(get_db)):
    """
    Get face by ID
    
    Args:
        face_id: Face UUID
        db: Database session
        
    Returns:
        Face data
    """
    try:
        repo = FaceRepository(db)
        face = repo.get_face_by_id(face_id)
        
        if face is None:
            raise HTTPException(status_code=404, detail="Face not found")
        
        return {
            "status": "success",
            "face": {
                "id": face.id,
                "name": face.name,
                "image_path": face.image_path,
                "created_at": face.created_at.isoformat() if face.created_at else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting face by ID: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/faces/{face_id}")
async def delete_face(face_id: str, db: Session = Depends(get_db)):
    """
    Delete face by ID
    
    Args:
        face_id: Face UUID
        db: Database session
        
    Returns:
        Deletion status
    """
    try:
        repo = FaceRepository(db)
        success = repo.delete_face(face_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Face not found")
        
        logger.info(f"Deleted face: {face_id}")
        
        return {
            "status": "success",
            "message": f"Face {face_id} deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting face: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/faces/count")
async def count_faces(db: Session = Depends(get_db)):
    """
    Count total registered faces
    
    Args:
        db: Database session
        
    Returns:
        Total count
    """
    try:
        repo = FaceRepository(db)
        count = repo.count_faces()
        
        return {
            "status": "success",
            "count": count
        }
        
    except Exception as e:
        logger.error(f"Error counting faces: {e}")
        raise HTTPException(status_code=500, detail=str(e))
