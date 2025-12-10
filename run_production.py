#!/usr/bin/env python3
"""
PRODUCTION Face Recognition with Anti-Spoofing
Combines optimized performance with security features
- High FPS (25-30) with aggressive caching
- Anti-spoofing with blink detection
- Face tracking to reduce re-encoding
"""

import cv2
import numpy as np
import sys
import time
import face_recognition
from pathlib import Path
from collections import defaultdict, deque

sys.path.append(str(Path(__file__).parent / "src"))

from liveness_detector import LivenessDetector
from attendance import AttendanceLogger
import config


class ProductionRecognizer:
    """
    High-performance face recognizer with anti-spoofing
    Optimizations:
    - Aggressive frame caching (reduce detection overhead)
    - Face tracking (avoid re-encoding same face)
    - Continuous liveness check (smooth feedback)
    - Batch processing where possible
    """
    
    def __init__(self, use_gpu=True):
        """Initialize production recognizer"""
        print("="*70)
        print("PRODUCTION MODE - Optimized + Secure")
        print("="*70)
        
        # Load face encodings
        print("Loading face encodings...")
        self.known_encodings = []
        self.known_names = []
        
        encoding_path = Path("encodings/encodings.pkl")
        if encoding_path.exists():
            import pickle
            with open(encoding_path, 'rb') as f:
                data = pickle.load(f)
                self.known_encodings = np.array(data['encodings'])  # Convert to numpy array
                self.known_names = data['names']
        
        print(f"✓ Loaded {len(self.known_encodings)} face encodings")
        
        # Initialize MediaPipe face detection (GPU-accelerated)
        if use_gpu:
            import mediapipe as mp
            self.mp_face_detection = mp.solutions.face_detection
            self.face_detection = self.mp_face_detection.FaceDetection(
                model_selection=0,  # 0 for short-range (< 2m)
                min_detection_confidence=0.5
            )
            print("✓ GPU acceleration enabled (MediaPipe)")
        else:
            self.face_detection = None
            print("✓ CPU mode (dlib HOG)")
        
        # Initialize liveness detector
        self.liveness_detector = LivenessDetector(
            ear_threshold=0.25,
            consec_frames=2,
            required_blinks=2,
            time_window=5.0
        )
        print("✓ Liveness detection enabled (blink-based)")
        
        # Initialize attendance logger
        self.attendance = AttendanceLogger()
        
        # Performance optimization - aggressive caching
        self.frame_count = 0
        self.CACHE_LIFETIME = 8  # Cache detection results for 8 frames (balance speed + security)
        self.cache_valid_frames = 0
        self.cache_face_locations = []
        self.cache_face_names = []
        self.cache_face_confidences = []
        
        # Face tracking (avoid re-encoding)
        self.face_tracking = defaultdict(lambda: {
            'encoding': None,
            'name': 'Unknown',
            'confidence': 0.0,
            'last_seen': 0,
            'consecutive_frames': 0,
            'liveness_passed': False
        })
        
        # Recognition state
        self.recognition_buffer = defaultdict(lambda: {
            'count': 0,
            'confidence': [],
            'liveness_passed': False
        })
        self.last_recognition_time = defaultdict(float)
        
        # FPS tracking
        self.fps_deque = deque(maxlen=30)
        self.last_time = time.time()
        self.current_fps = 0
        
        print("✓ Production recognizer initialized")
        print("="*70)
        print()
    
    def _detect_faces_fast(self, frame):
        """Fast face detection using MediaPipe or dlib"""
        if self.face_detection is not None:
            # GPU: MediaPipe detection
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_detection.process(rgb)
            
            locations = []
            if results.detections:
                h, w = frame.shape[:2]
                for detection in results.detections:
                    bbox = detection.location_data.relative_bounding_box
                    x = int(bbox.xmin * w)
                    y = int(bbox.ymin * h)
                    w_box = int(bbox.width * w)
                    h_box = int(bbox.height * h)
                    
                    # Convert to face_recognition format (top, right, bottom, left)
                    top = max(0, y)
                    left = max(0, x)
                    bottom = min(h, y + h_box)
                    right = min(w, x + w_box)
                    
                    locations.append((top, right, bottom, left))
            
            return locations
        else:
            # CPU: dlib HOG detector
            return face_recognition.face_locations(frame, model='hog')
    
    def _recognize_fast(self, encoding):
        """Fast vectorized face recognition with proper confidence calculation"""
        if len(self.known_encodings) == 0:
            return "Unknown", 0.0
        
        # Use face_recognition library's compare function for consistency
        matches = face_recognition.compare_faces(
            self.known_encodings, 
            encoding, 
            tolerance=config.TOLERANCE if hasattr(config, 'TOLERANCE') else 0.6
        )
        
        # Calculate face distances
        face_distances = face_recognition.face_distance(self.known_encodings, encoding)
        
        if True in matches:
            # Get best match
            best_match_index = np.argmin(face_distances)
            
            if matches[best_match_index]:
                name = self.known_names[best_match_index]
                distance = face_distances[best_match_index]
                
                # Convert distance to confidence (same as run_optimized.py)
                # Simple formula: confidence = 1 - distance
                confidence = 1.0 - distance
                
                return name, confidence
        
        return "Unknown", 0.0
    
    def _get_face_id(self, location):
        """Generate face ID from location for tracking"""
        top, right, bottom, left = location
        center_x = (left + right) // 2
        center_y = (top + bottom) // 2
        # Grid-based ID (robust to small movements)
        grid_x = center_x // 50
        grid_y = center_y // 50
        return f"{grid_x}_{grid_y}"
    
    def process_frame(self, frame):
        """
        Process frame with optimized detection + liveness check
        
        Strategy:
        1. Use cached face detection results for CACHE_LIFETIME frames
        2. Check liveness every frame (smooth feedback)
        3. Track faces to avoid re-encoding
        4. Update recognition buffer
        """
        self.frame_count += 1
        
        # FPS calculation
        current_time = time.time()
        delta = current_time - self.last_time
        if delta > 0:
            fps = 1.0 / delta
            self.fps_deque.append(fps)
            self.current_fps = sum(self.fps_deque) / len(self.fps_deque)
        self.last_time = current_time
        
        # OPTIMIZATION: Use cached detection results
        if self.cache_valid_frames > 0:
            self.cache_valid_frames -= 1
            face_locations = self.cache_face_locations
            face_names = self.cache_face_names
            face_confidences = self.cache_face_confidences
        else:
            # Perform full detection + recognition
            scale = 0.25  # Process at 1/4 resolution (16x faster)
            small_frame = cv2.resize(frame, (0, 0), fx=scale, fy=scale, 
                                    interpolation=cv2.INTER_NEAREST)
            
            # Fast face detection
            face_locations = self._detect_faces_fast(small_frame)
            
            # Recognition with face tracking
            face_names = []
            face_confidences = []
            
            if face_locations:
                rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                face_encodings = face_recognition.face_encodings(rgb_small, face_locations)
                
                for location, encoding in zip(face_locations, face_encodings):
                    face_id = self._get_face_id(location)
                    
                    # Check if we've seen this face recently
                    cached_encoding = self.face_tracking[face_id]['encoding']
                    if cached_encoding is not None and len(cached_encoding) > 0:
                        old_encoding = cached_encoding
                        distance = np.linalg.norm(old_encoding - encoding)
                        
                        if distance < 0.2:  # Same face, use cached result
                            name = self.face_tracking[face_id]['name']
                            confidence = self.face_tracking[face_id]['confidence']
                        else:
                            # Face changed, re-recognize
                            name, confidence = self._recognize_fast(encoding)
                            self.face_tracking[face_id]['encoding'] = encoding
                            self.face_tracking[face_id]['name'] = name
                            self.face_tracking[face_id]['confidence'] = confidence
                    else:
                        # First time seeing this face
                        name, confidence = self._recognize_fast(encoding)
                        self.face_tracking[face_id]['encoding'] = encoding
                        self.face_tracking[face_id]['name'] = name
                        self.face_tracking[face_id]['confidence'] = confidence
                    
                    self.face_tracking[face_id]['last_seen'] = self.frame_count
                    face_names.append(name)
                    face_confidences.append(confidence)
            
            # Cache results
            self.cache_face_locations = face_locations
            self.cache_face_names = face_names
            self.cache_face_confidences = face_confidences
            self.cache_valid_frames = self.CACHE_LIFETIME
        
        # ALWAYS check liveness (for smooth real-time feedback)
        is_live, live_conf, live_msg, _ = self.liveness_detector.check_liveness(frame)
        
        # Update recognition buffer and check for attendance
        for i, (location, name, confidence) in enumerate(zip(face_locations, face_names, face_confidences)):
            if name != "Unknown":
                min_conf = config.MIN_CONFIDENCE if hasattr(config, 'MIN_CONFIDENCE') else 0.65
                
                if confidence >= min_conf:
                    # Update buffer
                    self.recognition_buffer[name]['count'] += 1
                    self.recognition_buffer[name]['confidence'].append(confidence)
                    
                    if is_live:
                        self.recognition_buffer[name]['liveness_passed'] = True
                    
                    # Check if ready to record attendance
                    buffer_data = self.recognition_buffer[name]
                    frame_required = config.FRAME_REQUIRED if hasattr(config, 'FRAME_REQUIRED') else 10
                    
                    if (buffer_data['count'] >= frame_required and 
                        buffer_data['liveness_passed']):
                        
                        avg_confidence = np.mean(buffer_data['confidence'])
                        
                        # Check cooldown
                        cooldown = config.ATTENDANCE_COOLDOWN if hasattr(config, 'ATTENDANCE_COOLDOWN') else 300
                        if current_time - self.last_recognition_time[name] > cooldown:
                            if self.attendance.record_attendance(name):
                                print(f"✓ Attendance: {name} ({avg_confidence:.1%}) - Liveness verified")
                            
                            self.last_recognition_time[name] = current_time
                            
                            # Reset buffer
                            self.recognition_buffer[name] = {
                                'count': 0,
                                'confidence': [],
                                'liveness_passed': False
                            }
        
        # Clean up old tracked faces
        if self.frame_count % 100 == 0:
            old_ids = [fid for fid, data in self.face_tracking.items() 
                      if self.frame_count - data['last_seen'] > 100]
            for fid in old_ids:
                del self.face_tracking[fid]
        
        # Prepare detection info for drawing
        detections = []
        for location, name, confidence in zip(face_locations, face_names, face_confidences):
            # Scale back to original size
            top, right, bottom, left = location
            top = int(top / 0.25)
            right = int(right / 0.25)
            bottom = int(bottom / 0.25)
            left = int(left / 0.25)
            
            buffer_data = self.recognition_buffer[name]
            
            detections.append({
                'bbox': (left, top, right - left, bottom - top),
                'name': name,
                'confidence': confidence,
                'liveness_passed': is_live,
                'liveness_message': live_msg,
                'buffer_count': buffer_data['count']
            })
        
        return detections, is_live, live_msg
    
    def draw_frame(self, frame, detections, is_live, live_msg):
        """Draw all visualizations on frame"""
        display_frame = frame.copy()
        
        # Draw face detections
        for det in detections:
            x, y, w, h = det['bbox']
            name = det['name']
            confidence = det['confidence']
            liveness_passed = det['liveness_passed']
            liveness_message = det['liveness_message']
            buffer_count = det['buffer_count']
            
            # Choose color based on liveness
            if liveness_passed:
                color = (0, 255, 0)  # Green - verified
                status = "VERIFIED"
            else:
                color = (0, 165, 255)  # Orange - verifying
                status = "VERIFYING"
            
            # Draw bounding box
            cv2.rectangle(display_frame, (x, y), (x + w, y + h), color, 2)
            
            # Draw name label with LARGER font
            label = f"{name} ({confidence:.1%})"
            font_scale = 0.8  # Increased from 0.6
            font_thickness = 2
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness)
            
            # Background for name
            cv2.rectangle(display_frame, (x, y - 40), 
                         (x + max(label_size[0], w), y), color, -1)
            cv2.putText(display_frame, label, (x + 5, y - 15), 
                       cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), font_thickness)
            
            # Status
            cv2.putText(display_frame, status, (x + 5, y - 2), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Progress indicator
            if not liveness_passed:
                frame_req = config.FRAME_REQUIRED if hasattr(config, 'FRAME_REQUIRED') else 10
                progress_text = f"Frames: {buffer_count}/{frame_req}"
                cv2.putText(display_frame, progress_text, (x, y + h + 25), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)  # Increased from 0.5
                
                # Liveness message
                cv2.putText(display_frame, liveness_message, (x, y + h + 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)  # Increased from 0.4
        
        # Draw liveness panel
        stats = self.liveness_detector.get_stats()
        h, w = display_frame.shape[:2]
        
        panel_w = 250
        panel_h = 120
        panel_x = w - panel_w - 10
        panel_y = 10
        
        overlay = display_frame.copy()
        cv2.rectangle(overlay, (panel_x, panel_y), 
                     (panel_x + panel_w, panel_y + panel_h), 
                     (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, display_frame, 0.3, 0, display_frame)
        
        # Title
        cv2.putText(display_frame, "LIVENESS CHECK", (panel_x + 10, panel_y + 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        # Stats
        y_offset = panel_y + 50
        cv2.putText(display_frame, 
                   f"Blinks: {stats['recent_blinks']}/{stats['required_blinks']}", 
                   (panel_x + 10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        
        y_offset += 25
        cv2.putText(display_frame, f"EAR: {stats['last_ear']:.3f}", 
                   (panel_x + 10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        y_offset += 25
        eye_status = "CLOSED" if stats['is_eye_closed'] else "OPEN"
        cv2.putText(display_frame, f"Eyes: {eye_status}", 
                   (panel_x + 10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        # Draw FPS
        cv2.putText(display_frame, f"FPS: {self.current_fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Cache info (for debugging)
        cache_info = f"Cache: {self.cache_valid_frames}/{self.CACHE_LIFETIME}"
        cv2.putText(display_frame, cache_info, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        
        return display_frame
    
    def cleanup(self):
        """Cleanup resources"""
        if hasattr(self, 'face_detection') and self.face_detection is not None:
            self.face_detection.close()
        if hasattr(self, 'liveness_detector'):
            del self.liveness_detector


def main():
    """Main function"""
    print("PRODUCTION FACE RECOGNITION")
    print("Features:")
    print("  • High-performance face detection (MediaPipe GPU)")
    print("  • Optimized face recognition (vectorized)")
    print("  • Anti-spoofing with blink detection")
    print("  • Face tracking (reduce re-encoding)")
    print("  • Aggressive caching (8 frames)")
    print()
    print("Expected Performance:")
    print("  • FPS: 25-30 (with anti-spoofing)")
    print("  • Responsiveness: Excellent (~0.3s delay)")
    print()
    print("Controls:")
    print("  'q' - Quit")
    print("  'r' - Reset liveness detector")
    print("  's' - Take screenshot")
    print("  '+' - Increase cache (more FPS, less responsive)")
    print("  '-' - Decrease cache (less FPS, more responsive)")
    print()
    
    # Initialize
    recognizer = ProductionRecognizer(use_gpu=True)
    
    # Open webcam
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        print("❌ Cannot open webcam")
        return
    
    # Set properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 60)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    print("✓ Camera ready. Starting recognition...")
    print()
    
    window_name = 'Production Face Recognition (Optimized + Secure)'
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 960, 720)  # Medium size: 960x720
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue
            
            # Process frame
            detections, is_live, live_msg = recognizer.process_frame(frame)
            
            # Draw visualizations
            display_frame = recognizer.draw_frame(frame, detections, is_live, live_msg)
            
            # Display
            cv2.imshow(window_name, display_frame)
            
            # Handle keys
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                recognizer.liveness_detector.reset()
                print("[Reset] Liveness detector reset")
            elif key == ord('s'):
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.jpg"
                cv2.imwrite(filename, display_frame)
                print(f"[Screenshot] Saved: {filename}")
            elif key == ord('+'):
                recognizer.CACHE_LIFETIME = min(15, recognizer.CACHE_LIFETIME + 2)
                print(f"Cache lifetime: {recognizer.CACHE_LIFETIME} frames")
            elif key == ord('-'):
                recognizer.CACHE_LIFETIME = max(3, recognizer.CACHE_LIFETIME - 2)
                print(f"Cache lifetime: {recognizer.CACHE_LIFETIME} frames")
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        recognizer.cleanup()
        
        print("\n" + "="*70)
        print("Session ended")
        print(f"Average FPS: {recognizer.current_fps:.1f}")
        print("="*70)


if __name__ == "__main__":
    main()
