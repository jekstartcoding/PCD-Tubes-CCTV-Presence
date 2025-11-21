"""
Face Recognition Service
Combines detection, embedding, and recognition logic
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from .face_detector import FaceDetector
from .face_embedder import FaceEmbedder
from ..db.repository import FaceRepository
from ..utils.image_utils import crop_face, resize_face, bgr_to_rgb
from ..utils.similarity import cosine_similarity, find_best_match
from ..core.config import settings
from ..core.logger import logger


class FaceService:
    """
    Main face recognition service
    Orchestrates detection, embedding, and recognition
    """
    
    def __init__(self):
        """Initialize face service with detector and embedder"""
        self.detector = FaceDetector()
        self.embedder = FaceEmbedder()
        logger.info("FaceService initialized")
    
    def detect_faces(self, image: np.ndarray) -> List[Dict]:
        """
        Detect faces in image
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            List of face detections with bounding boxes
        """
        return self.detector.detect(image)
    
    def extract_face(self, image: np.ndarray, bbox: List[int], 
                    padding: float = 0.1) -> Optional[np.ndarray]:
        """
        Extract and preprocess face from image
        
        Args:
            image: Source image (BGR)
            bbox: Bounding box [x1, y1, x2, y2]
            padding: Padding ratio
            
        Returns:
            Preprocessed face (RGB, 112x112) or None
        """
        try:
            # Crop face with padding
            face_crop = crop_face(image, tuple(bbox), padding)
            
            if face_crop is None or face_crop.size == 0:
                return None
            
            # Resize to 112x112
            face_resized = resize_face(face_crop, settings.FACE_SIZE)
            
            # Convert BGR to RGB
            face_rgb = bgr_to_rgb(face_resized)
            
            return face_rgb
            
        except Exception as e:
            logger.error(f"Error extracting face: {e}")
            return None
    
    def get_embedding(self, face: np.ndarray) -> Optional[np.ndarray]:
        """
        Generate embedding for face
        
        Args:
            face: Face image (RGB, 112x112)
            
        Returns:
            512-dim embedding or None
        """
        return self.embedder.embed(face)
    
    def register_face(self, image: np.ndarray, name: str, db: Session) -> Dict:
        """
        Register a new face to database
        
        Args:
            image: Input image (BGR)
            name: Person's name
            db: Database session
            
        Returns:
            Registration result with status and details
        """
        try:
            # Detect face
            detections = self.detect_faces(image)
            
            if not detections:
                return {
                    "status": "error",
                    "message": "No face detected in image"
                }
            
            # Use first/best detection
            detection = detections[0]
            bbox = detection["bbox"]
            
            # Extract face
            face = self.extract_face(image, bbox)
            
            if face is None:
                return {
                    "status": "error",
                    "message": "Failed to extract face"
                }
            
            # Generate embedding
            embedding = self.get_embedding(face)
            
            if embedding is None:
                return {
                    "status": "error",
                    "message": "Failed to generate embedding"
                }
            
            # Save to database
            repo = FaceRepository(db)
            face_record = repo.add_face(name, embedding)
            
            logger.info(f"Registered face: {name} (ID: {face_record.id})")
            
            return {
                "status": "success",
                "id": face_record.id,
                "name": name,
                "bbox": bbox
            }
            
        except Exception as e:
            logger.error(f"Error registering face: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def recognize_face(self, image: np.ndarray, db: Session) -> Dict:
        """
        Recognize face in image
        
        Args:
            image: Input image (BGR)
            db: Database session
            
        Returns:
            Recognition result with name, score, and bbox
        """
        try:
            # Detect face
            detections = self.detect_faces(image)
            
            if not detections:
                return {
                    "status": "no_face",
                    "message": "No face detected"
                }
            
            # Use first/best detection
            detection = detections[0]
            bbox = detection["bbox"]
            
            # Extract face
            face = self.extract_face(image, bbox)
            
            if face is None:
                return {
                    "status": "error",
                    "message": "Failed to extract face"
                }
            
            # Generate embedding
            embedding = self.get_embedding(face)
            
            if embedding is None:
                return {
                    "status": "error",
                    "message": "Failed to generate embedding"
                }
            
            # Get all registered faces
            repo = FaceRepository(db)
            registered_faces = repo.get_all_embeddings()
            
            if not registered_faces:
                return {
                    "status": "unknown",
                    "name": "unknown",
                    "score": 0.0,
                    "bbox": bbox,
                    "message": "No faces in database"
                }
            
            # Find best match
            database_embeddings = [f["embedding"] for f in registered_faces]
            best_idx, best_score = find_best_match(
                embedding, 
                database_embeddings,
                settings.RECOGNITION_THRESHOLD
            )
            
            if best_idx == -1:
                return {
                    "status": "unknown",
                    "name": "unknown",
                    "score": best_score,
                    "bbox": bbox
                }
            
            # Get matched person
            matched_face = registered_faces[best_idx]
            
            logger.info(f"Recognized: {matched_face['name']} (score: {best_score:.2f})")
            
            return {
                "status": "recognized",
                "name": matched_face["name"],
                "id": matched_face["id"],
                "score": float(best_score),
                "bbox": bbox
            }
            
        except Exception as e:
            logger.error(f"Error recognizing face: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def recognize_multiple_faces(self, image: np.ndarray, db: Session) -> List[Dict]:
        """
        Recognize multiple faces in image
        
        Args:
            image: Input image (BGR)
            db: Database session
            
        Returns:
            List of recognition results
        """
        try:
            # Detect all faces
            detections = self.detect_faces(image)
            
            if not detections:
                return []
            
            results = []
            
            # Get all registered faces once
            repo = FaceRepository(db)
            registered_faces = repo.get_all_embeddings()
            
            if not registered_faces:
                logger.warning("No faces in database")
                return []
            
            database_embeddings = [f["embedding"] for f in registered_faces]
            
            # Process each detected face
            for detection in detections:
                bbox = detection["bbox"]
                
                # Extract face
                face = self.extract_face(image, bbox)
                if face is None:
                    continue
                
                # Generate embedding
                embedding = self.get_embedding(face)
                if embedding is None:
                    continue
                
                # Find best match
                best_idx, best_score = find_best_match(
                    embedding,
                    database_embeddings,
                    settings.RECOGNITION_THRESHOLD
                )
                
                if best_idx == -1:
                    result = {
                        "status": "unknown",
                        "name": "unknown",
                        "score": best_score,
                        "bbox": bbox
                    }
                else:
                    matched_face = registered_faces[best_idx]
                    result = {
                        "status": "recognized",
                        "name": matched_face["name"],
                        "id": matched_face["id"],
                        "score": float(best_score),
                        "bbox": bbox
                    }
                
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Error recognizing multiple faces: {e}")
            return []
