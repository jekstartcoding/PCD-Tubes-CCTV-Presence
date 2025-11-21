"""
Multi-backend Face Embedder
Supports: InsightFace, DeepFace, face_recognition
"""
import numpy as np
import cv2
from typing import Optional
from ..core.config import settings
from ..core.logger import logger
from .face_recognition_service import get_face_recognition_service


class FaceEmbedder:
    """
    Face embedder with multiple backend support
    Generates face embeddings using available backend
    """
    
    def __init__(self, backend: str = 'auto'):
        """
        Initialize face embedder
        
        Args:
            backend: 'insightface', 'deepface', 'face_recognition', or 'auto'
        """
        self.backend = backend
        
        logger.info(f"Initializing FaceEmbedder with backend: {backend}")
        
        try:
            # Get face recognition service (auto-detects available backend)
            self.service = get_face_recognition_service(backend=backend)
            
            logger.info(f"FaceEmbedder initialized with {self.service.backend} backend")
        except Exception as e:
            logger.error(f"Error initializing FaceEmbedder: {e}")
            raise
    
    def embed(self, face: np.ndarray) -> Optional[np.ndarray]:
        """
        Generate embedding for a face image
        
        Args:
            face: Face image (BGR or RGB format)
            
        Returns:
            Face embedding vector or None if failed
        """
        try:
            # Ensure face is in BGR format (most backends expect this)
            if len(face.shape) == 2:  # Grayscale
                face = cv2.cvtColor(face, cv2.COLOR_GRAY2BGR)
            
            # Extract embedding using the service
            embedding = self.service.extract_embedding(face)
            
            if embedding is not None:
                # Normalize embedding
                embedding = embedding / np.linalg.norm(embedding)
                logger.debug(f"Generated embedding with shape: {embedding.shape}")
            else:
                logger.warning("Failed to generate embedding")
            
            return embedding
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    def embed_direct(self, face_aligned: np.ndarray) -> Optional[np.ndarray]:
        """
        Generate embedding from pre-aligned face
        
        Args:
            face_aligned: Pre-aligned face image (112x112, RGB)
            
        Returns:
            512-dimensional embedding or None
        """
        return self.embed(face_aligned)
