"""
Database repository for CRUD operations
"""
import json
import numpy as np
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from .models import Face


class FaceRepository:
    """Repository for face CRUD operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def add_face(self, name: str, embedding: np.ndarray, image_path: Optional[str] = None) -> Face:
        """
        Add a new face to database
        
        Args:
            name: Person's name
            embedding: Face embedding (512-dim numpy array)
            image_path: Path to saved image
            
        Returns:
            Created Face object
        """
        # Convert embedding to JSON string
        embedding_json = json.dumps(embedding.tolist())
        
        face = Face(
            name=name,
            embedding=embedding_json,
            image_path=image_path
        )
        
        self.db.add(face)
        self.db.commit()
        self.db.refresh(face)
        
        return face
    
    def get_face_by_id(self, face_id: str) -> Optional[Face]:
        """
        Get face by ID
        
        Args:
            face_id: Face UUID
            
        Returns:
            Face object or None
        """
        return self.db.query(Face).filter(Face.id == face_id).first()
    
    def get_face_by_name(self, name: str) -> Optional[Face]:
        """
        Get face by name
        
        Args:
            name: Person's name
            
        Returns:
            Face object or None
        """
        return self.db.query(Face).filter(Face.name == name).first()
    
    def get_all_faces(self) -> List[Face]:
        """
        Get all faces from database
        
        Returns:
            List of Face objects
        """
        return self.db.query(Face).all()
    
    def get_all_embeddings(self) -> List[Dict]:
        """
        Get all embeddings with metadata
        
        Returns:
            List of dicts with id, name, and embedding
        """
        faces = self.get_all_faces()
        
        result = []
        for face in faces:
            embedding = np.array(json.loads(face.embedding))
            result.append({
                "id": face.id,
                "name": face.name,
                "embedding": embedding,
                "image_path": face.image_path
            })
        
        return result
    
    def update_face(self, face_id: str, name: Optional[str] = None, 
                   embedding: Optional[np.ndarray] = None) -> Optional[Face]:
        """
        Update face information
        
        Args:
            face_id: Face UUID
            name: New name (optional)
            embedding: New embedding (optional)
            
        Returns:
            Updated Face object or None
        """
        face = self.get_face_by_id(face_id)
        
        if face is None:
            return None
        
        if name is not None:
            face.name = name
        
        if embedding is not None:
            face.embedding = json.dumps(embedding.tolist())
        
        self.db.commit()
        self.db.refresh(face)
        
        return face
    
    def delete_face(self, face_id: str) -> bool:
        """
        Delete face by ID
        
        Args:
            face_id: Face UUID
            
        Returns:
            True if deleted, False if not found
        """
        face = self.get_face_by_id(face_id)
        
        if face is None:
            return False
        
        self.db.delete(face)
        self.db.commit()
        
        return True
    
    def count_faces(self) -> int:
        """
        Count total faces in database
        
        Returns:
            Total number of faces
        """
        return self.db.query(Face).count()
