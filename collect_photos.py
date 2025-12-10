#!/usr/bin/env python3
"""
Interactive Photo Collection Tool
Collect quality photos for face recognition training
"""

import cv2
import os
import sys
from pathlib import Path
import face_recognition
import time

class PhotoCollector:
    """Interactive photo collector with quality checks"""
    
    def __init__(self):
        self.cap = None
        self.window_name = "Photo Collector - Press SPACE to capture"
        
    def check_face_quality(self, frame):
        """
        Check if frame has a good quality face
        Returns: (has_face, message, face_location)
        """
        # Detect faces
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame, model="hog")
        
        if len(face_locations) == 0:
            return False, "No face detected", None
        
        if len(face_locations) > 1:
            return False, "Multiple faces detected", None
        
        # Check face size (should be reasonable)
        top, right, bottom, left = face_locations[0]
        face_width = right - left
        face_height = bottom - top
        frame_height, frame_width = frame.shape[:2]
        
        # Face should be at least 20% of frame width
        min_size = 0.20 * frame_width
        if face_width < min_size:
            return False, "Face too small - move closer", face_locations[0]
        
        # Face shouldn't be more than 80% of frame (too close)
        max_size = 0.80 * frame_width
        if face_width > max_size:
            return False, "Face too large - move back", face_locations[0]
        
        # Check if face is roughly centered
        face_center_x = (left + right) // 2
        frame_center_x = frame_width // 2
        
        if abs(face_center_x - frame_center_x) > frame_width * 0.25:
            return False, "Please center your face", face_locations[0]
        
        # Check brightness
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        face_region = gray[top:bottom, left:right]
        mean_brightness = face_region.mean()
        
        if mean_brightness < 60:
            return False, "Too dark - need more light", face_locations[0]
        if mean_brightness > 200:
            return False, "Too bright - reduce light", face_locations[0]
        
        return True, "GOOD! Press SPACE to capture", face_locations[0]
    
    def draw_guides(self, frame, face_location=None, message="", is_good=False):
        """Draw helpful guides on frame"""
        h, w = frame.shape[:2]
        
        # Draw center circle guide
        center_x, center_y = w // 2, h // 2
        radius = int(w * 0.30)
        
        # Guide circle (green if good, yellow otherwise)
        color = (0, 255, 0) if is_good else (0, 255, 255)
        cv2.circle(frame, (center_x, center_y), radius, color, 2)
        cv2.circle(frame, (center_x, center_y), 5, color, -1)
        
        # Draw face bounding box if detected
        if face_location:
            top, right, bottom, left = face_location
            box_color = (0, 255, 0) if is_good else (0, 165, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), box_color, 2)
        
        # Status message
        msg_color = (0, 255, 0) if is_good else (0, 165, 255)
        
        # Semi-transparent background for text
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, h - 80), (w, h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Message
        cv2.putText(frame, message, (20, h - 45), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, msg_color, 2)
        
        # Instructions
        instructions = "SPACE: Capture | ESC: Cancel | H: Toggle help"
        cv2.putText(frame, instructions, (20, h - 15),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        return frame
    
    def draw_help(self, frame):
        """Draw help overlay"""
        h, w = frame.shape[:2]
        
        # Semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (50, 50), (w - 50, h - 50), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
        
        # Title
        cv2.putText(frame, "PHOTO COLLECTION TIPS", (70, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        
        # Tips
        tips = [
            "1. Center your face in the yellow circle",
            "2. Keep face size medium (not too close/far)",
            "3. Ensure good lighting (not too bright/dark)",
            "4. Look directly at camera",
            "5. Neutral expression for first photos",
            "6. Vary expressions for later photos",
            "7. Try different angles slightly",
            "",
            "Quality checks:",
            "  - Only ONE face in frame",
            "  - Face size: 20-80% of frame width",
            "  - Centered within 25% of frame",
            "  - Brightness: moderate (60-200)",
            "",
            "Press H to close this help"
        ]
        
        y = 130
        for tip in tips:
            color = (255, 255, 255) if not tip.startswith(" ") else (200, 200, 200)
            cv2.putText(frame, tip, (80, y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            y += 25
        
        return frame
    
    def collect_photos(self, person_name, num_photos=7):
        """
        Collect photos for a person with quality checks
        
        Args:
            person_name: Name of the person
            num_photos: Number of photos to collect (default: 7)
        """
        # Create directory
        save_dir = Path("dataset") / person_name
        save_dir.mkdir(parents=True, exist_ok=True)
        
        print("="*60)
        print(f"  PHOTO COLLECTION: {person_name}")
        print("="*60)
        print(f"Target: {num_photos} photos")
        print(f"Save to: {save_dir}")
        print()
        print("Instructions:")
        print("  - Center your face in the guide circle")
        print("  - Wait for 'GOOD!' message")
        print("  - Press SPACE to capture")
        print("  - Press H for detailed help")
        print("  - Press ESC to cancel")
        print()
        
        # Open webcam
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            print("✗ Cannot open webcam!")
            return False
        
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 800, 600)
        
        count = 0
        show_help = False
        last_capture_time = 0
        capture_cooldown = 1.0  # Seconds between captures
        
        print("Camera ready! Press H for help")
        print()
        
        try:
            while count < num_photos:
                ret, frame = self.cap.read()
                if not ret:
                    print("✗ Failed to read frame")
                    break
                
                # Mirror for natural view
                frame = cv2.flip(frame, 1)
                
                # Check face quality
                is_good, message, face_loc = self.check_face_quality(frame)
                
                # Draw guides
                display_frame = self.draw_guides(frame, face_loc, 
                                                f"Photo {count+1}/{num_photos} - {message}", 
                                                is_good)
                
                # Show help overlay if requested
                if show_help:
                    display_frame = self.draw_help(display_frame)
                
                cv2.imshow(self.window_name, display_frame)
                
                # Handle keyboard
                key = cv2.waitKey(1) & 0xFF
                
                if key == 27:  # ESC
                    print("\n✗ Collection cancelled")
                    break
                
                elif key == ord('h') or key == ord('H'):
                    show_help = not show_help
                
                elif key == ord(' '):  # SPACE
                    current_time = time.time()
                    
                    # Check cooldown
                    if current_time - last_capture_time < capture_cooldown:
                        print(f"⚠️ Wait {capture_cooldown:.1f}s between captures")
                        continue
                    
                    if not is_good:
                        print(f"⚠️ Quality check failed: {message}")
                        continue
                    
                    # Save photo
                    photo_path = save_dir / f"{person_name}_{count+1:02d}.jpg"
                    cv2.imwrite(str(photo_path), frame)
                    print(f"✓ [{count+1}/{num_photos}] Saved: {photo_path.name}")
                    
                    count += 1
                    last_capture_time = current_time
                    
                    # Give feedback
                    if count < num_photos:
                        if count == 1:
                            print("   Tip: Try a slight smile for next photo")
                        elif count == 3:
                            print("   Tip: Turn head slightly for next photo")
                        elif count == 5:
                            print("   Tip: Different lighting angle if possible")
        
        except KeyboardInterrupt:
            print("\n✗ Interrupted by user")
        
        finally:
            self.cap.release()
            cv2.destroyAllWindows()
        
        print()
        if count == num_photos:
            print("="*60)
            print(f"✓ SUCCESS! Collected {count} photos for {person_name}")
            print(f"  Location: {save_dir}")
            print()
            print("Next steps:")
            print("  1. Review photos in dataset folder")
            print("  2. Run: python src/build_encodings.py")
            print("  3. Test recognition with new data")
            print("="*60)
            return True
        else:
            print(f"⚠️ Only collected {count}/{num_photos} photos")
            return False

def main():
    """Main function"""
    print("="*60)
    print("  FACE RECOGNITION - PHOTO COLLECTOR")
    print("="*60)
    print()
    
    # Get person name
    while True:
        person_name = input("Enter person name (or 'quit' to exit): ").strip()
        
        if person_name.lower() == 'quit':
            print("Goodbye!")
            return
        
        if not person_name:
            print("⚠️ Name cannot be empty!")
            continue
        
        # Replace spaces with underscores
        person_name = person_name.replace(" ", "_")
        
        # Check if already exists
        save_dir = Path("dataset") / person_name
        if save_dir.exists():
            print(f"⚠️ Folder already exists: {save_dir}")
            response = input("Continue anyway? (yes/no): ").strip().lower()
            if response != 'yes':
                continue
        
        # Ask number of photos
        while True:
            try:
                num_photos = input("Number of photos to collect (default: 7): ").strip()
                if not num_photos:
                    num_photos = 7
                else:
                    num_photos = int(num_photos)
                
                if num_photos < 1 or num_photos > 20:
                    print("⚠️ Please enter a number between 1 and 20")
                    continue
                
                break
            except ValueError:
                print("⚠️ Please enter a valid number")
        
        print()
        
        # Collect photos
        collector = PhotoCollector()
        success = collector.collect_photos(person_name, num_photos)
        
        print()
        
        # Ask to continue
        response = input("Collect photos for another person? (yes/no): ").strip().lower()
        if response != 'yes':
            break
    
    print()
    print("="*60)
    print("  Photo collection completed!")
    print()
    print("  Don't forget to rebuild encodings:")
    print("  python src/build_encodings.py")
    print("="*60)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
