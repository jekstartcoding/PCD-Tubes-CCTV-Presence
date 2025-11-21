"""
YOLOv8-face Face Detector
"""
import numpy as np
from typing import List, Dict
from ultralytics import YOLO
from ..core.config import settings
from ..core.logger import logger


class FaceDetector:
    """
    Face detector using YOLOv8n-face
    """
    
    def __init__(self, model_path: str = None, confidence: float = None):
        """
        Initialize face detector
        
        Args:
            model_path: Path to YOLOv8 model file
            confidence: Detection confidence threshold
        """
        self.model_path = model_path or str(settings.YOLO_MODEL_PATH)
        self.confidence = confidence or settings.DETECTION_CONFIDENCE
        
        logger.info(f"Loading YOLOv8 face detector from: {self.model_path}")
        
        try:
            self.model = YOLO(self.model_path)
            logger.info("YOLOv8 face detector loaded successfully")
        except Exception as e:
            logger.error(f"Error loading YOLOv8 model: {e}")
            raise
    
    def detect(self, image: np.ndarray) -> List[Dict]:
        """
        Detect faces in image
        
        Args:
            image: Input image (BGR format, numpy array)
            
        Returns:
            List of detections, each containing:
            - bbox: [x1, y1, x2, y2]
            - confidence: detection confidence
        """
        try:
            # Run detection
            results = self.model(image, conf=self.confidence, verbose=False)
            
            detections = []
            
            # Parse results
            for result in results:
                boxes = result.boxes
                
                for box in boxes:
                    # Get coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = float(box.conf[0].cpu().numpy())
                    
                    detection = {
                        "bbox": [int(x1), int(y1), int(x2), int(y2)],
                        "confidence": conf
                    }
                    
                    detections.append(detection)
            
            logger.info(f"Detected {len(detections)} face(s)")
            return detections
            
        except Exception as e:
            logger.error(f"Error during face detection: {e}")
            return []
    
    def detect_single(self, image: np.ndarray) -> Dict:
        """
        Detect single face with highest confidence
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            Detection dict or empty dict if no face found
        """
        detections = self.detect(image)
        
        if not detections:
            return {}
        
        # Return face with highest confidence
        best_detection = max(detections, key=lambda x: x["confidence"])
        return best_detection
