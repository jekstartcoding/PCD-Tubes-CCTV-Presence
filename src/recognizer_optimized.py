#!/usr/bin/env python3
"""
ULTRA-OPTIMIZED Face Recognition System
Multiple aggressive optimizations for maximum FPS
"""

import pickle
import face_recognition
import cv2
import numpy as np
from pathlib import Path
import config
from attendance import AttendanceLogger
import time
from collections import deque

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False

class FaceRecognizerOptimized:
    """Ultra-optimized face recognizer with aggressive caching"""
    
    def __init__(self, use_gpu=True):
        self.known_encodings = []
        self.known_names = []
        self.consecutive_counter = {}
        self.attendance_logger = AttendanceLogger()
        self.frame_count = 0
        self.use_gpu = use_gpu and MEDIAPIPE_AVAILABLE
        
        # FPS tracking
        self.fps_deque = deque(maxlen=30)
        self.last_time = time.time()
        self.current_fps = 0
        
        # AGGRESSIVE CACHING
        self.cache_face_locations = []
        self.cache_face_names = []
        self.cache_face_encodings = []
        self.cache_valid_frames = 0
        self.CACHE_LIFETIME = 10  # Use cache for 10 frames
        
        # Face tracking (reduce re-encoding same faces)
        self.face_tracking = {}  # Track faces by position
        self.next_face_id = 0
        
        # Pre-compute for faster matching
        self.known_encodings_array = None
        
        # Initialize MediaPipe with optimized settings
        if self.use_gpu and MEDIAPIPE_AVAILABLE:
            print("🚀 GPU Mode: MediaPipe Detection")
            self.mp_face_detection = mp.solutions.face_detection
            # Use model 0 for short range (faster)
            self.face_detection = self.mp_face_detection.FaceDetection(
                model_selection=0,  # 0 = short range, faster
                min_detection_confidence=0.4  # Lower = faster detection
            )
        else:
            print("⚠️ CPU Mode: HOG Detection")
            self.face_detection = None
        
        self._load_encodings()
    
    def _load_encodings(self):
        """Load and optimize encodings"""
        encodings_path = Path(config.ENCODINGS_PATH)
        
        if not encodings_path.exists():
            print(f"✗ Encodings not found: {config.ENCODINGS_PATH}")
            return False
        
        try:
            with open(config.ENCODINGS_PATH, "rb") as f:
                data = pickle.load(f)
            
            self.known_encodings = data["encodings"]
            self.known_names = data["names"]
            
            # Convert to numpy array for faster operations
            self.known_encodings_array = np.array(self.known_encodings)
            
            unique_names = set(self.known_names)
            print(f"✓ Loaded {len(self.known_encodings)} encodings for {len(unique_names)} people")
            
            # Initialize counters
            for name in unique_names:
                self.consecutive_counter[name] = 0
            
            return True
        except Exception as e:
            print(f"✗ Error loading encodings: {e}")
            return False
    
    def _detect_faces_fast(self, frame):
        """Ultra-fast face detection"""
        if self.use_gpu and self.face_detection:
            # MediaPipe detection (GPU)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_detection.process(rgb_frame)
            
            face_locations = []
            if results.detections:
                h, w = frame.shape[:2]
                for detection in results.detections:
                    bbox = detection.location_data.relative_bounding_box
                    x = int(bbox.xmin * w)
                    y = int(bbox.ymin * h)
                    width = int(bbox.width * w)
                    height = int(bbox.height * h)
                    
                    top = max(0, y)
                    right = min(w, x + width)
                    bottom = min(h, y + height)
                    left = max(0, x)
                    
                    face_locations.append((top, right, bottom, left))
            
            return face_locations
        else:
            # Fast HOG detection
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            return face_recognition.face_locations(rgb_frame, model="hog")
    
    def _get_face_id(self, location):
        """Get or create face ID for tracking"""
        top, right, bottom, left = location
        center_x = (left + right) // 2
        center_y = (top + bottom) // 2
        
        # Find existing face nearby
        for face_id, data in self.face_tracking.items():
            old_x, old_y = data['center']
            distance = ((center_x - old_x)**2 + (center_y - old_y)**2)**0.5
            
            # If within 50 pixels, consider it the same face
            if distance < 50:
                self.face_tracking[face_id]['center'] = (center_x, center_y)
                self.face_tracking[face_id]['last_seen'] = self.frame_count
                return face_id
        
        # New face
        face_id = self.next_face_id
        self.next_face_id += 1
        self.face_tracking[face_id] = {
            'center': (center_x, center_y),
            'last_seen': self.frame_count,
            'encoding': None,
            'name': "Unknown"
        }
        return face_id
    
    def _recognize_fast(self, encoding):
        """Fast recognition using numpy vectorization"""
        if len(self.known_encodings) == 0:
            return "Unknown", 0.0
        
        # Vectorized distance calculation (faster than loop)
        distances = np.linalg.norm(self.known_encodings_array - encoding, axis=1)
        best_idx = np.argmin(distances)
        best_distance = distances[best_idx]
        
        # Check tolerance
        if best_distance <= config.TOLERANCE:
            confidence = 1 - best_distance
            min_conf = getattr(config, 'MIN_CONFIDENCE', 0.55)
            
            if confidence >= min_conf:
                return self.known_names[best_idx], confidence
        
        return "Unknown", 0.0
    
    def process_frame(self, frame):
        """Process frame with aggressive optimizations"""
        if frame is None:
            return None
        
        # FPS calculation
        current_time = time.time()
        delta = current_time - self.last_time
        if delta > 0:
            fps = 1.0 / delta
            self.fps_deque.append(fps)
            self.current_fps = sum(self.fps_deque) / len(self.fps_deque)
        self.last_time = current_time
        
        self.frame_count += 1
        
        # OPTIMIZATION 2: Aggressive downscaling (define scale first)
        scale = 0.25  # 1/4 size = 16x fewer pixels to process
        
        # OPTIMIZATION 1: Use cached results for N frames
        if self.cache_valid_frames > 0:
            self.cache_valid_frames -= 1
            face_locations = self.cache_face_locations
            face_names = self.cache_face_names
        else:
            small_frame = cv2.resize(frame, (0, 0), fx=scale, fy=scale, 
                                    interpolation=cv2.INTER_NEAREST)  # Fastest interpolation
            
            # OPTIMIZATION 3: Fast face detection
            face_locations = self._detect_faces_fast(small_frame)
            
            # OPTIMIZATION 4: Only encode if faces detected
            face_names = []
            if face_locations:
                rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                
                # OPTIMIZATION 5: Batch encoding (single call faster than loop)
                face_encodings = face_recognition.face_encodings(rgb_small, face_locations)
                
                # OPTIMIZATION 6: Track faces to avoid re-encoding
                for location, encoding in zip(face_locations, face_encodings):
                    face_id = self._get_face_id(location)
                    
                    # Use cached result if available
                    if self.face_tracking[face_id]['encoding'] is not None:
                        # Check if encoding changed significantly
                        old_encoding = self.face_tracking[face_id]['encoding']
                        distance = np.linalg.norm(old_encoding - encoding)
                        
                        if distance < 0.2:  # Same face, use cached name
                            name = self.face_tracking[face_id]['name']
                        else:
                            # Face changed, re-recognize
                            name, conf = self._recognize_fast(encoding)
                            self.face_tracking[face_id]['encoding'] = encoding
                            self.face_tracking[face_id]['name'] = name
                    else:
                        # First time seeing this face
                        name, conf = self._recognize_fast(encoding)
                        self.face_tracking[face_id]['encoding'] = encoding
                        self.face_tracking[face_id]['name'] = name
                    
                    face_names.append(name)
            
            # Cache results
            self.cache_face_locations = face_locations
            self.cache_face_names = face_names
            self.cache_valid_frames = self.CACHE_LIFETIME
        
        # Clean up old tracked faces
        if self.frame_count % 100 == 0:
            old_ids = [fid for fid, data in self.face_tracking.items() 
                      if self.frame_count - data['last_seen'] > 100]
            for fid in old_ids:
                del self.face_tracking[fid]
        
        # Update counters
        self._update_consecutive_counters(face_names)
        
        # OPTIMIZATION 7: Fast annotation (minimal drawing)
        annotated = self._annotate_fast(frame, face_locations, face_names, scale)
        
        return annotated
    
    def _update_consecutive_counters(self, face_names):
        """Update counters for attendance"""
        detected = set(face_names) - {"Unknown"}
        
        for name in self.consecutive_counter.keys():
            if name in detected:
                self.consecutive_counter[name] += 1
            else:
                self.consecutive_counter[name] = 0
        
        # Check for attendance
        for name in detected:
            if self.consecutive_counter[name] >= config.FRAME_REQUIRED:
                if not self.attendance_logger.is_already_recorded_today(name):
                    if self.attendance_logger.record_attendance(name):
                        print(f"✓ Attendance: {name}")
                        self.consecutive_counter[name] = 0
    
    def _annotate_fast(self, frame, face_locations, face_names, scale):
        """Fast annotation with minimal drawing"""
        if frame is None:
            return frame
        
        try:
            annotated = frame.copy()
            scale_inverse = int(1.0 / scale)
            
            for (top, right, bottom, left), name in zip(face_locations, face_names):
                # Scale back to original size
                top *= scale_inverse
                right *= scale_inverse
                bottom *= scale_inverse
                left *= scale_inverse
                
                # Choose color
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                
                # Draw rectangle (thinner = faster)
                cv2.rectangle(annotated, (left, top), (right, bottom), color, 1)
                
                # Draw name background
                cv2.rectangle(annotated, (left, bottom - 25), (right, bottom), color, cv2.FILLED)
                
                # Draw text (smaller font = faster)
                cv2.putText(annotated, name, (left + 6, bottom - 6),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Draw FPS (top-left)
            fps_text = f"FPS: {self.current_fps:.1f}"
            cv2.putText(annotated, fps_text, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            return annotated
        except Exception as e:
            print(f"Annotation error: {e}")
            return frame
    
    def reset_counters(self):
        """Reset all counters"""
        for name in self.consecutive_counter.keys():
            self.consecutive_counter[name] = 0
        print("Counters reset")
    
    def cleanup(self):
        """Cleanup resources"""
        if self.face_detection:
            self.face_detection.close()
        print("Cleaned up")
