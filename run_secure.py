"""
Face Recognition with Anti-Spoofing (Liveness Detection)
Combines face recognition with blink detection to prevent photo/video spoofing
"""

import cv2
import numpy as np
import sys
import time
import face_recognition
from pathlib import Path
from collections import defaultdict

# Add src directory to path
sys.path.append(str(Path(__file__).parent / "src"))

from liveness_detector import LivenessDetector
from recognizer_optimized import FaceRecognizerOptimized
from attendance import AttendanceLogger
import config


class SecureRecognizer:
    """
    Face recognizer with integrated liveness detection
    Only records attendance after passing both:
    1. Face recognition (identity verification)
    2. Liveness detection (anti-spoofing)
    """
    
    def __init__(self, enable_liveness=True, liveness_mode='blink', use_gpu=True):
        """
        Initialize secure recognizer
        
        Args:
            enable_liveness: Enable liveness detection
            liveness_mode: 'blink' or 'motion' detection
            use_gpu: Use GPU acceleration (MediaPipe)
        """
        self.enable_liveness = enable_liveness
        self.liveness_mode = liveness_mode
        
        # Initialize optimized face recognizer (uses GPU by default)
        print("Loading optimized face recognizer...")
        self.recognizer = FaceRecognizerOptimized(use_gpu=use_gpu)
        print(f"✓ Loaded {len(self.recognizer.known_names)} face encodings")
        
        # Initialize liveness detector
        if self.enable_liveness:
            if liveness_mode == 'blink':
                self.liveness_detector = LivenessDetector(
                    ear_threshold=0.25,
                    consec_frames=2,
                    required_blinks=2,
                    time_window=5.0
                )
                print("✓ Blink-based liveness detection enabled")
            else:
                from liveness_detector import SimpleLivenessDetector
                self.liveness_detector = SimpleLivenessDetector()
                print("✓ Motion-based liveness detection enabled")
        
        # Initialize attendance logger
        self.attendance = AttendanceLogger()
        
        # Recognition state
        self.recognition_buffer = defaultdict(lambda: {'count': 0, 'confidence': [], 'liveness_passed': False})
        self.last_recognition_time = defaultdict(float)
        
        # Performance optimization - caching
        self.frame_count = 0
        self.process_every_n_frames = 3  # Process every 3 frames (best balance: speed + responsiveness)
        self.cache_detections = []
        self.cache_valid = 0
        
        print("✓ Secure recognizer initialized\n")
    
    def process_frame(self, frame):
        """
        Process single frame with face detection, recognition, and liveness check
        OPTIMIZED: Process every N frames, use cached results for intermediate frames
        
        Args:
            frame: BGR image from camera
            
        Returns:
            tuple: (processed_frame, detections_info)
        """
        display_frame = frame.copy()
        self.frame_count += 1
        
        # Use cached detections for intermediate frames (optimization)
        if self.cache_valid > 0:
            self.cache_valid -= 1
            detections = self.cache_detections
            
            # Still check liveness on every frame for smooth feedback
            if self.enable_liveness:
                _, _, _, _ = self.liveness_detector.check_liveness(frame)
            
            # Draw cached detections
            for det in detections:
                self.draw_detection(display_frame, 
                                  det['bbox'][0], det['bbox'][1], 
                                  det['bbox'][2], det['bbox'][3],
                                  det['name'], det['confidence'], 
                                  det['liveness_passed'], det['liveness_message'], 
                                  det['buffer_count'])
        
        # Process full detection every N frames
        elif self.frame_count % self.process_every_n_frames == 0:
            # Detect and recognize faces using optimized recognizer
            # Scale down for faster detection
            scale = 0.25
            small_frame = cv2.resize(frame, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
            
            # Get face locations and encodings
            face_locations = self.recognizer._detect_faces_fast(small_frame)
            
            detections = []
            
            if face_locations:
                rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                face_encodings = face_recognition.face_encodings(rgb_small, face_locations)
                
                for location, encoding in zip(face_locations, face_encodings):
                    # Recognize face
                    name, confidence = self.recognizer._recognize_fast(encoding)
                    
                    # Scale back coordinates
                    top, right, bottom, left = location
                    top = int(top / scale)
                    right = int(right / scale)
                    bottom = int(bottom / scale)
                    left = int(left / scale)
                    
                    x, y, w, h = left, top, right - left, bottom - top
                    
                    if name != "Unknown" and confidence >= config.MIN_CONFIDENCE:
                        # Check liveness
                        liveness_passed = False
                        liveness_message = ""
                        
                        if self.enable_liveness:
                            is_live, live_conf, live_msg, _ = self.liveness_detector.check_liveness(frame)
                            liveness_passed = is_live
                            liveness_message = live_msg
                        else:
                            liveness_passed = True
                            liveness_message = "Liveness check disabled"
                        
                        # Update recognition buffer
                        self.recognition_buffer[name]['count'] += 1
                        self.recognition_buffer[name]['confidence'].append(confidence)
                        
                        if liveness_passed:
                            self.recognition_buffer[name]['liveness_passed'] = True
                        
                        # Check if should record attendance
                        buffer_data = self.recognition_buffer[name]
                        if (buffer_data['count'] >= config.FRAME_REQUIRED and 
                            buffer_data['liveness_passed']):
                            
                            avg_confidence = np.mean(buffer_data['confidence'])
                            
                            # Check cooldown
                            current_time = time.time()
                            if current_time - self.last_recognition_time[name] > config.ATTENDANCE_COOLDOWN:
                                # Record attendance
                                if self.attendance.record_attendance(name):
                                    print(f"✓ Attendance recorded: {name} ({avg_confidence:.1%}) - Liveness confirmed")
                                self.last_recognition_time[name] = current_time
                                
                                # Reset buffer
                                self.recognition_buffer[name] = {
                                    'count': 0, 
                                    'confidence': [], 
                                    'liveness_passed': False
                                }
                        
                        # Store detection info
                        detections.append({
                            'bbox': (x, y, w, h),
                            'name': name,
                            'confidence': confidence,
                            'liveness_passed': liveness_passed,
                            'liveness_message': liveness_message,
                            'buffer_count': buffer_data['count']
                        })
                        
                        # Draw on frame
                        self.draw_detection(display_frame, x, y, w, h, 
                                          name, confidence, liveness_passed, 
                                          liveness_message, buffer_data['count'])
            
            # Cache results for next frames
            self.cache_detections = detections
            self.cache_valid = self.process_every_n_frames - 1
        
        # Draw liveness visualization if enabled
        if self.enable_liveness and self.liveness_mode == 'blink':
            display_frame = self.draw_liveness_panel(display_frame)
        
        return display_frame, self.cache_detections if self.cache_valid >= 0 else []
    
    def draw_detection(self, frame, x, y, w, h, name, confidence, 
                      liveness_passed, liveness_msg, buffer_count):
        """Draw detection box and info on frame"""
        # Choose color based on liveness
        if liveness_passed:
            color = (0, 255, 0)  # Green - verified
            status = "VERIFIED"
        else:
            color = (0, 165, 255)  # Orange - verifying
            status = "VERIFYING"
        
        # Draw bounding box
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        
        # Draw name label
        label = f"{name} ({confidence:.1%})"
        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        
        # Background for name
        cv2.rectangle(frame, (x, y - 35), (x + max(label_size[0], w), y), color, -1)
        cv2.putText(frame, label, (x + 5, y - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Status
        cv2.putText(frame, status, (x + 5, y - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        # Progress indicator
        if not liveness_passed:
            progress_text = f"Frames: {buffer_count}/{config.FRAME_REQUIRED}"
            cv2.putText(frame, progress_text, (x, y + h + 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Liveness message
            cv2.putText(frame, liveness_msg, (x, y + h + 45), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    
    def draw_liveness_panel(self, frame):
        """Draw liveness detection panel"""
        if not hasattr(self, 'liveness_detector'):
            return frame
        
        stats = self.liveness_detector.get_stats()
        h, w = frame.shape[:2]
        
        # Panel background
        panel_w = 250
        panel_h = 120
        panel_x = w - panel_w - 10
        panel_y = 10
        
        overlay = frame.copy()
        cv2.rectangle(overlay, (panel_x, panel_y), 
                     (panel_x + panel_w, panel_y + panel_h), 
                     (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Title
        cv2.putText(frame, "LIVENESS CHECK", (panel_x + 10, panel_y + 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        # Stats
        y_offset = panel_y + 50
        cv2.putText(frame, f"Blinks: {stats['recent_blinks']}/{stats['required_blinks']}", 
                   (panel_x + 10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        
        y_offset += 25
        cv2.putText(frame, f"EAR: {stats['last_ear']:.3f}", 
                   (panel_x + 10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        y_offset += 25
        eye_status = "CLOSED" if stats['is_eye_closed'] else "OPEN"
        cv2.putText(frame, f"Eyes: {eye_status}", 
                   (panel_x + 10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        return frame
    
    def cleanup(self):
        """Cleanup resources"""
        if hasattr(self, 'recognizer'):
            self.recognizer.cleanup()
        if hasattr(self, 'liveness_detector'):
            del self.liveness_detector


def main():
    """Main function to run secure face recognition"""
    print("=" * 70)
    print("Secure Face Recognition with Anti-Spoofing")
    print("=" * 70)
    print("Features:")
    print("  • Face Recognition (Identity Verification)")
    print("  • Blink Detection (Liveness/Anti-Spoofing)")
    print("  • GPU Acceleration (MediaPipe)")
    print("\nInstructions:")
    print("  1. Look at the camera")
    print("  2. Blink naturally 2-3 times within 5 seconds")
    print("  3. System will verify your identity + liveness")
    print("  4. Green box = Verified, Orange box = Verifying")
    print("\nControls:")
    print("  'q' - Quit")
    print("  'r' - Reset liveness detector")
    print("  's' - Take screenshot")
    print("=" * 70)
    
    # Initialize recognizer
    recognizer = SecureRecognizer(enable_liveness=True, liveness_mode='blink')
    
    # Open webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("\n❌ Error: Cannot open webcam")
        return
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    print("\n✓ Camera opened. Starting recognition...\n")
    
    # FPS calculation
    fps_start_time = time.time()
    fps_frame_count = 0
    fps = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Process frame
            display_frame, detections = recognizer.process_frame(frame)
            
            # Calculate FPS
            fps_frame_count += 1
            if fps_frame_count >= 30:
                fps = fps_frame_count / (time.time() - fps_start_time)
                fps_start_time = time.time()
                fps_frame_count = 0
            
            # Draw FPS
            cv2.putText(display_frame, f"FPS: {fps:.1f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Display
            cv2.imshow('Secure Face Recognition', display_frame)
            
            # Handle keys
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                if hasattr(recognizer, 'liveness_detector'):
                    recognizer.liveness_detector.reset()
                    print("\n[Reset] Liveness detector reset")
            elif key == ord('s'):
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.jpg"
                cv2.imwrite(filename, display_frame)
                print(f"\n[Screenshot] Saved: {filename}")
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    
    finally:
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        recognizer.cleanup()
        
        print("\n" + "=" * 70)
        print("Session ended")
        print("=" * 70)


if __name__ == "__main__":
    main()
