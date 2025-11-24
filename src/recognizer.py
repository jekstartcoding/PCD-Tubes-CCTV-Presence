#!/usr/bin/env python3
"""
Face recognition system
"""

import pickle
import face_recognition
import cv2
import numpy as np
from pathlib import Path
import config
from attendance import AttendanceLogger

class FaceRecognizer:
    def __init__(self):
        self.known_encodings = []
        self.known_names = []
        self.consecutive_counter = {}
        self.attendance_logger = AttendanceLogger()
        self.frame_count = 0
        self.fps_counter = 0
        self.fps_start_time = None
        self.current_fps = 0
        
        # Optimization: cache for face recognition results
        self.last_face_locations = []
        self.last_face_names = []
        self.process_frame_counter = 0
        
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
            
            return True
            
        except Exception as e:
            print(f"✗ Error loading encodings: {str(e)}")
            return False
    
    def _calculate_fps(self):
        """Calculate and update FPS"""
        import time
        
        if self.fps_start_time is None:
            self.fps_start_time = time.time()
        
        self.fps_counter += 1
        
        # Update FPS every second
        elapsed_time = time.time() - self.fps_start_time
        if elapsed_time >= 1.0:
            self.current_fps = self.fps_counter / elapsed_time
            self.fps_counter = 0
            self.fps_start_time = time.time()
    
    def recognize_faces(self, frame):
        """
        Recognize faces in frame with optimization
        Args:
            frame: input frame (BGR format)
        Returns:
            tuple: (annotated_frame, recognized_names)
        """
        self.frame_count += 1
        self._calculate_fps()
        
        # OPTIMIZATION 1: Process face recognition only every N frames
        should_process = (self.process_frame_counter % config.PROCESS_EVERY_N_FRAMES) == 0
        self.process_frame_counter += 1
        
        if should_process:
            # OPTIMIZATION 2: Use configurable scale factor
            scale_factor = config.FACE_DETECTION_SCALE
            small_frame = cv2.resize(frame, (0, 0), fx=scale_factor, fy=scale_factor)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # OPTIMIZATION 3: Use faster HOG model by default (can switch to CNN if needed)
            model = "cnn" if config.USE_CNN_MODEL else "hog"
            face_locations = face_recognition.face_locations(rgb_small_frame, model=model)
            
            # Only compute encodings if faces are detected
            if len(face_locations) > 0:
                face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                
                recognized_names = []
                face_names = []
                
                for face_encoding in face_encodings:
                    # OPTIMIZATION 4: Use numpy vectorized operations for faster comparison
                    matches = face_recognition.compare_faces(
                        self.known_encodings, 
                        face_encoding, 
                        tolerance=config.TOLERANCE
                    )
                    name = "Unknown"
                    
                    # Use the known face with the smallest distance
                    face_distances = face_recognition.face_distance(self.known_encodings, face_encoding)
                    
                    if len(face_distances) > 0:
                        best_match_index = np.argmin(face_distances)
                        
                        if matches[best_match_index] and face_distances[best_match_index] < config.TOLERANCE:
                            name = self.known_names[best_match_index]
                            recognized_names.append(name)
                    
                    face_names.append(name)
                
                # Cache the results
                self.last_face_locations = face_locations
                self.last_face_names = face_names
                
                # Process consecutive frame counting
                self._update_consecutive_counter(recognized_names)
            else:
                # No faces detected
                self.last_face_locations = []
                self.last_face_names = []
                self._update_consecutive_counter([])
        
        # Always annotate frame (even if not processing recognition this frame)
        annotated_frame = self._annotate_frame(frame, self.last_face_locations, self.last_face_names)
        
        return annotated_frame, [name for name in self.last_face_names if name != "Unknown"]
    
    def _update_consecutive_counter(self, recognized_names):
        """Update consecutive frame counter for recognized faces"""
        # Reset counters for people not detected in current frame
        current_names = set(recognized_names)
        for name in list(self.consecutive_counter.keys()):
            if name not in current_names:
                self.consecutive_counter[name] = 0
        
        # Update counters for detected faces
        for name in recognized_names:
            if name != "Unknown":
                self.consecutive_counter[name] = self.consecutive_counter.get(name, 0) + 1
                
                # Check if attendance should be recorded
                if (self.consecutive_counter[name] >= config.FRAME_REQUIRED and 
                    self.attendance_logger.can_record_attendance(name)):
                    
                    success = self.attendance_logger.record_attendance(name)
                    if success:
                        print(f"🎉 ATTENDANCE RECORDED: {name}")
    
    def _annotate_frame(self, frame, face_locations, face_names):
        """
        Annotate frame with bounding boxes and names
        Args:
            frame: input frame
            face_locations: list of face locations
            face_names: list of face names
        Returns:
            annotated frame
        """
        annotated_frame = frame.copy()
        
        # Calculate scale factor for face locations
        scale_multiplier = int(1 / config.FACE_DETECTION_SCALE)
        
        # Scale back up face locations
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            # Scale back up face locations based on detection scale
            top *= scale_multiplier
            right *= scale_multiplier
            bottom *= scale_multiplier
            left *= scale_multiplier
            
            # Determine colors and status
            if name == "Unknown":
                color = (0, 0, 255)  # Red for unknown
                status = "UNKNOWN"
            else:
                # Check consecutive count
                consecutive_count = self.consecutive_counter.get(name, 0)
                
                if consecutive_count >= config.FRAME_REQUIRED:
                    if self.attendance_logger.is_attended_today(name):
                        color = (0, 255, 255)  # Yellow for already attended
                        status = "ALREADY ATTENDED"
                    else:
                        color = (0, 255, 0)  # Green for attendance recorded
                        status = "ATTENDANCE RECORDED"
                else:
                    color = (255, 0, 0)  # Blue for detection in progress
                    status = f"DETECTING ({consecutive_count}/{config.FRAME_REQUIRED})"
            
            # Draw rectangle around face
            cv2.rectangle(annotated_frame, (left, top), (right, bottom), color, 2)
            
            # Draw label background
            label_height = 60
            cv2.rectangle(annotated_frame, (left, bottom), (right, bottom + label_height), color, cv2.FILLED)
            
            # Draw name
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(annotated_frame, name, (left + 6, bottom + 20), 
                       font, config.FONT_SCALE, config.TEXT_COLOR, config.FONT_THICKNESS)
            
            # Draw status
            cv2.putText(annotated_frame, status, (left + 6, bottom + 40), 
                       font, config.FONT_SCALE * 0.7, config.TEXT_COLOR, 1)
        
        # Draw FPS and frame info
        self._draw_info_overlay(annotated_frame)
        
        return annotated_frame
    
    def _draw_info_overlay(self, frame):
        """Draw information overlay on frame"""
        height, width = frame.shape[:2]
        
        # Create semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (350, 120), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw text information
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        color = (255, 255, 255)
        thickness = 1
        
        # FPS
        cv2.putText(frame, f"FPS: {self.current_fps:.1f}", (20, 35), 
                   font, font_scale, color, thickness)
        
        # Frame count
        cv2.putText(frame, f"Frame: {self.frame_count}", (20, 55), 
                   font, font_scale, color, thickness)
        
        # Attendance count
        attendance_count = self.attendance_logger.get_attendance_count_today()
        cv2.putText(frame, f"Attendance Today: {attendance_count}", (20, 75), 
                   font, font_scale, color, thickness)
        
        # Known people count
        unique_known = len(set(self.known_names))
        cv2.putText(frame, f"Known People: {unique_known}", (20, 95), 
                   font, font_scale, color, thickness)
    
    def get_attendance_summary(self):
        """Get attendance summary"""
        return {
            'attended_today': self.attendance_logger.get_today_attendance(),
            'attendance_count': self.attendance_logger.get_attendance_count_today(),
            'known_people_count': len(set(self.known_names)),
            'total_frames_processed': self.frame_count,
            'current_fps': self.current_fps
        }
    
    def export_attendance_report(self, output_file=None):
        """Export attendance report"""
        return self.attendance_logger.export_attendance_report(output_file)
    
    def reset_consecutive_counters(self):
        """Reset all consecutive counters"""
        self.consecutive_counter.clear()
        print("Consecutive counters reset")
    
    def is_ready(self):
        """Check if recognizer is ready (encodings loaded)"""
        return len(self.known_encodings) > 0
