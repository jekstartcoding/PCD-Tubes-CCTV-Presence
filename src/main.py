#!/usr/bin/env python3
"""
Face Recognition Attendance System - Main Entry Point
"""

import cv2
import sys
import time
import argparse
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent))

import config
from video_stream import create_video_stream
from recognizer import FaceRecognizer
from attendance import AttendanceLogger

class AttendanceSystem:
    def __init__(self):
        self.video_stream = None
        self.recognizer = None
        self.running = False
        
    def initialize(self):
        """Initialize the attendance system"""
        print("=== Face Recognition Attendance System ===")
        print("Initializing system...")
        
        # Initialize face recognizer
        print("Loading face recognition system...")
        self.recognizer = FaceRecognizer()
        
        if not self.recognizer.is_ready():
            print("✗ Face recognition system not ready!")
            print("Please run 'python src/build_encodings.py' first!")
            return False
        
        # Initialize video stream
        print("Initializing video stream...")
        self.video_stream = create_video_stream()
        
        if not self.video_stream.start():
            print("✗ Could not start video stream!")
            return False
        
        print("✓ System initialized successfully!")
        return True
    
    def run(self):
        """Run the attendance system"""
        if not self.initialize():
            return False
        
        print("\n=== Starting Attendance System ===")
        print("Press 'q' to quit")
        print("Press 'r' to reset consecutive counters")
        print("Press 's' to show attendance summary")
        print("Press 'e' to export attendance report")
        print("Press SPACE to pause/resume")
        print("=" * 50)
        
        self.running = True
        paused = False
        
        try:
            while self.running:
                if not paused:
                    # Read frame from video stream
                    ret, frame = self.video_stream.read()
                    
                    if not ret:
                        print("Could not read frame from video stream")
                        time.sleep(0.1)
                        continue
                    
                    # Process frame for face recognition
                    annotated_frame, recognized_names = self.recognizer.recognize_faces(frame)
                    
                    # Resize frame for display
                    if config.DISPLAY_SCALE != 1.0:
                        height, width = annotated_frame.shape[:2]
                        new_width = int(width * config.DISPLAY_SCALE)
                        new_height = int(height * config.DISPLAY_SCALE)
                        annotated_frame = cv2.resize(annotated_frame, (new_width, new_height))
                    
                    # Display frame
                    cv2.imshow('Face Recognition Attendance System', annotated_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("Quitting...")
                    break
                elif key == ord('r'):
                    self.recognizer.reset_consecutive_counters()
                    print("Consecutive counters reset")
                elif key == ord('s'):
                    self._show_attendance_summary()
                elif key == ord('e'):
                    self._export_attendance_report()
                elif key == ord(' '):  # Space bar
                    paused = not paused
                    status = "PAUSED" if paused else "RESUMED"
                    print(f"System {status}")
        
        except KeyboardInterrupt:
            print("\nReceived interrupt signal, shutting down...")
        
        finally:
            self._cleanup()
        
        return True
    
    def _show_attendance_summary(self):
        """Show attendance summary"""
        summary = self.recognizer.get_attendance_summary()
        
        print("\n" + "=" * 50)
        print("ATTENDANCE SUMMARY")
        print("=" * 50)
        print(f"People attended today: {summary['attendance_count']}")
        print(f"Attendees: {', '.join(summary['attended_today']) if summary['attended_today'] else 'None'}")
        print(f"Known people in system: {summary['known_people_count']}")
        print(f"Frames processed: {summary['total_frames_processed']}")
        print(f"Current FPS: {summary['current_fps']:.1f}")
        print("=" * 50 + "\n")
    
    def _export_attendance_report(self):
        """Export attendance report"""
        output_file = self.recognizer.export_attendance_report()
        if output_file:
            print(f"✓ Attendance report exported to: {output_file}")
        else:
            print("✗ Failed to export attendance report")
    
    def _cleanup(self):
        """Clean up resources"""
        print("Cleaning up...")
        
        if self.video_stream:
            self.video_stream.stop()
        
        cv2.destroyAllWindows()
        
        # Show final summary
        if self.recognizer:
            print("\nFinal Summary:")
            self._show_attendance_summary()
        
        print("System shutdown complete")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Face Recognition Attendance System')
    parser.add_argument('--webcam', action='store_true', 
                       help='Force use default webcam (camera 0)')
    parser.add_argument('--camera', type=int, 
                       help='Camera index (0=default, 1=second camera, 2=third, etc.)')
    parser.add_argument('--rtsp', type=str, 
                       help='RTSP URL (override config)')
    parser.add_argument('--tolerance', type=float, default=config.TOLERANCE,
                       help=f'Face recognition tolerance (default: {config.TOLERANCE})')
    parser.add_argument('--frames', type=int, default=config.FRAME_REQUIRED,
                       help=f'Required consecutive frames (default: {config.FRAME_REQUIRED})')
    
    args = parser.parse_args()
    
    # Override config based on arguments
    if args.webcam:
        config.VIDEO_SOURCE = 0
        print("Using default webcam (camera 0)")
    elif args.camera is not None:
        config.VIDEO_SOURCE = args.camera
        print(f"Using camera {args.camera}")
    elif args.rtsp:
        config.VIDEO_SOURCE = args.rtsp
        print(f"Using RTSP: {args.rtsp}")
    
    if args.tolerance != config.TOLERANCE:
        config.TOLERANCE = args.tolerance
        print(f"Face recognition tolerance set to: {args.tolerance}")
    
    if args.frames != config.FRAME_REQUIRED:
        config.FRAME_REQUIRED = args.frames
        print(f"Required consecutive frames set to: {args.frames}")
    
    # Run the system
    system = AttendanceSystem()
    success = system.run()
    
    if not success:
        print("System failed to start properly")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
