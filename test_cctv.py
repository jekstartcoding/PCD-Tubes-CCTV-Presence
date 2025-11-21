"""
Test CCTV/RTSP Connection
Based on your friend's script for Bardi/Tuya CCTV
"""
import cv2
import sys
import time

# Try to import from config file, fallback to manual config
try:
    from rtsp_config import get_rtsp_url, USER, PASSWORD, IP, PORT, CHANNEL
    print("✅ Using configuration from rtsp_config.py")
except ImportError:
    print("⚠️  rtsp_config.py not found, using default configuration")
    USER = "admin"
    PASSWORD = "Rafli2025"
    IP = "192.168.137.73"
    PORT = "8554"
    CHANNEL = "101"
    
    def get_rtsp_url():
        return f"rtsp://{USER}:{PASSWORD}@{IP}:{PORT}/Streaming/Channels/{CHANNEL}"


def test_cctv_connection():
    """
    Test CCTV connection with detailed diagnostics
    """
    print("=" * 70)
    print("🎥 CCTV/RTSP Connection Test")
    print("=" * 70)
    
    # Show configuration (hide password)
    print("\n📋 Configuration:")
    print(f"   User: {USER}")
    print(f"   Password: {'*' * len(PASSWORD)}")
    print(f"   IP: {IP}")
    print(f"   Port: {PORT}")
    print(f"   Channel: {CHANNEL}")
    
    rtsp_url = get_rtsp_url()
    print(f"\n🔗 RTSP URL: rtsp://{USER}:***@{IP}:{PORT}/Streaming/Channels/{CHANNEL}")
    print("\n" + "=" * 70)
    
    # Test 1: Ping test
    print("\n[1/3] Testing network connectivity...")
    print(f"      Pinging {IP}...")
    
    import subprocess
    try:
        # Windows ping command
        result = subprocess.run(
            ['ping', '-n', '2', IP],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("      ✅ Network is reachable")
        else:
            print("      ❌ Cannot reach IP address")
            print("      Check if CCTV is powered on and connected to network")
            return False
    except Exception as e:
        print(f"      ⚠️  Ping test skipped: {e}")
    
    # Test 2: RTSP Connection
    print("\n[2/3] Connecting to RTSP stream...")
    print("      This may take 5-10 seconds...")
    
    cap = cv2.VideoCapture(rtsp_url)
    
    if not cap.isOpened():
        print("\n      ❌ FAILED TO CONNECT!")
        print("\n      Troubleshooting checklist:")
        print("      1. ✓ ONVIF password correct? (set in CCTV settings)")
        print("      2. ✓ Firewall disabled or allows connection?")
        print("      3. ✓ CCTV IP address correct? (check CCTV screen or router)")
        print("      4. ✓ Port 8554 correct? (check CCTV RTSP settings)")
        print("      5. ✓ CCTV ONVIF/RTSP enabled? (check CCTV settings)")
        print("\n      To fix:")
        print("      - Edit rtsp_config.py with correct credentials")
        print("      - Or run: python example_client.py → Option 7 (Configure RTSP)")
        return False
    
    print("      ✅ RTSP connection established!")
    
    # Test 3: Frame Reading
    print("\n[3/3] Testing video stream...")
    
    ret, frame = cap.read()
    
    if not ret:
        print("      ❌ Connected but cannot read frames!")
        print("      Check RTSP channel configuration (current: {})".format(CHANNEL))
        cap.release()
        return False
    
    # Get stream properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"      ✅ Video stream working!")
    print(f"\n📊 Stream Information:")
    print(f"   Resolution: {width} x {height}")
    print(f"   FPS: {fps if fps > 0 else 'Unknown (will detect)'}")
    
    # Calculate actual FPS
    print("\n🔄 Measuring actual FPS...")
    start_time = time.time()
    frame_count = 0
    test_duration = 3  # seconds
    
    while time.time() - start_time < test_duration:
        ret, frame = cap.read()
        if ret:
            frame_count += 1
        else:
            print("   ⚠️  Frame drop detected")
    
    actual_fps = frame_count / test_duration
    print(f"   Actual FPS: {actual_fps:.2f}")
    
    # Test latency
    print("\n⏱️  Testing latency...")
    latencies = []
    for _ in range(5):
        start = time.time()
        ret, frame = cap.read()
        if ret:
            latency = (time.time() - start) * 1000  # ms
            latencies.append(latency)
    
    if latencies:
        avg_latency = sum(latencies) / len(latencies)
        print(f"   Average latency: {avg_latency:.2f} ms")
    
    # Show live preview
    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED!")
    print("=" * 70)
    print("\n🎬 Showing live preview...")
    print("   Press 'q' to quit")
    print("   Press 's' to save a snapshot")
    print("=" * 70)
    
    snapshot_count = 0
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("\n⚠️  Stream interrupted!")
            break
        
        # Add overlay information
        cv2.putText(frame, f"CCTV Stream - {width}x{height}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, f"FPS: {actual_fps:.1f}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(frame, "Press 'q' to quit, 's' to snapshot", (10, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Optional: resize if too large
        display_frame = frame
        if width > 1280:
            scale = 1280 / width
            new_width = 1280
            new_height = int(height * scale)
            display_frame = cv2.resize(frame, (new_width, new_height))
        
        cv2.imshow('CCTV Test - Bardi/Tuya', display_frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            print("\n👋 Exiting...")
            break
        elif key == ord('s'):
            snapshot_count += 1
            filename = f"cctv_snapshot_{snapshot_count}.jpg"
            cv2.imwrite(filename, frame)
            print(f"📸 Snapshot saved: {filename}")
    
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n✅ Test completed successfully!")
    print("   Your CCTV is ready to use with the face recognition system.")
    print("\n   Next steps:")
    print("   1. Run: python example_client.py")
    print("   2. Choose option 9 or 10 to use CCTV features")
    
    return True


if __name__ == "__main__":
    print("\n")
    
    # Check if custom config requested
    if len(sys.argv) > 1:
        if sys.argv[1] == "--help":
            print("Usage: python test_cctv.py [options]")
            print("\nOptions:")
            print("  --help     Show this help message")
            print("  --config   Edit configuration before testing")
            print("\nConfiguration:")
            print("  Edit rtsp_config.py to change CCTV settings")
            sys.exit(0)
        elif sys.argv[1] == "--config":
            print("Edit rtsp_config.py to configure CCTV settings:")
            print(f"  - USER: {USER}")
            print(f"  - PASSWORD: {PASSWORD}")
            print(f"  - IP: {IP}")
            print(f"  - PORT: {PORT}")
            print(f"  - CHANNEL: {CHANNEL}")
            print("\nAfter editing, run: python test_cctv.py")
            sys.exit(0)
    
    try:
        success = test_cctv_connection()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
