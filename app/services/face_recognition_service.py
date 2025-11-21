"""
Service untuk Face Recognition dengan multiple backend support
Mendukung: InsightFace, DeepFace, face_recognition
"""
import numpy as np
import cv2
from typing import Optional, List, Tuple
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class FaceRecognitionService:
    """Service untuk face recognition dengan multiple backend"""
    
    def __init__(self, backend: str = "auto"):
        """
        Initialize face recognition service
        
        Args:
            backend: 'insightface', 'deepface', 'face_recognition', atau 'auto' (auto-detect)
        """
        self.backend = backend
        self.model = None
        self._initialize_backend()
    
    def _initialize_backend(self):
        """Initialize backend yang tersedia"""
        if self.backend == "auto":
            # Try backends in order of preference
            backends = ["insightface", "deepface", "face_recognition"]
            for backend in backends:
                try:
                    self._init_backend(backend)
                    self.backend = backend
                    logger.info(f"Using {backend} as face recognition backend")
                    return
                except ImportError:
                    continue
            
            raise RuntimeError(
                "No face recognition backend available. "
                "Please install: pip install deepface OR pip install face-recognition"
            )
        else:
            self._init_backend(self.backend)
    
    def _init_backend(self, backend: str):
        """Initialize specific backend"""
        if backend == "insightface":
            import insightface
            from insightface.app import FaceAnalysis
            self.model = FaceAnalysis(providers=['CPUExecutionProvider'])
            self.model.prepare(ctx_id=0, det_size=(640, 640))
            
        elif backend == "deepface":
            from deepface import DeepFace
            # DeepFace doesn't need initialization, will use on-demand
            self.model = DeepFace
            
        elif backend == "face_recognition":
            import face_recognition
            self.model = face_recognition
            
        else:
            raise ValueError(f"Unknown backend: {backend}")
    
    def extract_embedding(
        self, 
        image: np.ndarray, 
        bbox: Optional[Tuple[int, int, int, int]] = None
    ) -> Optional[np.ndarray]:
        """
        Extract face embedding from image
        
        Args:
            image: Input image (BGR format)
            bbox: Optional bounding box (x, y, w, h)
            
        Returns:
            Face embedding vector or None if no face detected
        """
        try:
            if self.backend == "insightface":
                return self._extract_insightface(image, bbox)
            elif self.backend == "deepface":
                return self._extract_deepface(image, bbox)
            elif self.backend == "face_recognition":
                return self._extract_face_recognition(image, bbox)
        except Exception as e:
            logger.error(f"Error extracting embedding: {e}")
            return None
    
    def _extract_insightface(
        self, 
        image: np.ndarray, 
        bbox: Optional[Tuple[int, int, int, int]] = None
    ) -> Optional[np.ndarray]:
        """Extract using InsightFace"""
        faces = self.model.get(image)
        if not faces:
            return None
        
        # If bbox provided, find closest face
        if bbox:
            x, y, w, h = bbox
            cx, cy = x + w/2, y + h/2
            
            min_dist = float('inf')
            best_face = None
            for face in faces:
                fx, fy = (face.bbox[0] + face.bbox[2])/2, (face.bbox[1] + face.bbox[3])/2
                dist = np.sqrt((fx - cx)**2 + (fy - cy)**2)
                if dist < min_dist:
                    min_dist = dist
                    best_face = face
            
            return best_face.embedding if best_face else None
        
        # Return first face embedding
        return faces[0].embedding
    
    def _extract_deepface(
        self, 
        image: np.ndarray, 
        bbox: Optional[Tuple[int, int, int, int]] = None
    ) -> Optional[np.ndarray]:
        """Extract using DeepFace"""
        # DeepFace expects RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Crop to bbox if provided
        if bbox:
            x, y, w, h = bbox
            image_rgb = image_rgb[y:y+h, x:x+w]
        
        try:
            # Extract embedding using ArcFace model (similar to InsightFace)
            embedding_objs = self.model.represent(
                img_path=image_rgb,
                model_name="ArcFace",
                enforce_detection=False,
                detector_backend="opencv"
            )
            
            if embedding_objs and len(embedding_objs) > 0:
                return np.array(embedding_objs[0]["embedding"])
        except Exception as e:
            logger.error(f"DeepFace extraction error: {e}")
        
        return None
    
    def _extract_face_recognition(
        self, 
        image: np.ndarray, 
        bbox: Optional[Tuple[int, int, int, int]] = None
    ) -> Optional[np.ndarray]:
        """Extract using face_recognition library"""
        # face_recognition expects RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Get face encodings
        if bbox:
            x, y, w, h = bbox
            face_locations = [(y, x+w, y+h, x)]  # top, right, bottom, left
            encodings = self.model.face_encodings(image_rgb, face_locations)
        else:
            encodings = self.model.face_encodings(image_rgb)
        
        if encodings:
            return encodings[0]
        
        return None
    
    def compare_embeddings(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray
    ) -> float:
        """
        Compare two embeddings and return similarity score
        
        Args:
            embedding1: First embedding
            embedding2: Second embedding
            
        Returns:
            Similarity score (0-1, higher is more similar)
        """
        if self.backend == "insightface":
            # Cosine similarity
            similarity = np.dot(embedding1, embedding2) / (
                np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
            )
            return float(similarity)
        
        elif self.backend == "deepface":
            # Cosine similarity (DeepFace uses same metric)
            similarity = np.dot(embedding1, embedding2) / (
                np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
            )
            return float(similarity)
        
        elif self.backend == "face_recognition":
            # face_recognition uses euclidean distance (0 = identical)
            # Convert to similarity score (1 = identical)
            distance = np.linalg.norm(embedding1 - embedding2)
            similarity = 1.0 / (1.0 + distance)
            return float(similarity)
        
        return 0.0
    
    def get_threshold(self) -> float:
        """Get similarity threshold for matching"""
        if self.backend == "insightface":
            return 0.4  # InsightFace typically uses 0.4-0.5
        elif self.backend == "deepface":
            return 0.4  # DeepFace ArcFace similar threshold
        elif self.backend == "face_recognition":
            return 0.6  # face_recognition uses different distance metric
        return 0.5


# Singleton instance
_face_recognition_service: Optional[FaceRecognitionService] = None


def get_face_recognition_service(backend: str = "auto") -> FaceRecognitionService:
    """Get singleton face recognition service instance"""
    global _face_recognition_service
    if _face_recognition_service is None:
        _face_recognition_service = FaceRecognitionService(backend=backend)
    return _face_recognition_service
