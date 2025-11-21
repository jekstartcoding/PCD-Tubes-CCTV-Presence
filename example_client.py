"""
Simple example for using Face Recognition API
"""
import cv2
import requests
import json
import argparse
import sys


# Global variable for camera index
CAMERA_INDEX = 0

# RTSP/CCTV Configuration
RTSP_CONFIG = {
    "user": "admin",
    "password": "Rafli2025",
    "ip": "192.168.137.73",
    "port": "8554",
    "channel": "101"
}


def detect_available_cameras(max_cameras=10):
    """
    Detect available cameras
    
    Args:
        max_cameras: Maximum number of cameras to check
        
    Returns:
        List of available camera indices
    """
    available = []
    print("\n🔍 Detecting available cameras...")
    
    for i in range(max_cameras):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                available.append(i)
                # Get camera info if available
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                print(f"  ✅ Camera {i}: {width}x{height}")
            cap.release()
    
    if not available:
        print("  ❌ No cameras detected")
    
    return available


def select_camera():
    """
    Interactive camera selection
    
    Returns:
        Selected camera index or None if cancelled
    """
    global CAMERA_INDEX
    
    available = detect_available_cameras()
    
    if not available:
        print("\n❌ No cameras available!")
        return None
    
    if len(available) == 1:
        print(f"\n✅ Using camera {available[0]} (only one available)")
        return available[0]
    
    print(f"\n📷 Available cameras: {available}")
    print(f"Current camera: {CAMERA_INDEX}")
    
    while True:
        try:
            choice = input(f"Select camera index ({', '.join(map(str, available))}): ").strip()
            
            if not choice:  # Empty input, keep current
                return CAMERA_INDEX
            
            index = int(choice)
            if index in available:
                return index
            else:
                print(f"❌ Invalid choice. Available: {available}")
        except ValueError:
            print("❌ Please enter a valid number")
        except KeyboardInterrupt:
            print("\n❌ Cancelled")
            return None


def test_camera(camera_index):
    """
    Test camera with preview
    
    Args:
        camera_index: Camera index to test
    """
    print(f"\n📷 Testing camera {camera_index}...")
    print("Press ESC to close preview")
    
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"❌ Cannot open camera {camera_index}")
        return
    
    print("✅ Camera opened successfully")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame")
            break
        
        # Add text overlay
        cv2.putText(frame, f"Camera {camera_index} - Press ESC to close", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow(f'Camera {camera_index} Test', frame)
        
        if cv2.waitKey(1) == 27:  # ESC
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Camera test completed")


def register_face_from_webcam(name: str, api_url: str = "http://localhost:8000", camera_index: int = None):
    """
    Capture face from webcam and register
    
    Args:
        name: Person's name
        api_url: API base URL
        camera_index: Camera index (uses global CAMERA_INDEX if None)
    """
    if camera_index is None:
        camera_index = CAMERA_INDEX
    
    print(f"\n📷 Capturing face for: {name} (Camera {camera_index})")
    print("Press SPACE to capture, ESC to cancel")
    
    # Open webcam
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"❌ Cannot open camera {camera_index}")
        return
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame")
            break
        
        # Display
        cv2.putText(frame, "Press SPACE to capture", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow('Capture Face', frame)
        
        key = cv2.waitKey(1)
        
        if key == 27:  # ESC
            print("❌ Cancelled")
            break
        elif key == 32:  # SPACE
            # Save temporary image
            temp_path = "temp_capture.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Send to API
            print("📤 Sending to API...")
            with open(temp_path, "rb") as f:
                files = {"file": f}
                data = {"name": name}
                response = requests.post(f"{api_url}/api/register", files=files, data=data)
            
            result = response.json()
            
            if result.get("status") == "success":
                print(f"✅ Successfully registered: {name}")
                print(f"   ID: {result.get('id')}")
            else:
                print(f"❌ Registration failed: {result.get('message')}")
            
            break
    
    cap.release()
    cv2.destroyAllWindows()


def recognize_face_from_webcam(api_url: str = "http://localhost:8000", camera_index: int = None):
    """
    Recognize face from webcam in real-time
    
    Args:
        api_url: API base URL
        camera_index: Camera index (uses global CAMERA_INDEX if None)
    """
    if camera_index is None:
        camera_index = CAMERA_INDEX
    
    print(f"\n🔍 Starting face recognition... (Camera {camera_index})")
    print("Press SPACE to recognize, ESC to quit")
    
    # Open webcam
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"❌ Cannot open camera {camera_index}")
        return
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame")
            break
        
        # Display
        cv2.putText(frame, "Press SPACE to recognize", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow('Face Recognition', frame)
        
        key = cv2.waitKey(1)
        
        if key == 27:  # ESC
            print("👋 Exiting...")
            break
        elif key == 32:  # SPACE
            # Save temporary image
            temp_path = "temp_recognize.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Send to API
            print("📤 Recognizing...")
            with open(temp_path, "rb") as f:
                files = {"file": f}
                response = requests.post(f"{api_url}/api/recognize", files=files)
            
            result = response.json()
            
            status = result.get("status")
            if status == "recognized":
                name = result.get("name")
                score = result.get("score", 0)
                print(f"✅ Recognized: {name} (confidence: {score:.2f})")
            elif status == "unknown":
                print("❓ Unknown person")
            else:
                print(f"❌ Error: {result.get('message')}")
    
    cap.release()
    cv2.destroyAllWindows()


def recognize_from_image(image_path: str, api_url: str = "http://localhost:8000"):
    """
    Recognize face from image file
    
    Args:
        image_path: Path to image file
        api_url: API base URL
    """
    print(f"\n🔍 Recognizing face in: {image_path}")
    
    # Read and display image
    image = cv2.imread(image_path)
    if image is None:
        print("❌ Failed to read image")
        return
    
    # Send to API
    with open(image_path, "rb") as f:
        files = {"file": f}
        response = requests.post(f"{api_url}/api/recognize", files=files)
    
    result = response.json()
    
    # Draw result on image
    if result.get("status") == "recognized":
        name = result.get("name")
        score = result.get("score", 0)
        bbox = result.get("bbox", [])
        
        if bbox:
            x1, y1, x2, y2 = bbox
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(image, f"{name} ({score:.2f})", (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        
        print(f"✅ Recognized: {name} (confidence: {score:.2f})")
    else:
        print(f"❓ Unknown person or error")
    
    # Display
    cv2.imshow('Recognition Result', image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def list_registered_faces(api_url: str = "http://localhost:8000"):
    """
    List all registered faces
    
    Args:
        api_url: API base URL
    """
    print("\n📋 Registered Faces:")
    
    response = requests.get(f"{api_url}/api/faces")
    result = response.json()
    
    if result.get("status") == "success":
        faces = result.get("faces", [])
        print(f"Total: {len(faces)} face(s)")
        
        for i, face in enumerate(faces, 1):
            print(f"{i}. {face['name']} (ID: {face['id']})")
    else:
        print("❌ Failed to get faces")


def get_rtsp_url():
    """
    Generate RTSP URL from configuration
    
    Returns:
        RTSP URL string
    """
    return f"rtsp://{RTSP_CONFIG['user']}:{RTSP_CONFIG['password']}@{RTSP_CONFIG['ip']}:{RTSP_CONFIG['port']}/Streaming/Channels/{RTSP_CONFIG['channel']}"


def configure_rtsp():
    """
    Interactive RTSP configuration
    """
    global RTSP_CONFIG
    
    print("\n" + "=" * 60)
    print("⚙️  RTSP/CCTV Configuration")
    print("=" * 60)
    print("\nCurrent configuration:")
    print(f"  User: {RTSP_CONFIG['user']}")
    print(f"  Password: {'*' * len(RTSP_CONFIG['password'])}")
    print(f"  IP: {RTSP_CONFIG['ip']}")
    print(f"  Port: {RTSP_CONFIG['port']}")
    print(f"  Channel: {RTSP_CONFIG['channel']}")
    print(f"\n  URL: rtsp://{RTSP_CONFIG['user']}:***@{RTSP_CONFIG['ip']}:{RTSP_CONFIG['port']}/Streaming/Channels/{RTSP_CONFIG['channel']}")
    
    print("\n" + "-" * 60)
    print("Press ENTER to keep current value")
    print("-" * 60)
    
    user = input(f"Username [{RTSP_CONFIG['user']}]: ").strip()
    if user:
        RTSP_CONFIG['user'] = user
    
    password = input(f"Password: ").strip()
    if password:
        RTSP_CONFIG['password'] = password
    
    ip = input(f"IP Address [{RTSP_CONFIG['ip']}]: ").strip()
    if ip:
        RTSP_CONFIG['ip'] = ip
    
    port = input(f"Port [{RTSP_CONFIG['port']}]: ").strip()
    if port:
        RTSP_CONFIG['port'] = port
    
    channel = input(f"Channel [{RTSP_CONFIG['channel']}]: ").strip()
    if channel:
        RTSP_CONFIG['channel'] = channel
    
    print("\n✅ Configuration updated!")
    print(f"RTSP URL: {get_rtsp_url()}")


def test_rtsp_connection():
    """
    Test RTSP connection
    """
    rtsp_url = get_rtsp_url()
    
    print(f"\n📡 Testing RTSP connection...")
    print(f"URL: {rtsp_url}")
    print("This may take a few seconds...")
    
    cap = cv2.VideoCapture(rtsp_url)
    
    if not cap.isOpened():
        print("\n❌ Failed to connect to CCTV!")
        print("\nTroubleshooting:")
        print("  1. Check ONVIF password is correct")
        print("  2. Verify IP address is correct")
        print("  3. Make sure firewall allows connection")
        print("  4. Check if CCTV is powered on and connected")
        print("  5. Try pinging the IP: ping", RTSP_CONFIG['ip'])
        return False
    
    ret, frame = cap.read()
    
    if not ret:
        print("\n❌ Connected but cannot read frames!")
        print("Check RTSP channel configuration")
        cap.release()
        return False
    
    # Get stream info
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    print(f"\n✅ Successfully connected to CCTV!")
    print(f"Resolution: {width}x{height}")
    print(f"FPS: {fps if fps > 0 else 'Unknown'}")
    print("\nShowing preview... Press ESC to close")
    
    # Show preview
    window_name = 'CCTV Preview - Press ESC to close'
    
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            print("\n⚠️  Stream interrupted")
            break
        
        # Add overlay
        frame_count += 1
        cv2.putText(frame, f"CCTV Stream - {width}x{height}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Frame: {frame_count}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(frame, "Press ESC to close", (10, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        cv2.imshow(window_name, frame)
        
        if cv2.waitKey(1) == 27:  # ESC
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Test completed")
    return True


def register_face_from_cctv(name: str, api_url: str = "http://localhost:8000"):
    """
    Capture face from CCTV and register
    
    Args:
        name: Person's name
        api_url: API base URL
    """
    rtsp_url = get_rtsp_url()
    
    print(f"\n📷 Capturing face for: {name} (CCTV Stream)")
    print(f"Connecting to: {rtsp_url}")
    print("Press SPACE to capture, ESC to cancel")
    
    # Open RTSP stream
    cap = cv2.VideoCapture(rtsp_url)
    
    if not cap.isOpened():
        print(f"❌ Cannot connect to CCTV")
        print("Run 'Configure RTSP' first to set up connection")
        return
    
    print("✅ Connected to CCTV")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame (stream interrupted)")
            break
        
        # Display
        cv2.putText(frame, "Press SPACE to capture", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Registering: {name}", (10, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow('Capture Face from CCTV', frame)
        
        key = cv2.waitKey(1)
        
        if key == 27:  # ESC
            print("❌ Cancelled")
            break
        elif key == 32:  # SPACE
            # Save temporary image
            temp_path = "temp_cctv_capture.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Send to API
            print("📤 Sending to API...")
            with open(temp_path, "rb") as f:
                files = {"file": f}
                data = {"name": name}
                response = requests.post(f"{api_url}/api/register", files=files, data=data)
            
            result = response.json()
            
            if result.get("status") == "success":
                print(f"✅ Successfully registered: {name}")
                print(f"   ID: {result.get('id')}")
            else:
                print(f"❌ Registration failed: {result.get('message')}")
            
            break
    
    cap.release()
    cv2.destroyAllWindows()


def recognize_face_from_cctv(api_url: str = "http://localhost:8000", continuous: bool = False):
    """
    Recognize face from CCTV stream
    
    Args:
        api_url: API base URL
        continuous: If True, recognize continuously; if False, press SPACE to recognize
    """
    rtsp_url = get_rtsp_url()
    
    print(f"\n🔍 Starting face recognition from CCTV...")
    print(f"Connecting to: {rtsp_url}")
    
    if continuous:
        print("Mode: CONTINUOUS (auto-recognize every 2 seconds)")
        print("Press ESC to quit")
    else:
        print("Mode: MANUAL (press SPACE to recognize)")
        print("Press ESC to quit")
    
    # Open RTSP stream
    cap = cv2.VideoCapture(rtsp_url)
    
    if not cap.isOpened():
        print(f"❌ Cannot connect to CCTV")
        print("Run 'Configure RTSP' first to set up connection")
        return
    
    print("✅ Connected to CCTV")
    
    frame_count = 0
    last_recognition_frame = 0
    recognition_interval = 60  # frames (approx 2 seconds at 30fps)
    last_result = None
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame (stream interrupted)")
            break
        
        frame_count += 1
        
        # Display
        display_frame = frame.copy()
        
        if continuous:
            cv2.putText(display_frame, "CONTINUOUS MODE", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        else:
            cv2.putText(display_frame, "Press SPACE to recognize", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Show last result
        if last_result:
            status = last_result.get("status")
            if status == "recognized":
                name = last_result.get("name")
                score = last_result.get("score", 0)
                color = (0, 255, 0)
                text = f"Recognized: {name} ({score:.2f})"
            else:
                color = (0, 0, 255)
                text = "Unknown person"
            
            cv2.putText(display_frame, text, (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        cv2.imshow('CCTV Face Recognition', display_frame)
        
        key = cv2.waitKey(1)
        
        if key == 27:  # ESC
            print("👋 Exiting...")
            break
        
        # Manual recognition (SPACE) or continuous recognition
        should_recognize = False
        
        if key == 32:  # SPACE (manual)
            should_recognize = True
        elif continuous and (frame_count - last_recognition_frame) >= recognition_interval:
            should_recognize = True
        
        if should_recognize:
            # Save temporary image
            temp_path = "temp_cctv_recognize.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Send to API
            print("📤 Recognizing...")
            try:
                with open(temp_path, "rb") as f:
                    files = {"file": f}
                    response = requests.post(f"{api_url}/api/recognize", files=files)
                
                result = response.json()
                last_result = result
                last_recognition_frame = frame_count
                
                status = result.get("status")
                if status == "recognized":
                    name = result.get("name")
                    score = result.get("score", 0)
                    print(f"✅ Recognized: {name} (confidence: {score:.2f})")
                elif status == "unknown":
                    print("❓ Unknown person")
                else:
                    print(f"❌ Error: {result.get('message')}")
            except Exception as e:
                print(f"❌ Error during recognition: {e}")
    
    cap.release()
    cv2.destroyAllWindows()


def main():
    """Main menu"""
    global CAMERA_INDEX
    api_url = "http://localhost:8000"
    
    while True:
        print("\n" + "=" * 50)
        print("🎭 Face Recognition System")
        print("=" * 50)
        print(f"Current camera: {CAMERA_INDEX}")
        print("=" * 50)
        print("Webcam Options:")
        print("  1. Register face from webcam")
        print("  2. Recognize face from webcam")
        print("  3. Recognize face from image")
        print("\nCCTV/RTSP Options:")
        print("  4. Configure RTSP/CCTV")
        print("  5. Test RTSP connection")
        print("  6. Register face from CCTV")
        print("  7. Recognize face from CCTV (Manual)")
        print("  8. 🎥 CONTINUOUS MONITORING (Auto + Logging)")
        print("\nManagement:")
        print("  9. List registered faces")
        print("  10. View monitoring logs")
        print("  11. Change camera")
        print("  12. Test camera")
        print("  13. Exit")
        print("=" * 50)
        print("  13. Exit")
        print("=" * 50)
        
        choice = input("Choose option (1-13): ").strip()
        
        if choice == "1":
            name = input("Enter name: ").strip()
            if name:
                register_face_from_webcam(name, api_url)
        
        elif choice == "2":
            recognize_face_from_webcam(api_url)
        
        elif choice == "3":
            image_path = input("Enter image path: ").strip()
            if image_path:
                recognize_from_image(image_path, api_url)
        
        elif choice == "4":
            configure_rtsp()
        
        elif choice == "5":
            test_rtsp_connection()
        
        elif choice == "6":
            name = input("Enter name: ").strip()
            if name:
                register_face_from_cctv(name, api_url)
        
        elif choice == "7":
            recognize_face_from_cctv(api_url, continuous=False)
        
        elif choice == "8":
            print("\n" + "=" * 60)
            print("🎥 CONTINUOUS MONITORING WITH AUTO-LOGGING")
            print("=" * 60)
            print("\nThis will:")
            print("  ✅ Auto-detect faces every N seconds")
            print("  ✅ Log all detections with timestamp")
            print("  ✅ Save logs to JSON and CSV files")
            print("  ✅ Show summary when stopped")
            print("\nYou need to run this as a separate script:")
            print("  python cctv_monitor.py")
            print("\nOptions:")
            print("  --interval 3.0    : Recognition interval in seconds")
            print("  --no-video        : Run without display (headless)")
            print("  --save-video      : Save annotated video")
            print("\nExample:")
            print("  python cctv_monitor.py --interval 2.0 --save-video")
            print("\nTo view logs:")
            print("  python view_logs.py")
            print("=" * 60)
            
            run_now = input("\nRun continuous monitoring now? (y/n): ").strip().lower()
            if run_now == 'y':
                import subprocess
                try:
                    # Pass the current camera index to the monitoring script
                    subprocess.run(["python", "cctv_monitor.py", "--camera", str(CAMERA_INDEX)])
                except KeyboardInterrupt:
                    print("\n\nMonitoring stopped")
        
        elif choice == "9":
            list_registered_faces(api_url)
        
        elif choice == "10":
            print("\n📊 Viewing monitoring logs...")
            import subprocess
            try:
                subprocess.run(["python", "view_logs.py"])
            except Exception as e:
                print(f"Error: {e}")
                print("You can manually run: python view_logs.py")
        
        elif choice == "11":
            selected = select_camera()
            if selected is not None:
                CAMERA_INDEX = selected
                print(f"✅ Camera changed to: {CAMERA_INDEX}")
        
        elif choice == "12":
            test_camera(CAMERA_INDEX)
        
        elif choice == "13":
            print("\n👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid option")


if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Face Recognition Client')
    parser.add_argument('--camera', type=int, default=0, 
                       help='Camera index (default: 0)')
    parser.add_argument('--detect', action='store_true',
                       help='Detect available cameras and exit')
    parser.add_argument('--test', type=int, metavar='INDEX',
                       help='Test specific camera and exit')
    args = parser.parse_args()
    
    print("🚀 Face Recognition Client")
    
    # Handle camera detection
    if args.detect:
        detect_available_cameras()
        sys.exit(0)
    
    # Handle camera test
    if args.test is not None:
        test_camera(args.test)
        sys.exit(0)
    
    # Set camera index from argument
    CAMERA_INDEX = args.camera
    print(f"Using camera index: {CAMERA_INDEX}")
    
    print("Make sure API server is running at http://localhost:8000")
    
    # Test connection
    try:
        response = requests.get("http://localhost:8000/api/health", timeout=2)
        if response.status_code == 200:
            print("✅ Connected to API server")
            main()
        else:
            print("❌ API server not responding correctly")
    except:
        print("❌ Cannot connect to API server")
        print("Please start the server first: python app/main.py")
