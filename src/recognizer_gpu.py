#!/usr/bin/env python3
"""
GPU-Accelerated Face Recognition System
Uses MediaPipe for fast face detection + face_recognition for encoding
"""

import pickle
import face_recognition
import cv2
import numpy as np
from pathlib import Path
import config
from attendance import AttendanceLogger
import time

# Try to import MediaPipe for GPU acceleration
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("⚠️ MediaPipe not available. Install with: pip install mediapipe")

class FaceRecognizerGPU:
    """GPU-Accelerated Face Recognizer using MediaPipe + face_recognition"""
    
    def __init__(self, use_gpu=True):
        self.known_encodings = []
        self.known_names = []
        self.consecutive_counter = {}
        self.attendance_logger = AttendanceLogger()
        self.frame_count = 0
        self.fps_counter = 0
        self.fps_start_time = None
        self.current_fps = 0
        self.use_gpu = use_gpu and MEDIAPIPE_AVAILABLE
        
        # Optimization: cache for face recognition results
        self.last_face_locations = []
        self.last_face_names = []
        self.process_frame_counter = 0
        
        # Initialize MediaPipe Face Detection
        if self.use_gpu and MEDIAPIPE_AVAILABLE:
            print("🚀 Using GPU-accelerated face detection (MediaPipe)")
            self.mp_face_detection = mp.solutions.face_detection
            self.face_detection = self.mp_face_detection.FaceDetection(
                model_selection=1,  # 0=short range (<2m), 1=full range (>2m)
                min_detection_confidence=0.5
            )
        else:
            print("⚠️ Using CPU face detection (dlib HOG)")
            self.face_detection = None
        
        self._load_encodings()
    
    def _load_encodings(self):
        """Load face encodings from file"""
        encodings_path = Path(config.ENCODINGS_PATH)
        
        if not encodings_path.exists():
            print(f"✗ Encodings file not found: {config.ENCODINGS_PATH}")
            print("Please run build_encodings.py first!")
            return False
        
        try:
            with open(config.ENCODINGS_PATH, "rb") as f:
                data = pickle.load(f)
            
            self.known_encodings = data["encodings"]
            self.known_names = data["names"]
            
            unique_names = set(self.known_names)
            print(f"✓ Loaded {len(self.known_encodings)} encodings for {len(unique_names)} people")
            print(f"  Known people: {list(unique_names)}")
            
            # Initialize consecutive counter
            for name in unique_names:
                self.consecutive_counter[name] = 0
            
            return True
        except Exception as e:
            print(f"✗ Error loading encodings: {e}")
            return False
    
    def _detect_faces_mediapipe(self, frame):
        """
        Detect faces using MediaPipe (GPU accelerated)
        Returns face locations in (top, right, bottom, left) format
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process with MediaPipe
        results = self.face_detection.process(rgb_frame)
        
        face_locations = []
        if results.detections:
            h, w = frame.shape[:2]
            for detection in results.detections:
                # Get bounding box
                bbox = detection.location_data.relative_bounding_box
                
                # Convert to pixel coordinates and face_recognition format
                x = int(bbox.xmin * w)
                y = int(bbox.ymin * h)
                width = int(bbox.width * w)
                height = int(bbox.height * h)
                
                # Convert to (top, right, bottom, left) format
                top = max(0, y)
                right = min(w, x + width)
                bottom = min(h, y + height)
                left = max(0, x)
                
                face_locations.append((top, right, bottom, left))
        
        return face_locations
    
    def _detect_faces_dlib(self, rgb_small):
        """
        Detect faces using dlib (CPU)
        Fallback method if MediaPipe not available
        """
        model = "cnn" if config.USE_CNN_MODEL else "hog"
        return face_recognition.face_locations(rgb_small, model=model)
    
    def process_frame(self, frame):
        """
        Process a frame and return annotated frame with face recognition
        
        Args:
            frame: BGR image from camera
            
        Returns:
            Annotated frame with bounding boxes and names
        """
        if frame is None:
            return None
        
        # FPS calculation
        if self.fps_start_time is None:
            self.fps_start_time = time.time()
        
        self.frame_count += 1
        self.fps_counter += 1
        
        # Calculate FPS every second
        elapsed = time.time() - self.fps_start_time
        if elapsed >= 1.0:
            self.current_fps = self.fps_counter / elapsed
            self.fps_counter = 0
            self.fps_start_time = time.time()
        
        # Optimization: Process every N frames
        self.process_frame_counter += 1
        should_process = (self.process_frame_counter % config.PROCESS_EVERY_N_FRAMES == 0)
        
        if should_process:
            # Resize frame for faster processing
            small_frame = cv2.resize(frame, (0, 0), 
                                    fx=config.FACE_DETECTION_SCALE, 
                                    fy=config.FACE_DETECTION_SCALE)
            
            # Convert BGR to RGB (face_recognition uses RGB)
            rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Detect faces using GPU or CPU
            if self.use_gpu and self.face_detection:
                # Use MediaPipe for detection (GPU)
                face_locations = self._detect_faces_mediapipe(small_frame)
            else:
                # Use dlib for detection (CPU)
                face_locations = self._detect_faces_dlib(rgb_small)
            
            # Get face encodings for detected faces
            face_encodings = face_recognition.face_encodings(rgb_small, face_locations)
            
            # Recognize faces with confidence threshold
            face_names = []
            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(
                    self.known_encodings, 
                    face_encoding,
                    tolerance=config.TOLERANCE
                )
                name = "Unknown"
                confidence = 0.0
                
                # Find best match with confidence check
                if True in matches:
                    face_distances = face_recognition.face_distance(
                        self.known_encodings, 
                        face_encoding
                    )
                    best_match_index = np.argmin(face_distances)
                    best_distance = face_distances[best_match_index]
                    
                    # Calculate confidence (1 - distance)
                    confidence = 1 - best_distance
                    
                    # Apply strict confidence threshold
                    min_confidence = getattr(config, 'MIN_CONFIDENCE', 0.55)
                    
                    if matches[best_match_index] and confidence >= min_confidence:
                        name = self.known_names[best_match_index]
                        # Debug: print confidence
                        print(f"  Recognition: {name} (confidence: {confidence:.2f})")
                    else:
                        # Rejected due to low confidence
                        print(f"  Rejected: {self.known_names[best_match_index]} (confidence: {confidence:.2f} < {min_confidence:.2f})")
                        name = "Unknown"
                
                face_names.append(name)
            
            
            # Cache results
            self.last_face_locations = face_locations
            self.last_face_names = face_names
        
        # Use cached results
        face_locations = self.last_face_locations
        face_names = self.last_face_names
        
        # Update consecutive counters and check for attendance
        self._update_consecutive_counters(face_names)
        
        # Annotate frame
        annotated_frame = self._annotate_frame(
            frame, 
            face_locations, 
            face_names,
            config.FACE_DETECTION_SCALE
        )
        
        return annotated_frame
    
    def _update_consecutive_counters(self, face_names):
        """Update consecutive frame counters and record attendance"""
        # Increment counters for detected faces
        detected_names = set(face_names)
        
        # Reset counters for names not detected
        for name in self.consecutive_counter.keys():
            if name in detected_names and name != "Unknown":
                self.consecutive_counter[name] += 1
            else:
                # Reset counter if face not detected
                self.consecutive_counter[name] = 0
        
        # Check for attendance confirmation (only trigger once)
        for name, count in list(self.consecutive_counter.items()):
            if count == config.FRAME_REQUIRED:
                # Check if already recorded today
                if not self.attendance_logger.is_already_recorded_today(name):
                    # Record attendance
                    success = self.attendance_logger.record_attendance(name)
                    if success:
                        print(f"\n🎉 ATTENDANCE RECORDED: {name}")
                        # Set counter beyond threshold to prevent re-recording
                        self.consecutive_counter[name] = config.FRAME_REQUIRED + 1
                else:
                    print(f"ℹ️  {name} already recorded today")
                    # Reset counter to avoid continuous trigger
                    self.consecutive_counter[name] = 0
    
    def _annotate_frame(self, frame, face_locations, face_names, scale):
        """Draw bounding boxes and labels on frame"""
        # Safety check
        if frame is None or not isinstance(frame, np.ndarray):
            return frame
        
        # Make a copy to avoid modifying original
        frame = frame.copy()
        
        # Scale back face locations to original frame size
        scale_factor = 1 / scale
        
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            # Scale up coordinates
            top = int(top * scale_factor)
            right = int(right * scale_factor)
            bottom = int(bottom * scale_factor)
            left = int(left * scale_factor)
            
            # Get consecutive count
            count = self.consecutive_counter.get(name, 0)
            
            # Color: green if confirmed, yellow if in progress, red if unknown
            if count >= config.FRAME_REQUIRED:
                color = (0, 255, 0)  # Green
                status = "✓ CONFIRMED"
            elif count > 0:
                color = (0, 255, 255)  # Yellow
                status = f"{count}/{config.FRAME_REQUIRED}"
            else:
                color = (0, 0, 255)  # Red
                status = ""
            
            # Draw bounding box
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Draw label background
            label = f"{name} {status}"
            label_size, _ = cv2.getTextSize(
                label, 
                cv2.FONT_HERSHEY_DUPLEX, 
                config.FONT_SCALE, 
                config.FONT_THICKNESS
            )
            cv2.rectangle(
                frame, 
                (left, bottom - label_size[1] - 10),
                (right, bottom),
                color,
                cv2.FILLED
            )
            
            # Draw label text
            cv2.putText(
                frame,
                label,
                (left + 6, bottom - 6),
                cv2.FONT_HERSHEY_DUPLEX,
                config.FONT_SCALE,
                (255, 255, 255),
                config.FONT_THICKNESS
            )
        
        # Draw FPS counter
        fps_text = f"FPS: {self.current_fps:.1f}"
        cv2.putText(
            frame,
            fps_text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )
        
        # Draw GPU indicator
        if self.use_gpu:
            gpu_text = "GPU: ON (MediaPipe)"
            color = (0, 255, 0)
        else:
            gpu_text = "GPU: OFF (CPU)"
            color = (0, 0, 255)
        
        cv2.putText(
            frame,
            gpu_text,
            (10, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )
        
        return frame
    
    def reset_counters(self):
        """Reset all consecutive counters"""
        for name in self.consecutive_counter.keys():
            self.consecutive_counter[name] = 0
        print("✓ Consecutive counters reset")
    
    def get_attendance_summary(self):
        """Get attendance summary from logger"""
        return self.attendance_logger.get_summary()
    
    def cleanup(self):
        """Cleanup resources"""
        if self.face_detection:
            self.face_detection.close()
