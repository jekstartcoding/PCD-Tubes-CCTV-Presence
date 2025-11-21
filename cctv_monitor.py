"""
Continuous Monitoring dengan Auto Face Recognition
Support: Webcam dan CCTV/RTSP
Sistem akan otomatis mendeteksi dan log semua wajah yang terdeteksi
"""
import cv2
import requests
import json
import time
from datetime import datetime
from collections import defaultdict
import os
import csv

# Try to import RTSP config
try:
    from rtsp_config import get_rtsp_url
    RTSP_AVAILABLE = True
except ImportError:
    RTSP_AVAILABLE = False
    def get_rtsp_url():
        return "rtsp://admin:Rafli2025@192.168.137.73:8554/Streaming/Channels/101"


class ContinuousMonitor:
    """Continuous Monitoring with automatic face recognition and logging (Webcam or CCTV/RTSP)"""
    
    def __init__(self, source="webcam", camera_index=0, api_url="http://localhost:8000", recognition_interval=3.0):
        """
        Initialize Continuous Monitor
        
        Args:
            source: "webcam" or "rtsp" (default: "webcam")
            camera_index: Camera index for webcam (default: 0)
            api_url: Face recognition API URL
            recognition_interval: Interval between recognitions (seconds)
        """
        self.source = source.lower()
        self.camera_index = camera_index
        self.api_url = api_url
        self.recognition_interval = recognition_interval
        
        if self.source == "rtsp":
            self.rtsp_url = get_rtsp_url()
            self.source_name = f"RTSP ({self.rtsp_url.split('@')[-1] if '@' in self.rtsp_url else 'CCTV'})"
        else:
            self.source_name = f"Webcam {self.camera_index}"
        
        # Logging data structures
        self.detection_log = []  # List of all detections
        self.person_visits = defaultdict(list)  # Per-person visit log
        self.unknown_count = 0
        self.start_time = None
        self.frame_count = 0
        
        # Recognition state
        self.last_recognition_time = 0
        self.last_result = None
        self.current_session = None
        
        # Create logs directory
        os.makedirs("logs", exist_ok=True)
        
        # Generate session ID
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        source_prefix = "rtsp" if self.source == "rtsp" else f"cam{self.camera_index}"
        self.log_file = f"logs/monitor_{source_prefix}_{self.session_id}.json"
        self.csv_file = f"logs/monitor_{source_prefix}_{self.session_id}.csv"
    
    def connect_source(self):
        """Connect to video source (webcam or RTSP)"""
        if self.source == "rtsp":
            print(f"📡 Connecting to CCTV/RTSP: {self.rtsp_url}")
            cap = cv2.VideoCapture(self.rtsp_url)
        else:
            print(f"📷 Opening Webcam {self.camera_index}...")
            cap = cv2.VideoCapture(self.camera_index)
        
        if not cap.isOpened():
            print(f"❌ Failed to connect to {self.source_name}")
            return None
        
        print(f"✅ Connected to {self.source_name}")
        return cap
    
    def test_api_connection(self):
        """Test connection to API server"""
        try:
            response = requests.get(f"{self.api_url}/api/health", timeout=2)
            if response.status_code == 200:
                print("✅ Connected to API server")
                return True
            else:
                print("❌ API server not responding correctly")
                return False
        except Exception as e:
            print(f"❌ Cannot connect to API server: {e}")
            return False
    
    def recognize_face(self, frame):
        """
        Send frame to API for face recognition
        
        Args:
            frame: OpenCV frame
            
        Returns:
            Recognition result dict
        """
        # Save frame temporarily
        temp_path = "temp_monitor_frame.jpg"
        cv2.imwrite(temp_path, frame)
        
        try:
            # Send to API
            with open(temp_path, "rb") as f:
                files = {"file": f}
                response = requests.post(
                    f"{self.api_url}/api/recognize",
                    files=files,
                    timeout=5
                )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"status": "error", "message": "API error"}
        
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def log_detection(self, result, frame_number):
        """
        Log a face detection event
        
        Args:
            result: Recognition result from API
            frame_number: Current frame number
        """
        timestamp = datetime.now()
        
        detection_entry = {
            "timestamp": timestamp.isoformat(),
            "frame": frame_number,
            "status": result.get("status"),
            "name": result.get("name", "unknown"),
            "confidence": result.get("score", 0.0),
            "bbox": result.get("bbox", [])
        }
        
        # Add to detection log
        self.detection_log.append(detection_entry)
        
        # Log per person
        if result.get("status") == "recognized":
            name = result.get("name")
            self.person_visits[name].append({
                "timestamp": timestamp.isoformat(),
                "frame": frame_number,
                "confidence": result.get("score", 0.0)
            })
            
            # Print detection
            score = result.get("score", 0.0)
            print(f"✅ [{timestamp.strftime('%H:%M:%S')}] Detected: {name} (confidence: {score:.2f})")
        
        elif result.get("status") == "unknown":
            self.unknown_count += 1
            print(f"❓ [{timestamp.strftime('%H:%M:%S')}] Unknown person detected")
    
    def save_logs(self):
        """Save logs to JSON and CSV files"""
        # Save JSON log
        log_data = {
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": datetime.now().isoformat(),
            "duration_seconds": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0,
            "total_frames": self.frame_count,
            "total_detections": len(self.detection_log),
            "unique_persons": len(self.person_visits),
            "unknown_detections": self.unknown_count,
            "recognition_interval": self.recognition_interval,
            "detections": self.detection_log,
            "person_summary": {
                name: {
                    "visit_count": len(visits),
                    "first_seen": visits[0]["timestamp"] if visits else None,
                    "last_seen": visits[-1]["timestamp"] if visits else None,
                    "visits": visits
                }
                for name, visits in self.person_visits.items()
            }
        }
        
        with open(self.log_file, 'w') as f:
            json.dump(log_data, f, indent=2)
        
        print(f"\n💾 JSON log saved: {self.log_file}")
        
        # Save CSV log
        with open(self.csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Timestamp', 'Frame', 'Status', 'Name', 'Confidence', 'BBox'])
            
            for detection in self.detection_log:
                writer.writerow([
                    detection['timestamp'],
                    detection['frame'],
                    detection['status'],
                    detection['name'],
                    f"{detection['confidence']:.4f}",
                    str(detection['bbox'])
                ])
        
        print(f"💾 CSV log saved: {self.csv_file}")
    
    def print_summary(self):
        """Print monitoring summary"""
        if not self.start_time:
            return
        
        duration = datetime.now() - self.start_time
        
        print("\n" + "=" * 70)
        print("📊 MONITORING SUMMARY")
        print("=" * 70)
        print(f"Session ID: {self.session_id}")
        print(f"Source: {self.source_name}")
        print(f"Duration: {duration}")
        print(f"Total Frames: {self.frame_count:,}")
        print(f"Total Detections: {len(self.detection_log)}")
        print(f"Unique Persons: {len(self.person_visits)}")
        print(f"Unknown Detections: {self.unknown_count}")
        print()
        
        if self.person_visits:
            print("👥 DETECTED PERSONS:")
            print("-" * 70)
            
            for name, visits in sorted(self.person_visits.items()):
                first_time = datetime.fromisoformat(visits[0]["timestamp"])
                last_time = datetime.fromisoformat(visits[-1]["timestamp"])
                avg_confidence = sum(v["confidence"] for v in visits) / len(visits)
                
                print(f"\n🔹 {name}")
                print(f"   Times detected: {len(visits)}")
                print(f"   Average confidence: {avg_confidence:.2f}")
                print(f"   First seen: {first_time.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"   Last seen: {last_time.strftime('%Y-%m-%d %H:%M:%S')}")
                
                # Show visit timeline
                if len(visits) <= 5:
                    print(f"   Visits:")
                    for visit in visits:
                        visit_time = datetime.fromisoformat(visit["timestamp"])
                        print(f"      - {visit_time.strftime('%H:%M:%S')} (conf: {visit['confidence']:.2f})")
                else:
                    print(f"   First 3 visits:")
                    for visit in visits[:3]:
                        visit_time = datetime.fromisoformat(visit["timestamp"])
                        print(f"      - {visit_time.strftime('%H:%M:%S')} (conf: {visit['confidence']:.2f})")
                    print(f"   ... and {len(visits) - 3} more")
        
        print("\n" + "=" * 70)
        print(f"📁 Logs saved to:")
        print(f"   - {self.log_file}")
        print(f"   - {self.csv_file}")
        print("=" * 70)
    
    def run(self, show_video=True, save_video=False):
        """
        Run continuous monitoring
        
        Args:
            show_video: Show live video window
            save_video: Save video with annotations
        """
        # Test API connection
        if not self.test_api_connection():
            print("Please start API server first: uvicorn app.main:app --reload")
            return
        
        # Connect to video source
        cap = self.connect_source()
        if not cap:
            return
        
        # Video writer for saving
        video_writer = None
        if save_video:
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = 20  # Save at lower FPS
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            source_prefix = "rtsp" if self.source == "rtsp" else f"cam{self.camera_index}"
            video_file = f"logs/monitor_{source_prefix}_{self.session_id}.mp4"
            video_writer = cv2.VideoWriter(video_file, fourcc, fps, (width, height))
            print(f"📹 Recording video to: {video_file}")
        
        self.start_time = datetime.now()
        
        print("\n" + "=" * 70)
        print("🎥 STARTING CONTINUOUS MONITORING")
        print("=" * 70)
        print(f"Source: {self.source_name}")
        print(f"Recognition interval: {self.recognition_interval} seconds")
        print(f"Start time: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        print("Controls:")
        print("  - Press 'q' or ESC to stop monitoring")
        print("  - Press 's' to save current frame")
        print("  - Press 'p' to pause/resume")
        print("=" * 70)
        print()
        
        paused = False
        
        try:
            while True:
                if not paused:
                    ret, frame = cap.read()
                    
                    if not ret:
                        print(f"\n⚠️  Lost connection to {self.source_name}")
                        break
                    
                    self.frame_count += 1
                    current_time = time.time()
                    
                    # Check if should recognize
                    if current_time - self.last_recognition_time >= self.recognition_interval:
                        # Perform recognition
                        result = self.recognize_face(frame)
                        
                        if result.get("status") in ["recognized", "unknown"]:
                            self.log_detection(result, self.frame_count)
                            self.last_result = result
                        
                        self.last_recognition_time = current_time
                    
                    # Annotate frame
                    display_frame = frame.copy()
                    
                    # Add monitoring info
                    cv2.putText(display_frame, "CONTINUOUS MONITORING", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                    
                    # Show last detection
                    if self.last_result:
                        status = self.last_result.get("status")
                        if status == "recognized":
                            name = self.last_result.get("name", "Unknown")
                            score = self.last_result.get("score", 0.0)
                            color = (0, 255, 0)
                            text = f"Last: {name} ({score:.2f})"
                        else:
                            color = (0, 165, 255)
                            text = "Last: Unknown"
                        
                        cv2.putText(display_frame, text, (10, 70),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                    
                    # Show stats
                    cv2.putText(display_frame, f"Detections: {len(self.detection_log)}", (10, 100),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    cv2.putText(display_frame, f"Persons: {len(self.person_visits)}", (10, 130),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    
                    # Show time
                    elapsed = datetime.now() - self.start_time
                    elapsed_str = str(elapsed).split('.')[0]
                    cv2.putText(display_frame, f"Time: {elapsed_str}", (10, 160),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    
                    # Show frame
                    if show_video:
                        window_name = f'Continuous Monitoring - {self.source_name}'
                        cv2.imshow(window_name, display_frame)
                    
                    # Save video
                    if video_writer:
                        video_writer.write(display_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q') or key == 27:  # q or ESC
                    print("\n🛑 Stopping monitoring...")
                    break
                elif key == ord('s'):  # Save frame
                    filename = f"logs/snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                    cv2.imwrite(filename, frame)
                    print(f"📸 Snapshot saved: {filename}")
                elif key == ord('p'):  # Pause/Resume
                    paused = not paused
                    if paused:
                        print("⏸️  Paused")
                    else:
                        print("▶️  Resumed")
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Monitoring interrupted by user")
        
        finally:
            # Cleanup
            cap.release()
            if video_writer:
                video_writer.release()
            if show_video:
                cv2.destroyAllWindows()
            
            # Save logs and show summary
            self.save_logs()
            self.print_summary()


def main():
    """Main function with configuration"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Continuous Monitoring System')
    parser.add_argument('--source', choices=['webcam', 'rtsp'], default='webcam',
                       help='Video source: webcam or rtsp (default: webcam)')
    parser.add_argument('--camera', type=int, default=0,
                       help='Camera index for webcam (default: 0)')
    parser.add_argument('--interval', type=float, default=3.0,
                       help='Recognition interval in seconds (default: 3.0)')
    parser.add_argument('--no-video', action='store_true',
                       help='Run without video display (headless mode)')
    parser.add_argument('--save-video', action='store_true',
                       help='Save annotated video')
    parser.add_argument('--api-url', default='http://localhost:8000',
                       help='API server URL (default: http://localhost:8000)')
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("🎥 CONTINUOUS MONITORING SYSTEM")
    print("=" * 70)
    print(f"Source: {args.source.upper()}")
    if args.source == 'webcam':
        print(f"Camera index: {args.camera}")
    print(f"Recognition interval: {args.interval}s")
    print(f"Video display: {'OFF' if args.no_video else 'ON'}")
    print(f"Video recording: {'ON' if args.save_video else 'OFF'}")
    print(f"API URL: {args.api_url}")
    print("=" * 70)
    print()
    
    # Create monitor
    monitor = ContinuousMonitor(
        source=args.source,
        camera_index=args.camera,
        api_url=args.api_url,
        recognition_interval=args.interval
    )
    
    # Run monitoring
    monitor.run(
        show_video=not args.no_video,
        save_video=args.save_video
    )


if __name__ == "__main__":
    main()
