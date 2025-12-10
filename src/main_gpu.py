#!/usr/bin/env python3
"""
Face Recognition Attendance System - GPU Accelerated Version
"""

import cv2
import sys
import time
import argparse
import numpy as np
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent))

import config
from video_stream import create_video_stream
from recognizer_gpu import FaceRecognizerGPU

def main():
    parser = argparse.ArgumentParser(description='GPU-Accelerated Face Recognition Attendance System')
    parser.add_argument('--webcam', action='store_true', help='Force use webcam (override config)')
    parser.add_argument('--rtsp', type=str, help='RTSP URL (override config)')
    parser.add_argument('--no-gpu', action='store_true', help='Disable GPU acceleration')
    args = parser.parse_args()
    
    # Override config if needed
    if args.webcam:
        config.VIDEO_SOURCE = 0
    elif args.rtsp:
        config.VIDEO_SOURCE = args.rtsp
    
    use_gpu = not args.no_gpu
    
    print("="*60)
    print("  FACE RECOGNITION ATTENDANCE SYSTEM (GPU MODE)")
    print("="*60)
    print()
    print(f"GPU Acceleration: {'ENABLED' if use_gpu else 'DISABLED'}")
    print(f"Video Source: {config.VIDEO_SOURCE}")
    print(f"Detection Method: MediaPipe" if use_gpu else "dlib HOG")
    print()
    
    # Initialize face recognizer
    print("Loading face recognition system...")
    recognizer = FaceRecognizerGPU(use_gpu=use_gpu)
    
    # Initialize video stream
    print("Initializing video stream...")
    video_stream = create_video_stream()
    
    if not video_stream.start():
        print("✗ Could not start video stream!")
        return 1
    
    print("✓ System initialized successfully!")
    print()
    print("Controls:")
    print("  q     - Quit")
    print("  r     - Reset consecutive counters")
    print("  s     - Show attendance summary")
    print("  SPACE - Pause/Resume")
    print()
    print("="*60)
    print()
    
    paused = False
    
    try:
        while True:
            # Get frame from video stream
            frame = video_stream.read()
            
            if frame is None:
                time.sleep(0.05)
                continue
            
            # Validate frame
            if not isinstance(frame, np.ndarray) or frame.size == 0:
                time.sleep(0.05)
                continue
            
            # Process frame
            if not paused:
                annotated_frame = recognizer.process_frame(frame)
            else:
                annotated_frame = frame.copy()
                cv2.putText(
                    annotated_frame,
                    "PAUSED",
                    (10, 100),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2
                )
            
            # Display
            if annotated_frame is not None and isinstance(annotated_frame, np.ndarray):
                try:
                    # Resize for display
                    display_frame = cv2.resize(
                        annotated_frame,
                        (0, 0),
                        fx=config.DISPLAY_SCALE,
                        fy=config.DISPLAY_SCALE
                    )
                    
                    cv2.imshow('Face Recognition Attendance System (GPU)', display_frame)
                except Exception as e:
                    print(f"Display error: {e}")
                    continue
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("\nQuitting...")
                break
            elif key == ord('r'):
                recognizer.reset_counters()
            elif key == ord('s'):
                print("\n" + "="*60)
                print("ATTENDANCE SUMMARY")
                print("="*60)
                summary = recognizer.get_attendance_summary()
                print(summary)
                print("="*60)
                print()
            elif key == ord(' '):
                paused = not paused
                print(f"{'Paused' if paused else 'Resumed'}")
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    
    finally:
        print("Cleaning up...")
        video_stream.stop()
        recognizer.cleanup()
        cv2.destroyAllWindows()
        print("✓ System shutdown complete")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
