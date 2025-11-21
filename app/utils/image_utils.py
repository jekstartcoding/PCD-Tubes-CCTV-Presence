"""
Image processing utilities
"""
import base64
import cv2
import numpy as np
from PIL import Image
from io import BytesIO
from typing import Tuple, Optional


def base64_to_image(base64_string: str) -> np.ndarray:
    """
    Convert base64 string to numpy array (BGR format for OpenCV)
    
    Args:
        base64_string: Base64 encoded image string
        
    Returns:
        numpy array in BGR format
    """
    # Remove header if present
    if ',' in base64_string:
        base64_string = base64_string.split(',')[1]
    
    # Decode base64
    img_data = base64.b64decode(base64_string)
    
    # Convert to numpy array
    nparr = np.frombuffer(img_data, np.uint8)
    
    # Decode image
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    return img


def image_to_base64(image: np.ndarray) -> str:
    """
    Convert numpy array to base64 string
    
    Args:
        image: numpy array in BGR format
        
    Returns:
        base64 encoded string
    """
    _, buffer = cv2.imencode('.jpg', image)
    img_base64 = base64.b64encode(buffer).decode('utf-8')
    return img_base64


def crop_face(image: np.ndarray, bbox: Tuple[int, int, int, int], padding: float = 0.1) -> np.ndarray:
    """
    Crop face from image with optional padding
    
    Args:
        image: Source image (BGR)
        bbox: Bounding box (x1, y1, x2, y2)
        padding: Padding ratio (0.1 = 10% padding)
        
    Returns:
        Cropped face image
    """
    x1, y1, x2, y2 = bbox
    h, w = image.shape[:2]
    
    # Calculate padding
    face_w = x2 - x1
    face_h = y2 - y1
    pad_w = int(face_w * padding)
    pad_h = int(face_h * padding)
    
    # Apply padding with bounds checking
    x1 = max(0, x1 - pad_w)
    y1 = max(0, y1 - pad_h)
    x2 = min(w, x2 + pad_w)
    y2 = min(h, y2 + pad_h)
    
    # Crop
    cropped = image[y1:y2, x1:x2]
    
    return cropped


def resize_face(face: np.ndarray, target_size: Tuple[int, int] = (112, 112)) -> np.ndarray:
    """
    Resize face to target size
    
    Args:
        face: Face image
        target_size: Target size (width, height)
        
    Returns:
        Resized face image
    """
    resized = cv2.resize(face, target_size, interpolation=cv2.INTER_LINEAR)
    return resized


def bgr_to_rgb(image: np.ndarray) -> np.ndarray:
    """Convert BGR to RGB"""
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def rgb_to_bgr(image: np.ndarray) -> np.ndarray:
    """Convert RGB to BGR"""
    return cv2.cvtColor(image, cv2.COLOR_RGB2BGR)


def normalize_image(image: np.ndarray) -> np.ndarray:
    """
    Normalize image to [0, 1] range
    
    Args:
        image: Input image
        
    Returns:
        Normalized image
    """
    return image.astype(np.float32) / 255.0


def read_image(image_path: str) -> Optional[np.ndarray]:
    """
    Read image from file path
    
    Args:
        image_path: Path to image file
        
    Returns:
        Image as numpy array (BGR) or None if error
    """
    try:
        image = cv2.imread(image_path)
        return image
    except Exception as e:
        print(f"Error reading image: {e}")
        return None


def save_image(image: np.ndarray, save_path: str) -> bool:
    """
    Save image to file
    
    Args:
        image: Image as numpy array (BGR)
        save_path: Path to save image
        
    Returns:
        True if successful, False otherwise
    """
    try:
        cv2.imwrite(save_path, image)
        return True
    except Exception as e:
        print(f"Error saving image: {e}")
        return False
