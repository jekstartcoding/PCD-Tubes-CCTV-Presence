#!/usr/bin/env python3
"""
ULTRA-OPTIMIZED Face Recognition Demo
Maximum FPS with aggressive optimizations
"""

import cv2
import sys
import numpy as np
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "src"))

try:
    import config
    from recognizer_optimized import FaceRecognizerOptimized
    print("✓ Modules loaded")
except Exception as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

print("="*70)
print("  ULTRA-OPTIMIZED FACE RECOGNITION - MAXIMUM FPS MODE")
print("="*70)
print()
print("OPTIMIZATIONS ENABLED:")
print("  ✓ Aggressive caching (10-frame reuse)")
print("  ✓ 1/4 resolution (16x faster processing)")
print("  ✓ Face tracking (avoid re-encoding)")
print("  ✓ Vectorized recognition (NumPy)")
print("  ✓ Fast interpolation (INTER_NEAREST)")
print("  ✓ Minimal drawing operations")
print("  ✓ Batch encoding")
print()
print("EXPECTED FPS:")
print("  • GPU Mode (MediaPipe): 40-60 FPS")
print("  • CPU Mode (HOG): 25-40 FPS")
print()
print("="*70)
print()

# Initialize recognizer
print("Loading face recognizer...")
try:
    recognizer = FaceRecognizerOptimized(use_gpu=True)
    print("✓ Recognizer loaded")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Open webcam
print("Opening webcam...")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("✗ Cannot open webcam!")
    sys.exit(1)

# Set optimal properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 60)  # Request max FPS
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimal buffer

print("✓ Webcam ready")
print()
print("CONTROLS:")
print("  Q     - Quit")
print("  R     - Reset counters")
print("  SPACE - Pause/Resume")
print("  +     - Increase cache lifetime")
print("  -     - Decrease cache lifetime")
print()
print("="*70)
print()

# Create window
window_name = 'OPTIMIZED Face Recognition - Press Q to quit'
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.resizeWindow(window_name, 1024, 768)

paused = False
frame_count = 0
show_info = True

print("🚀 Starting optimized recognition...")
print()

try:
    while True:
        ret, frame = cap.read()
        
        if not ret or frame is None:
            continue
        
        frame_count += 1
        
        try:
            if not paused:
                # Process with optimizations
                annotated = recognizer.process_frame(frame)
                if annotated is None:
                    annotated = frame
            else:
                annotated = frame.copy()
                cv2.putText(annotated, "PAUSED", (10, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 3)
            
            # Add optimization info
            if show_info:
                cache_life = recognizer.cache_valid_frames
                tracked_faces = len(recognizer.face_tracking)
                
                info_text = f"Cache: {cache_life}/10 | Tracked: {tracked_faces}"
                cv2.putText(annotated, info_text, (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            
            cv2.imshow(window_name, annotated)
            
            # Status every 60 frames
            if frame_count % 60 == 0:
                print(f"Frame {frame_count} | FPS: {recognizer.current_fps:.1f} | "
                      f"Tracked faces: {len(recognizer.face_tracking)}")
        
        except Exception as e:
            print(f"Error: {e}")
            cv2.imshow(window_name, frame)
        
        # Keyboard controls
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('r'):
            recognizer.reset_counters()
        elif key == ord(' '):
            paused = not paused
            print(f"{'PAUSED' if paused else 'RESUMED'}")
        elif key == ord('+'):
            recognizer.CACHE_LIFETIME = min(20, recognizer.CACHE_LIFETIME + 5)
            print(f"Cache lifetime: {recognizer.CACHE_LIFETIME}")
        elif key == ord('-'):
            recognizer.CACHE_LIFETIME = max(1, recognizer.CACHE_LIFETIME - 5)
            print(f"Cache lifetime: {recognizer.CACHE_LIFETIME}")
        elif key == ord('i'):
            show_info = not show_info

except KeyboardInterrupt:
    print("\n\nInterrupted")

except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()

finally:
    print("\nCleaning up...")
    cap.release()
    recognizer.cleanup()
    cv2.destroyAllWindows()
    print("✓ Done")
    print(f"\nTotal frames: {frame_count}")
    print(f"Average FPS: {recognizer.current_fps:.1f}")
    print()
