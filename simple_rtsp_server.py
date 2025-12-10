"""
Simple RTSP to Web Streaming - Proof of Concept
Minimal Flask app untuk test RTSP streaming tanpa kompleksitas lain
"""

from flask import Flask, Response
import cv2
import threading
import time

app = Flask(__name__)

# HTML template inline (no need for templates folder)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Simple RTSP Viewer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 30px;
            max-width: 1200px;
            width: 100%;
        }

        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 10px;
            font-size: 2.5em;
        }

        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 1.1em;
        }

        .video-container {
            position: relative;
            width: 100%;
            background: #000;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        #videoStream {
            width: 100%;
            height: auto;
            display: block;
        }

        .status-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-top: 20px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 10px;
        }

        .status-item {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .status-indicator {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #28a745;
            animation: pulse 2s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        .status-indicator.offline {
            background: #dc3545;
            animation: none;
        }

        .info-text {
            color: #666;
            font-size: 0.9em;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }

        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
        }

        .stat-value {
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
        }

        .stat-label {
            font-size: 0.9em;
            opacity: 0.9;
        }

        .controls {
            display: flex;
            gap: 10px;
            justify-content: center;
            margin-top: 20px;
        }

        button {
            padding: 12px 30px;
            border: none;
            border-radius: 8px;
            font-size: 1em;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: 600;
        }

        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎥 Simple RTSP Viewer</h1>
        <p class="subtitle">Minimal RTSP streaming test - Backend captures 200+ frames!</p>

        <div class="video-container">
            <img id="videoStream" src="/video_feed" alt="RTSP Stream">
        </div>

        <div class="status-bar">
            <div class="status-item">
                <div class="status-indicator" id="statusIndicator"></div>
                <span class="info-text">Stream Active</span>
            </div>
            <div class="info-text">
                Backend: Capturing frames successfully
            </div>
        </div>

        <div class="stats">
            <div class="stat-card">
                <div class="stat-value" id="fps">--</div>
                <div class="stat-label">FPS</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="uptime">00:00</div>
                <div class="stat-label">Uptime</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="resolution">--</div>
                <div class="stat-label">Resolution</div>
            </div>
        </div>

        <div class="controls">
            <button class="btn-primary" onclick="reloadStream()">🔄 Reload Stream</button>
        </div>
    </div>

    <script>
        const videoStream = document.getElementById('videoStream');
        const statusIndicator = document.getElementById('statusIndicator');
        const fpsDisplay = document.getElementById('fps');
        const uptimeDisplay = document.getElementById('uptime');
        const resolutionDisplay = document.getElementById('resolution');

        let startTime = Date.now();
        let frameCount = 0;
        let lastFpsUpdate = Date.now();

        videoStream.addEventListener('load', function() {
            frameCount++;
            const now = Date.now();
            const elapsed = (now - lastFpsUpdate) / 1000;
            
            if (elapsed >= 1) {
                const fps = Math.round(frameCount / elapsed);
                fpsDisplay.textContent = fps;
                frameCount = 0;
                lastFpsUpdate = now;
            }
            
            if (videoStream.naturalWidth && videoStream.naturalHeight) {
                resolutionDisplay.textContent = videoStream.naturalWidth + 'x' + videoStream.naturalHeight;
            }
        });

        videoStream.addEventListener('error', function() {
            statusIndicator.classList.add('offline');
        });

        setInterval(function() {
            const elapsed = Math.floor((Date.now() - startTime) / 1000);
            const minutes = Math.floor(elapsed / 60);
            const seconds = elapsed % 60;
            uptimeDisplay.textContent = String(minutes).padStart(2, '0') + ':' + String(seconds).padStart(2, '0');
        }, 1000);

        function reloadStream() {
            const src = videoStream.src;
            videoStream.src = '';
            setTimeout(() => { videoStream.src = src + '?t=' + Date.now(); }, 100);
        }
    </script>
</body>
</html>
"""

# RTSP Configuration
RTSP_URL = "rtsp://admin:admin@192.168.137.100:8554/Streaming/Channels/101"

# Global variables
current_frame = None
frame_lock = threading.Lock()
stream_active = False

def rtsp_capture_thread():
    """Background thread to capture RTSP frames"""
    global current_frame, stream_active
    
    print(f"[INFO] Connecting to RTSP: {RTSP_URL}")
    cap = cv2.VideoCapture(RTSP_URL)
    
    if not cap.isOpened():
        print("[ERROR] Failed to open RTSP stream")
        return
    
    print("[OK] RTSP stream opened")
    stream_active = True
    frame_count = 0
    
    while stream_active:
        ret, frame = cap.read()
        
        if ret:
            frame_count += 1
            with frame_lock:
                current_frame = frame.copy()
            
            if frame_count % 100 == 0:
                print(f"[INFO] Captured {frame_count} frames")
        else:
            print("[WARN] Failed to read frame")
            time.sleep(0.1)
    
    cap.release()
    print("[INFO] RTSP capture stopped")

def generate_frames():
    """Generator function to yield frames for streaming"""
    global current_frame
    
    while True:
        with frame_lock:
            if current_frame is None:
                time.sleep(0.01)
                continue
            
            frame = current_frame.copy()
        
        # Encode frame to JPEG
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        
        if not ret:
            continue
        
        # Yield frame in multipart format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        
        # Control frame rate (30 FPS = ~33ms delay)
        time.sleep(0.033)

@app.route('/')
def index():
    """Main page"""
    return HTML_TEMPLATE

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # Start RTSP capture thread
    capture_thread = threading.Thread(target=rtsp_capture_thread, daemon=True)
    capture_thread.start()
    
    # Wait for first frame
    print("[INFO] Waiting for first frame...")
    for _ in range(50):  # Wait up to 5 seconds
        time.sleep(0.1)
        with frame_lock:
            if current_frame is not None:
                print("[OK] First frame received!")
                break
    else:
        print("[WARN] No frame received yet, but starting server anyway...")
    
    # Start Flask
    print("\n" + "="*60)
    print("🎥 Simple RTSP Streaming Server")
    print("="*60)
    print(f"RTSP URL: {RTSP_URL}")
    print("Web URL: http://localhost:5001")
    print("="*60)
    print("\nPress Ctrl+C to stop\n")
    
    try:
        app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\n[INFO] Stopping server...")
        stream_active = False
