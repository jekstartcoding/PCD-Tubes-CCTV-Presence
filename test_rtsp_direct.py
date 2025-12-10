"""
Direct RTSP Connection Test Script
Tests RTSP connection without Flask to diagnose connection issues
"""

import cv2
import sys

def test_rtsp_connection():
    """Test RTSP connection with multiple methods"""
    
    # RTSP URL
    rtsp_url = "rtsp://admin:admin@192.168.137.100:8554/Streaming/Channels/101"
    
    print("=" * 60)
    print("RTSP Connection Diagnostic Tool")
    print("=" * 60)
    print(f"RTSP URL: {rtsp_url}")
    print(f"OpenCV Version: {cv2.__version__}")
    print()
    
    # Test 1: Check OpenCV build information
    print("Step 1: Checking OpenCV Build Information")
    print("-" * 60)
    build_info = cv2.getBuildInformation()
    
    # Look for FFmpeg support
    if "FFmpeg" in build_info:
        print("[OK] OpenCV compiled with FFmpeg support")
    else:
        print("[WARN] OpenCV may not have FFmpeg support")
    
    # Look for GStreamer support
    if "GStreamer" in build_info:
        print("[OK] OpenCV compiled with GStreamer support")
    else:
        print("[WARN] OpenCV may not have GStreamer support")
    print()
    
    # Test 2: Try different backends
    print("Step 2: Testing Different Backends")
    print("-" * 60)
    
    backends = [
        (cv2.CAP_FFMPEG, "FFmpeg (Recommended for RTSP)"),
        (cv2.CAP_DSHOW, "DirectShow (Windows)"),
        (cv2.CAP_MSMF, "Media Foundation (Windows)"),
        (cv2.CAP_ANY, "Auto-detect")
    ]
    
    successful_backend = None
    
    for backend, backend_name in backends:
        print(f"\nTesting: {backend_name}")
        try:
            cap = cv2.VideoCapture(rtsp_url, backend)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            # Note: CAP_PROP_TIMEOUT may not be available in all OpenCV versions
            
            if cap.isOpened():
                print(f"  [OK] Stream opened successfully")
                
                # Try to read a frame
                print("  [INFO] Attempting to read frame...")
                ret, frame = cap.read()
                
                if ret and frame is not None:
                    print(f"  [OK] Frame read successful!")
                    print(f"  [INFO] Frame size: {frame.shape[1]}x{frame.shape[0]}")
                    print(f"  [INFO] Frame channels: {frame.shape[2]}")
                    successful_backend = (backend, backend_name)
                    
                    # Save test frame
                    cv2.imwrite('test_rtsp_frame.jpg', frame)
                    print("  [OK] Test frame saved as 'test_rtsp_frame.jpg'")
                else:
                    print(f"  [FAIL] Failed to read frame")
                
                cap.release()
            else:
                print(f"  [FAIL] Failed to open stream")
                cap.release()
        except Exception as e:
            print(f"  [ERROR] {str(e)}")
    
    print()
    print("=" * 60)
    print("Diagnostic Summary")
    print("=" * 60)
    
    if successful_backend:
        print(f"[SUCCESS] RTSP connection works with: {successful_backend[1]}")
        print(f"[INFO] Use backend code: {successful_backend[0]}")
        print("[INFO] The Flask app should work now. Restart it if needed.")
    else:
        print("[FAILED] Could not connect to RTSP stream")
        print()
        print("Possible causes:")
        print("1. Camera is offline or unreachable at 192.168.137.100")
        print("2. Incorrect username/password (currently: admin/admin)")
        print("3. Firewall blocking RTSP port 8554")
        print("4. RTSP path incorrect (currently: Streaming/Channels/101)")
        print("5. OpenCV not compiled with RTSP/FFmpeg support")
        print()
        print("Troubleshooting steps:")
        print("1. Ping the camera: ping 192.168.137.100")
        print("2. Try accessing camera web interface in browser")
        print("3. Check camera RTSP settings and verify the URL")
        print("4. Test with VLC: Open Network Stream with the RTSP URL")
        print("5. Install opencv-python or opencv-contrib-python:")
        print("   pip uninstall opencv-python")
        print("   pip install opencv-contrib-python")

if __name__ == "__main__":
    test_rtsp_connection()
