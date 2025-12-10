"""
Liveness Detection Module using Blink Detection
Prevents spoofing attacks using photos or videos by detecting real eye blinks
Uses MediaPipe Face Mesh for eye landmark detection
"""

import cv2
import numpy as np
import mediapipe as mp
from scipy.spatial import distance
from collections import deque
import time


class LivenessDetector:
    """
    Detects if a face is from a live person using blink detection
    
    Algorithm:
    1. Detect 468 face landmarks using MediaPipe Face Mesh
    2. Calculate Eye Aspect Ratio (EAR) for both eyes
    3. Detect blinks when EAR drops below threshold
    4. Require N blinks within T seconds to pass liveness check
    """
    
    # Eye landmarks indices for MediaPipe Face Mesh (468 landmarks)
    # Left eye: 33, 160, 158, 133, 153, 144
    # Right eye: 362, 385, 387, 263, 373, 380
    LEFT_EYE_INDICES = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE_INDICES = [362, 385, 387, 263, 373, 380]
    
    def __init__(self, 
                 ear_threshold=0.30,
                 consec_frames=1,
                 required_blinks=1,
                 time_window=8.0,
                 enable_challenge=False):
        """
        Initialize liveness detector
        
        Args:
            ear_threshold: Eye Aspect Ratio threshold (below = eye closed)
            consec_frames: Consecutive frames with low EAR to count as blink
            required_blinks: Number of blinks required to pass
            time_window: Time window in seconds to detect required blinks
            enable_challenge: If True, show "Please blink" message
        """
        self.ear_threshold = ear_threshold
        self.consec_frames = consec_frames
        self.required_blinks = required_blinks
        self.time_window = time_window
        self.enable_challenge = enable_challenge
        
        # Initialize MediaPipe Face Mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3
        )
        
        # State tracking
        self.blink_counter = 0
        self.frame_counter = 0
        self.blink_times = deque(maxlen=10)  # Store last 10 blink timestamps
        self.is_eye_closed = False
        self.last_ear = 0.0
        
        # Challenge mode
        self.challenge_start_time = None
        self.challenge_active = False
        
    def calculate_ear(self, eye_landmarks):
        """
        Calculate Eye Aspect Ratio (EAR)
        
        EAR Formula:
        EAR = (||p2 - p6|| + ||p3 - p5||) / (2 * ||p1 - p4||)
        
        Where:
        - p1, p4 are horizontal eye corners
        - p2, p3, p5, p6 are vertical eye points
        
        Args:
            eye_landmarks: Array of 6 (x,y) points for one eye
            
        Returns:
            float: Eye Aspect Ratio (lower = more closed)
        """
        # Vertical distances
        vertical1 = distance.euclidean(eye_landmarks[1], eye_landmarks[5])
        vertical2 = distance.euclidean(eye_landmarks[2], eye_landmarks[4])
        
        # Horizontal distance
        horizontal = distance.euclidean(eye_landmarks[0], eye_landmarks[3])
        
        # Calculate EAR
        if horizontal == 0:
            return 0.0
        
        ear = (vertical1 + vertical2) / (2.0 * horizontal)
        return ear
    
    def extract_eye_landmarks(self, face_landmarks, image_width, image_height, eye_indices):
        """
        Extract eye landmark coordinates from face mesh
        
        Args:
            face_landmarks: MediaPipe face landmarks
            image_width: Image width in pixels
            image_height: Image height in pixels
            eye_indices: List of landmark indices for the eye
            
        Returns:
            numpy array: Eye landmark coordinates [(x1,y1), (x2,y2), ...]
        """
        landmarks = []
        for idx in eye_indices:
            landmark = face_landmarks.landmark[idx]
            x = int(landmark.x * image_width)
            y = int(landmark.y * image_height)
            landmarks.append([x, y])
        
        return np.array(landmarks)
    
    def detect_blink(self, frame):
        """
        Detect blinks in a single frame
        
        Args:
            frame: BGR image from camera
            
        Returns:
            tuple: (blink_detected, ear_value, status_message)
        """
        # Convert to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return False, 0.0, "No face detected"
        
        # Get first face landmarks
        face_landmarks = results.multi_face_landmarks[0]
        h, w = frame.shape[:2]
        
        # Extract eye landmarks
        left_eye = self.extract_eye_landmarks(face_landmarks, w, h, self.LEFT_EYE_INDICES)
        right_eye = self.extract_eye_landmarks(face_landmarks, w, h, self.RIGHT_EYE_INDICES)
        
        # Calculate EAR for both eyes
        left_ear = self.calculate_ear(left_eye)
        right_ear = self.calculate_ear(right_eye)
        avg_ear = (left_ear + right_ear) / 2.0
        
        self.last_ear = avg_ear
        
        # Detect blink
        blink_detected = False
        
        if avg_ear < self.ear_threshold:
            # Eye is closed
            self.frame_counter += 1
            if not self.is_eye_closed:
                self.is_eye_closed = True
        else:
            # Eye is open
            if self.is_eye_closed and self.frame_counter >= self.consec_frames:
                # Blink completed!
                self.blink_counter += 1
                self.blink_times.append(time.time())
                blink_detected = True
            
            self.frame_counter = 0
            self.is_eye_closed = False
        
        status = f"EAR: {avg_ear:.2f} | Blinks: {self.blink_counter}"
        return blink_detected, avg_ear, status
    
    def check_liveness(self, frame):
        """
        Check if face passes liveness test
        
        Args:
            frame: BGR image from camera
            
        Returns:
            tuple: (is_live, confidence, message, visualization_frame)
        """
        blink_detected, ear, status = self.detect_blink(frame)
        
        # Remove old blinks outside time window
        current_time = time.time()
        while self.blink_times and (current_time - self.blink_times[0]) > self.time_window:
            self.blink_times.popleft()
        
        recent_blinks = len(self.blink_times)
        
        # Check if liveness test passed
        is_live = recent_blinks >= self.required_blinks
        
        # Calculate confidence based on blink pattern
        confidence = min(1.0, recent_blinks / self.required_blinks)
        
        # Generate message
        if is_live:
            message = f"✓ Liveness confirmed ({recent_blinks} blinks)"
        else:
            remaining = self.required_blinks - recent_blinks
            message = f"Please blink {remaining} more time(s)"
        
        # Create visualization
        vis_frame = self.visualize(frame, ear, recent_blinks, is_live, message)
        
        return is_live, confidence, message, vis_frame
    
    def visualize(self, frame, ear, blink_count, is_live, message):
        """
        Draw liveness detection visualization on frame
        
        Args:
            frame: Original frame
            ear: Current Eye Aspect Ratio
            blink_count: Number of recent blinks
            is_live: Whether liveness test passed
            message: Status message
            
        Returns:
            frame with visualization overlay
        """
        vis_frame = frame.copy()
        h, w = vis_frame.shape[:2]
        
        # Status panel background
        panel_height = 120
        overlay = vis_frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, panel_height), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, vis_frame, 0.3, 0, vis_frame)
        
        # Status text
        status_color = (0, 255, 0) if is_live else (0, 165, 255)
        cv2.putText(vis_frame, "LIVENESS CHECK", (10, 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # EAR indicator
        ear_text = f"EAR: {ear:.3f}"
        ear_color = (0, 255, 0) if ear > self.ear_threshold else (0, 0, 255)
        cv2.putText(vis_frame, ear_text, (10, 55), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, ear_color, 2)
        
        # Blink counter
        blink_text = f"Blinks: {blink_count}/{self.required_blinks}"
        cv2.putText(vis_frame, blink_text, (10, 85), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
        
        # Status message
        cv2.putText(vis_frame, message, (10, 115), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # EAR bar indicator
        bar_width = 200
        bar_height = 20
        bar_x = w - bar_width - 10
        bar_y = 10
        
        # Background bar
        cv2.rectangle(vis_frame, (bar_x, bar_y), 
                     (bar_x + bar_width, bar_y + bar_height), 
                     (100, 100, 100), -1)
        
        # EAR level bar
        ear_normalized = min(1.0, ear / 0.4)  # Normalize to 0.4 max
        bar_fill = int(bar_width * ear_normalized)
        cv2.rectangle(vis_frame, (bar_x, bar_y), 
                     (bar_x + bar_fill, bar_y + bar_height), 
                     ear_color, -1)
        
        # Threshold line
        threshold_x = bar_x + int(bar_width * (self.ear_threshold / 0.4))
        cv2.line(vis_frame, (threshold_x, bar_y), 
                (threshold_x, bar_y + bar_height), (0, 255, 255), 2)
        
        return vis_frame
    
    def reset(self):
        """Reset detector state"""
        self.blink_counter = 0
        self.frame_counter = 0
        self.blink_times.clear()
        self.is_eye_closed = False
        self.challenge_start_time = None
        self.challenge_active = False
    
    def get_stats(self):
        """
        Get current detection statistics
        
        Returns:
            dict: Statistics dictionary
        """
        return {
            'total_blinks': self.blink_counter,
            'recent_blinks': len(self.blink_times),
            'last_ear': self.last_ear,
            'is_eye_closed': self.is_eye_closed,
            'required_blinks': self.required_blinks,
            'time_window': self.time_window
        }
    
    def __del__(self):
        """Cleanup"""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()


class SimpleLivenessDetector:
    """
    Simplified liveness detector for integration with existing recognizer
    Uses head movement detection as alternative to blink detection
    """
    
    def __init__(self, motion_threshold=10, required_motion_frames=5):
        """
        Initialize simple liveness detector
        
        Args:
            motion_threshold: Minimum pixel movement to count as motion
            required_motion_frames: Number of frames with motion required
        """
        self.motion_threshold = motion_threshold
        self.required_motion_frames = required_motion_frames
        self.prev_gray = None
        self.motion_frames = 0
        
    def detect(self, frame):
        """
        Simple motion-based liveness detection
        
        Args:
            frame: BGR image
            
        Returns:
            tuple: (is_live, confidence, message)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        if self.prev_gray is None:
            self.prev_gray = gray
            return False, 0.0, "Initializing..."
        
        # Calculate frame difference
        diff = cv2.absdiff(self.prev_gray, gray)
        motion = np.sum(diff) / (frame.shape[0] * frame.shape[1])
        
        if motion > self.motion_threshold:
            self.motion_frames += 1
        else:
            self.motion_frames = max(0, self.motion_frames - 1)
        
        self.prev_gray = gray
        
        is_live = self.motion_frames >= self.required_motion_frames
        confidence = min(1.0, self.motion_frames / self.required_motion_frames)
        
        if is_live:
            message = "✓ Live person detected"
        else:
            message = f"Move your head ({self.motion_frames}/{self.required_motion_frames})"
        
        return is_live, confidence, message
    
    def reset(self):
        """Reset detector state"""
        self.prev_gray = None
        self.motion_frames = 0


# Demo/Test function
def test_liveness_detector():
    """Test liveness detector with webcam"""
    print("=" * 60)
    print("Liveness Detection Test")
    print("=" * 60)
    print("Instructions:")
    print("1. Look at the camera")
    print(f"2. Blink naturally 2-3 times")
    print("3. Green checkmark = Liveness confirmed")
    print("4. Press 'q' to quit, 'r' to reset")
    print("=" * 60)
    
    # Initialize detector
    detector = LivenessDetector(
        ear_threshold=0.30,
        consec_frames=1,
        required_blinks=1,
        time_window=8.0
    )
    
    # Open webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Cannot open webcam")
        return
    
    print("\n✓ Webcam opened. Starting detection...\n")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Check liveness
        is_live, confidence, message, vis_frame = detector.check_liveness(frame)
        
        # Display result
        cv2.imshow('Liveness Detection Test', vis_frame)
        
        # Print status
        if is_live:
            print(f"\r✓ {message} (Confidence: {confidence:.2%})  ", end='', flush=True)
        
        # Handle key press
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            detector.reset()
            print("\n[Reset] Detector reset")
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Print final stats
    print("\n\n" + "=" * 60)
    print("Final Statistics:")
    stats = detector.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    print("=" * 60)


if __name__ == "__main__":
    # Run test
    test_liveness_detector()
