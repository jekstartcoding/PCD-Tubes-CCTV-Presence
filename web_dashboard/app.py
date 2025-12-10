"""
Flask Web Dashboard for Face Recognition Attendance System
Provides REST API and web interface for monitoring and managing attendance
WITH REAL-TIME UPDATES & CAMERA INTEGRATION
"""

from flask import Flask, render_template, jsonify, request, send_file, Response, stream_with_context
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import sys
from pathlib import Path
from datetime import datetime, timedelta
import os
import cv2
import threading
import base64
import numpy as np
import pickle
import pandas as pd
import time  # ✅ Added for sleep delays

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))
from src.csv_manager import CSVManager
from src.attendance_v2 import AttendanceLoggerV2  # NEW: V2 with check-in/check-out
from src.settings import get_settings
from src.activity_logger import ActivityLogger  # NEW: Activity logging
import face_recognition
import csv
import glob
import shutil
import subprocess
import traceback

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'face-recognition-attendance-2024'
CORS(app)  # Enable CORS for API requests

# Initialize Socket.IO for real-time updates
socketio = SocketIO(app, cors_allowed_origins="*")

# Define logs directory (use absolute path from project root)
LOGS_DIR = Path(__file__).parent.parent / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

# Create subdirectories
ATTENDANCE_DAILY_DIR = LOGS_DIR / 'attendance_daily'
ATTENDANCE_DAILY_DIR.mkdir(exist_ok=True)

ATTENDANCE_IMAGES_DIR = LOGS_DIR / 'attendance_images'
ATTENDANCE_IMAGES_DIR.mkdir(exist_ok=True)

# Initialize CSV Manager, Attendance Logger & Settings with correct paths
csv_manager = CSVManager()
attendance_logger = AttendanceLoggerV2(logs_dir=str(ATTENDANCE_DAILY_DIR))  # Use absolute path
settings = get_settings()
activity_logger = ActivityLogger(logs_dir=str(LOGS_DIR))  # NEW: Activity logging

# Dataset directory
DATASET_DIR = Path(__file__).parent.parent / 'dataset'
ENCODINGS_FILE = Path(__file__).parent.parent / 'encodings' / 'encodings.pkl'

# Create attendance_images directory
ATTENDANCE_IMAGES_DIR = LOGS_DIR / 'attendance_images'
ATTENDANCE_IMAGES_DIR.mkdir(exist_ok=True)

# Global variables for camera
camera_lock = threading.Lock()
active_camera = None
known_encodings = []
known_names = []

# Global variable for RTSP stream
rtsp_stream = None
rtsp_lock = threading.Lock()
current_camera_source = 'webcam'  # 'webcam' or 'rtsp'

# NEW: RTSP continuous streaming variables
rtsp_latest_frame = None
rtsp_frame_lock = threading.Lock()
rtsp_thread = None
rtsp_running = False

# PRODUCTION: Request throttling to prevent server crashes
rtsp_last_request_time = {}  # Track last request time per client
rtsp_min_request_interval = 0.05  # Min 50ms between requests (max 20 req/sec)
rtsp_request_lock = threading.Lock()

# PRODUCTION: Pre-encoded frame cache to reduce CPU load
rtsp_encoded_frame = None
rtsp_encoded_frame_time = 0
rtsp_encode_lock = threading.Lock()
rtsp_encode_cache_duration = 0.033  # Cache for 33ms (30 FPS)

# Load face encodings
def load_encodings():
    """Load pre-computed face encodings"""
    global known_encodings, known_names
    encodings_file = Path(__file__).parent.parent / 'encodings' / 'encodings.pkl'
    
    if encodings_file.exists():
        with open(encodings_file, 'rb') as f:
            data = pickle.load(f)
            known_encodings = data['encodings']
            known_names = data['names']
            print(f"[OK] Loaded {len(known_names)} face encodings")
    else:
        print("[WARN] No encodings file found. Run build_encodings.py first!")

# Load encodings on startup
load_encodings()

# ============================================================================
# UTILITY FUNCTIONS - Safe Data Handling
# ============================================================================

def safe_divide(numerator, denominator, default=0.0):
    """
    Safely divide two numbers, returning default if denominator is zero
    Prevents NaN and infinity values
    """
    try:
        if denominator == 0 or denominator is None:
            return default
        result = numerator / denominator
        # Check for NaN or infinity
        if pd.isna(result) or np.isinf(result):
            return default
        return result
    except (TypeError, ZeroDivisionError):
        return default

def safe_percentage(part, total, decimals=1):
    """
    Safely calculate percentage, avoiding division by zero
    Returns rounded percentage or 0.0 if total is zero
    """
    if total == 0 or total is None:
        return 0.0
    try:
        percentage = (part / total) * 100
        if pd.isna(percentage) or np.isinf(percentage):
            return 0.0
        return round(percentage, decimals)
    except (TypeError, ZeroDivisionError):
        return 0.0

def clean_nan_values(data):
    """
    Recursively clean NaN values from data structures
    Converts NaN to None for JSON serialization
    """
    if isinstance(data, dict):
        return {k: clean_nan_values(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [clean_nan_values(item) for item in data]
    elif isinstance(data, float):
        if pd.isna(data) or np.isinf(data):
            return None
        return data
    elif pd.isna(data):
        return None
    return data

def safe_value(val, default=''):
    """
    Convert pandas NaN or invalid values to safe defaults
    """
    if val is None:
        return default
    if isinstance(val, (int, float)):
        if pd.isna(val) or np.isinf(val):
            return default
        return val
    # String conversion
    str_val = str(val)
    if str_val in ['nan', 'NaN', 'None', '']:
        return default
    return str_val

# ============================================================================
# WEB PAGES (HTML Templates)
# ============================================================================

@app.route('/')
def index():
    """Main dashboard page - V2 with check-in/check-out"""
    return render_template('dashboard_v2.html')

@app.route('/dashboard/v1')
def dashboard_v1():
    """Old dashboard (backup)"""
    return render_template('dashboard.html')

@app.route('/attendance')
def attendance_page():
    """Attendance records page - V2 with tabs"""
    return render_template('attendance_v2.html')

@app.route('/attendance/v1')
def attendance_v1():
    """Old attendance page (backup)"""
    return render_template('attendance.html')

@app.route('/people')
def people_page():
    """People management page V2"""
    return render_template('people_v2.html')

@app.route('/statistics')
def statistics_page():
    """Statistics and charts page V2"""
    return render_template('statistics_v2.html')

@app.route('/user/attendance')
def user_attendance_page():
    """User attendance page with auto-detection and gesture control"""
    return render_template('user_attendance_auto.html')

@app.route('/settings')
def settings_page():
    """Settings page for admin V2"""
    return render_template('settings_v2.html')

# Route to serve dataset photos
@app.route('/dataset/<person_name>/<filename>')
def serve_dataset_photo(person_name, filename):
    """Serve photo files from dataset directory"""
    try:
        photo_path = DATASET_DIR / person_name / filename
        if photo_path.exists() and photo_path.is_file():
            return send_file(photo_path, mimetype='image/jpeg')
        else:
            return jsonify({'error': 'Photo not found'}), 404
    except Exception as e:
        print(f"[ERROR] Serving photo: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Route to serve attendance images from logs
@app.route('/logs/attendance_images/<person_name>/<filename>')
def serve_attendance_photo(person_name, filename):
    """Serve attendance photo files from logs directory"""
    try:
        photo_path = LOGS_DIR / 'attendance_images' / person_name / filename
        if photo_path.exists() and photo_path.is_file():
            return send_file(photo_path, mimetype='image/jpeg')
        else:
            return jsonify({'error': 'Attendance photo not found'}), 404
    except Exception as e:
        print(f"[ERROR] Serving attendance photo: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ============================================================================
# WEBSOCKET EVENTS - Real-time Updates
# ============================================================================

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print(f'Client connected: {request.sid}')
    emit('connection_response', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f'Client disconnected: {request.sid}')

@socketio.on('request_update')
def handle_update_request():
    """Handle manual update request from client"""
    try:
        summary = csv_manager.get_today_summary()
        recent = csv_manager.get_recent_records(limit=5)
        emit('dashboard_update', {
            'summary': summary,
            'recent': recent,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        emit('error', {'message': str(e)})

def broadcast_attendance_update(name, confidence=0.0):
    """Broadcast new attendance to all connected clients"""
    try:
        summary = csv_manager.get_today_summary()
        recent = csv_manager.get_recent_records(limit=10)
        
        socketio.emit('new_attendance', {
            'name': name,
            'confidence': confidence,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'summary': summary,
            'recent': recent
        })
        
        print(f"[OK] Broadcasted attendance: {name}")
    except Exception as e:
        print(f"[ERROR] Broadcast error: {str(e)}")

# ============================================================================
# API ENDPOINTS - Camera & Face Recognition
# ============================================================================

def get_rtsp_url():
    """Get RTSP URL from settings or default with authentication"""
    try:
        # RTSP URL with authentication: rtsp://username:password@ip:port/path
        username = "admin"
        password = "admin"
        ip = "192.168.137.100"
        port = "8554"
        path = "Streaming/Channels/101"
        
        return f"rtsp://{username}:{password}@{ip}:{port}/{path}"
    except:
        return "rtsp://admin:admin@192.168.137.100:8554/Streaming/Channels/101"

def rtsp_stream_worker():
    """Background thread to continuously read RTSP stream"""
    global rtsp_latest_frame, rtsp_running, rtsp_stream
    
    rtsp_url = get_rtsp_url()
    print(f"[INFO] RTSP Worker: Starting continuous stream from {rtsp_url}")
    
    # Try different OpenCV backends
    backends = [
        (cv2.CAP_FFMPEG, "FFmpeg"),
        (cv2.CAP_DSHOW, "DirectShow"),
        (cv2.CAP_ANY, "Any")
    ]
    
    cap = None
    for backend, backend_name in backends:
        print(f"[INFO] RTSP Worker: Trying {backend_name} backend...")
        cap = cv2.VideoCapture(rtsp_url, backend)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce latency
        # Note: CAP_PROP_TIMEOUT not available in all OpenCV versions
        
        if cap.isOpened():
            print(f"[OK] RTSP Worker: Successfully opened with {backend_name} backend")
            break
        else:
            print(f"[WARN] RTSP Worker: {backend_name} backend failed")
            cap.release()
            cap = None
    
    if cap is None or not cap.isOpened():
        print("[ERROR] RTSP Worker: Failed to open RTSP stream with any backend")
        print(f"[ERROR] RTSP URL: {rtsp_url}")
        print("[ERROR] Possible causes:")
        print("  1. Camera is offline or unreachable")
        print("  2. Incorrect RTSP URL, username, or password")
        print("  3. Firewall blocking RTSP port (554/8554)")
        print("  4. OpenCV not compiled with RTSP/FFmpeg support")
        rtsp_running = False
        return
    
    # Test initial read
    print("[INFO] RTSP Worker: Testing initial frame read...")
    ret, test_frame = cap.read()
    if not ret:
        print("[ERROR] RTSP Worker: Initial frame read failed")
        cap.release()
        rtsp_running = False
        return
    else:
        print(f"[OK] RTSP Worker: Initial frame read successful ({test_frame.shape[1]}x{test_frame.shape[0]})")
        with rtsp_frame_lock:
            rtsp_latest_frame = test_frame.copy()
    
    reconnect_attempts = 0
    max_reconnect_attempts = 50  # Allow 50 consecutive failures before giving up
    frame_count = 0
    failed_reads = 0
    total_frames_attempted = 0
    
    while rtsp_running:
        ret, frame = cap.read()
        total_frames_attempted += 1
        
        if ret:
            # ✅ Simplified validation - just check ret
            with rtsp_frame_lock:
                rtsp_latest_frame = frame.copy()
            reconnect_attempts = 0  # Reset on successful read
            frame_count += 1
            
            # ✅ Reduced logging - every 300 frames (~10 seconds at 30fps)
            if frame_count % 300 == 0:
                success_rate = (frame_count / total_frames_attempted) * 100
                print(f"[INFO] RTSP Worker: {frame_count} frames captured ({success_rate:.1f}% success rate)")
        else:
            # Frame read failed completely
            failed_reads += 1
            
            # Only log every 10 failures to reduce spam
            if failed_reads % 10 == 0:
                print(f"[WARN] RTSP Worker: Frame read failed (attempt {reconnect_attempts + 1}, total failures: {failed_reads})")
            
            reconnect_attempts += 1
            
            if reconnect_attempts >= max_reconnect_attempts:
                print("[ERROR] RTSP Worker: Max reconnection attempts reached")
                break
            
            # ✅ Faster reconnection - 0.5s instead of 2s
            print("[INFO] RTSP Worker: Attempting to reconnect...")
            cap.release()
            time.sleep(0.5)  # Wait 0.5 seconds before reconnecting (faster than 2s!)
            
            for backend, backend_name in backends:
                cap = cv2.VideoCapture(rtsp_url, backend)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                if cap.isOpened():
                    print(f"[OK] RTSP Worker: Reconnected with {backend_name} backend")
                    break
            
            if not cap.isOpened():
                print("[ERROR] RTSP Worker: Failed to reconnect")
                continue
    
    cap.release()
    rtsp_running = False
    print(f"[INFO] RTSP Worker: Stream stopped (captured {frame_count} frames total)")

def start_rtsp_stream():
    """Start RTSP continuous streaming in background thread"""
    global rtsp_thread, rtsp_running, rtsp_latest_frame
    
    if rtsp_running:
        print("[INFO] RTSP stream already running")
        return True
    
    # Reset latest frame
    with rtsp_frame_lock:
        rtsp_latest_frame = None
    
    rtsp_running = True
    rtsp_thread = threading.Thread(target=rtsp_stream_worker, daemon=True)
    rtsp_thread.start()
    
    # Wait for first frame (RTSP can take 5-10 seconds to initialize)
    print("[INFO] Waiting for RTSP stream to initialize (this may take 5-10 seconds)...")
    for i in range(100):  # Wait up to 10 seconds
        threading.Event().wait(0.1)
        with rtsp_frame_lock:
            if rtsp_latest_frame is not None:
                print(f"[OK] RTSP stream started successfully (took {(i+1)*0.1:.1f} seconds)")
                return True
        
        # Log progress every 2 seconds
        if (i + 1) % 20 == 0:
            print(f"[INFO] Still waiting for first frame... ({(i+1)*0.1:.0f}s elapsed)")
    
    # Even if no frame yet, return True and let it keep trying in background
    print("[WARN] RTSP stream started but no frame received yet after 10 seconds")
    print("[WARN] Stream will continue trying in background")
    return True

def stop_rtsp_stream_worker():
    """Stop RTSP continuous streaming"""
    global rtsp_running, rtsp_thread, rtsp_latest_frame
    
    if not rtsp_running:
        return
    
    print("[INFO] Stopping RTSP stream...")
    rtsp_running = False
    
    if rtsp_thread is not None:
        rtsp_thread.join(timeout=2)
        rtsp_thread = None
    
    with rtsp_frame_lock:
        rtsp_latest_frame = None
    
    print("[OK] RTSP stream stopped")

@app.route('/api/camera/sources')
def get_camera_sources():
    """Get available camera sources"""
    return jsonify({
        'success': True,
        'sources': [
            {'id': 'webcam', 'name': 'Webcam', 'type': 'webcam'},
            {'id': 'rtsp', 'name': 'CCTV RTSP', 'type': 'rtsp', 'url': get_rtsp_url()}
        ],
        'current': current_camera_source,
        'rtsp_running': rtsp_running
    })

@app.route('/api/camera/switch', methods=['POST'])
def switch_camera_source():
    """Switch camera source between webcam and RTSP"""
    global current_camera_source
    
    try:
        data = request.get_json()
        source = data.get('source', 'webcam')
        
        if source not in ['webcam', 'rtsp']:
            return jsonify({
                'success': False,
                'error': 'Invalid source. Must be "webcam" or "rtsp"'
            }), 400
        
        # Stop RTSP stream if switching away from it
        if current_camera_source == 'rtsp' and source == 'webcam':
            stop_rtsp_stream_worker()
            print("[INFO] Stopped RTSP stream, switched to webcam")
        
        # Start RTSP stream if switching to it
        if source == 'rtsp' and current_camera_source == 'webcam':
            print("[INFO] Starting RTSP stream...")
            success = start_rtsp_stream()
            if not success:
                return jsonify({
                    'success': False,
                    'error': 'Failed to start RTSP stream. Check camera connection.'
                }), 500
            print("[INFO] RTSP stream started successfully")
        
        current_camera_source = source
        
        return jsonify({
            'success': True,
            'source': source,
            'message': f'Switched to {source}',
            'rtsp_running': rtsp_running
        })
    
    except Exception as e:
        print(f"[ERROR] Switch camera error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/camera/rtsp/frame')
def get_rtsp_frame():
    """
    Get current frame from RTSP continuous stream
    OPTIMIZED: Added frame caching and request throttling to prevent server crashes
    """
    global rtsp_latest_frame, rtsp_encoded_frame, rtsp_encoded_frame_time
    
    try:
        # Check if RTSP stream is running
        if not rtsp_running:
            return jsonify({
                'success': False,
                'error': 'RTSP stream is not running. Please start the stream first.'
            }), 400
        
        # ✅ Request throttling: Limit to 20 req/sec per client
        client_ip = request.remote_addr
        current_time = time.time()
        
        with rtsp_request_lock:
            last_time = rtsp_last_request_time.get(client_ip, 0)
            time_diff = current_time - last_time
            
            if time_diff < rtsp_min_request_interval:
                # Too fast! Return cached frame or error
                return jsonify({
                    'success': False,
                    'error': 'Rate limit exceeded. Max 20 requests/second.',
                    'retry_after': rtsp_min_request_interval - time_diff
                }), 429
            
            rtsp_last_request_time[client_ip] = current_time
        
        # ✅ Frame caching: Reuse encoded frame if fresh enough (< 33ms old)
        with rtsp_encode_lock:
            cache_age = current_time - rtsp_encoded_frame_time
            
            if rtsp_encoded_frame is not None and cache_age < rtsp_encode_cache_duration:
                # Return cached encoded frame (saves CPU!)
                return jsonify({
                    'success': True,
                    'frame': rtsp_encoded_frame,
                    'cached': True,
                    'cache_age_ms': int(cache_age * 1000)
                })
        
        # Get latest frame
        with rtsp_frame_lock:
            if rtsp_latest_frame is None:
                return jsonify({
                    'success': False,
                    'error': 'No frame available yet. Please wait...'
                }), 503
            
            frame = rtsp_latest_frame.copy()
        
        # ✅ Encode frame to JPEG with lower quality (85 -> 75) to reduce size
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
        frame_base64 = base64.b64encode(buffer).decode('utf-8')
        
        # ✅ Update cache
        with rtsp_encode_lock:
            rtsp_encoded_frame = frame_base64
            rtsp_encoded_frame_time = current_time
        
        return jsonify({
            'success': True,
            'frame': frame_base64,
            'width': frame.shape[1],
            'height': frame.shape[0],
            'cached': False
        })
    
    except Exception as e:
        print(f"[ERROR] RTSP frame error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/camera/rtsp/start', methods=['POST'])
def start_rtsp_api():
    """Start RTSP continuous stream"""
    try:
        if rtsp_running:
            return jsonify({
                'success': True,
                'message': 'RTSP stream already running'
            })
        
        success = start_rtsp_stream()
        
        return jsonify({
            'success': success,
            'message': 'RTSP stream started' if success else 'Failed to start RTSP stream'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/camera/rtsp/stop', methods=['POST'])
def stop_rtsp_stream():
    """Stop RTSP continuous stream"""
    try:
        stop_rtsp_stream_worker()
        
        return jsonify({
            'success': True,
            'message': 'RTSP stream stopped'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/camera/recognize', methods=['POST'])
def recognize_face():
    """Recognize face from uploaded image"""
    try:
        # Get image from request
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No image provided'
            }), 400
        
        image_file = request.files['image']
        
        # Read image
        img_bytes = image_file.read()
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return jsonify({
                'success': False,
                'error': 'Failed to decode image'
            }), 400
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        face_locations = face_recognition.face_locations(rgb_frame, model='hog')
        
        if not face_locations:
            return jsonify({
                'success': False,
                'error': 'No face detected in image'
            })
        
        # Get face encodings
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        results = []
        for face_encoding, face_location in zip(face_encodings, face_locations):
            # Compare with known faces
            if len(known_encodings) == 0:
                results.append({
                    'name': 'Unknown',
                    'confidence': 0.0,
                    'location': face_location,
                    'can_record_attendance': False,
                    'error': 'No face encodings loaded'
                })
                continue
            
            matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.6)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                
                if matches[best_match_index]:
                    name = known_names[best_match_index]
                    confidence = 1.0 - face_distances[best_match_index]
                    
                    # Check if can record attendance
                    can_record = attendance_logger.can_record_attendance(name)
                    
                    results.append({
                        'name': name,
                        'confidence': float(confidence),
                        'location': face_location,
                        'can_record_attendance': can_record
                    })
                else:
                    results.append({
                        'name': 'Unknown',
                        'confidence': 0.0,
                        'location': face_location,
                        'can_record_attendance': False
                    })
            else:
                results.append({
                    'name': 'Unknown',
                    'confidence': 0.0,
                    'location': face_location,
                    'can_record_attendance': False
                })
        
        return jsonify({
            'success': True,
            'faces_detected': len(results),
            'results': results
        })
        
    except Exception as e:
        print(f"[ERROR] Face recognition error: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/attendance/record', methods=['POST'])
def record_attendance():
    """Record attendance from web interface with image capture"""
    try:
        # Check if request has file (new format with image)
        if 'image' in request.files:
            # New format: FormData with image
            image_file = request.files['image']
            name = request.form.get('name')
            confidence = float(request.form.get('confidence', 0.0))
            
            if not name:
                return jsonify({
                    'success': False,
                    'error': 'Name is required'
                }), 400
            
            # Check if already recorded today
            if attendance_logger.is_already_recorded_today(name):
                return jsonify({
                    'success': False,
                    'error': 'Attendance already recorded today',
                    'already_recorded': True
                })
            
            # Create timestamp and date
            now = datetime.now()
            timestamp = now.strftime('%Y%m%d_%H%M%S')
            date_str = now.strftime('%Y%m%d')
            timestamp_full = now.strftime('%Y-%m-%d %H:%M:%S')
            
            # Create user-specific folder structure
            # logs/attendance_images/{username}/
            user_image_dir = LOGS_DIR / 'attendance_images' / name
            user_image_dir.mkdir(parents=True, exist_ok=True)
            
            # Save image with timestamp
            image_filename = f"{name}_{timestamp}.jpg"
            image_path = user_image_dir / image_filename
            image_file.save(str(image_path))
            
            # Relative path for CSV (from logs folder)
            relative_image_path = f"attendance_images/{name}/{image_filename}"
            
            print(f"[OK] Image saved: {image_path}")
            
            # Get session from form data (optional - will auto-detect if not provided)
            session_type = request.form.get('session')  # 'check_in' or 'check_out'
            
            # Record attendance using V2 logger (with session support)
            # This will write to the correct CSV format with session, status, etc.
            print(f"[DEBUG] Recording attendance for {name}, session={session_type or 'auto-detect'}")
            
            result = attendance_logger.record_attendance(
                name=name,
                attendance_type=session_type,  # Pass session if provided
                image_path=str(relative_image_path),
                confidence=confidence
            )
            
            if not result or not result.get('success'):
                error_msg = result.get('message') if result else 'Failed to record attendance'
                return jsonify({
                    'success': False,
                    'error': error_msg
                }), 400
            
            print(f"[OK] Attendance recorded: {result.get('message')}")
            print(f"[OK] Attendance recorded: {result.get('message')}")
            
            # Broadcast to all connected clients
            broadcast_attendance_update(name, confidence)
            
            return jsonify({
                'success': True,
                'message': result.get('message', f'Attendance recorded for {name}'),
                'timestamp': result.get('data', {}).get('timestamp', timestamp_full),
                'session': result.get('session'),
                'status': result.get('data', {}).get('status'),
                'image_path': relative_image_path,
                'csv_file': f"attendance_{date_str}.csv"
            })
            
        else:
            # Old format: JSON (backward compatibility)
            data = request.get_json()
            
            if not data or 'name' not in data:
                return jsonify({
                    'success': False,
                    'error': 'Name is required'
                }), 400
            
            name = data['name']
            confidence = data.get('confidence', 0.0)
            
            # Check if already recorded today
            if attendance_logger.is_already_recorded_today(name):
                return jsonify({
                    'success': False,
                    'error': 'Attendance already recorded today',
                    'already_recorded': True
                })
            
            # Record attendance with confidence
            success = attendance_logger.record_attendance(name, confidence=confidence)
            
            if success:
                # Broadcast to all connected clients
                broadcast_attendance_update(name, confidence)
                
                return jsonify({
                    'success': True,
                    'message': f'Attendance recorded for {name}',
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
            else:
                return jsonify({
                    'success': False,
                    'error': 'Failed to record attendance'
                })
    
    except Exception as e:
        print(f"[ERROR] Error in record_attendance: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Dashboard Summary (NEW STRUCTURE)
# ============================================================================

@app.route('/api/dashboard/stats')
def get_dashboard_stats():
    """Get dashboard statistics from new log structure"""
    try:
        from datetime import datetime
        import csv
        import glob
        
        # Get today's date
        today_str = datetime.now().strftime('%Y%m%d')
        today_csv = LOGS_DIR / 'attendance_daily' / f'attendance_{today_str}.csv'
        
        # Initialize counters
        present_today = 0
        late_today = 0
        absent_today = 0
        
        # Read today's attendance
        if today_csv.exists():
            # Try multiple encodings
            encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
            for encoding in encodings:
                try:
                    with open(today_csv, 'r', encoding=encoding) as f:
                        reader = csv.DictReader(f)
                        records = list(reader)
                        present_today = len(records)
                    break
                except UnicodeDecodeError:
                    continue
        
        # Count total registered people (from dataset folders or encodings)
        dataset_dir = Path(__file__).parent.parent / 'dataset'
        total_registered = 0
        if dataset_dir.exists():
            total_registered = len([d for d in dataset_dir.iterdir() if d.is_dir()])
        
        # Calculate absent
        absent_today = total_registered - present_today
        
        # Count total photos in attendance_images
        total_photos = 0
        if ATTENDANCE_IMAGES_DIR.exists():
            for user_dir in ATTENDANCE_IMAGES_DIR.iterdir():
                if user_dir.is_dir():
                    total_photos += len(list(user_dir.glob('*.jpg')))
        
        # Count total attendance records (all CSV files)
        attendance_daily_dir = LOGS_DIR / 'attendance_daily'
        total_attendance_records = 0
        if attendance_daily_dir.exists():
            for csv_file in attendance_daily_dir.glob('attendance_*.csv'):
                # Try multiple encodings
                encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                for encoding in encodings:
                    try:
                        with open(csv_file, 'r', encoding=encoding) as f:
                            reader = csv.DictReader(f)
                            total_attendance_records += len(list(reader))
                        break
                    except UnicodeDecodeError:
                        continue
        
        # Get last updated time
        last_updated = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if today_csv.exists():
            last_modified = datetime.fromtimestamp(today_csv.stat().st_mtime)
            last_updated = last_modified.strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({
            'success': True,
            'data': {
                'present_today': present_today,
                'late_today': late_today,
                'absent_today': absent_today,
                'total_registered': total_registered,
                'registered_people': total_registered,
                'total_photos': total_photos,
                'attendance_records': total_attendance_records,
                'last_updated': last_updated
            }
        })
        
    except Exception as e:
        print(f"[ERROR] Error in get_dashboard_stats: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/dashboard/recent-activity')
def get_recent_activity():
    """Get recent attendance activity from new log structure"""
    try:
        import csv
        
        # Get today's date
        today_str = datetime.now().strftime('%Y%m%d')
        today_csv = LOGS_DIR / 'attendance_daily' / f'attendance_{today_str}.csv'
        
        recent_records = []
        
        if today_csv.exists():
            # Try multiple encodings
            encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
            for encoding in encodings:
                try:
                    with open(today_csv, 'r', encoding=encoding) as f:
                        reader = csv.DictReader(f)
                        records = list(reader)
                        
                        # Get last 10 records (most recent)
                        for record in reversed(records[-10:]):
                            recent_records.append({
                                'name': record['name'],
                                'timestamp': record['timestamp'],
                                'image_path': record.get('image_path', ''),
                                'status': 'Present'  # Can be enhanced based on time
                            })
                    break
                except UnicodeDecodeError:
                    continue
        
        return jsonify({
            'success': True,
            'data': recent_records
        })
        
    except Exception as e:
        print(f"[ERROR] Error in get_recent_activity: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/dashboard/weekly-trend')
def get_weekly_trend():
    """Get weekly attendance trend from new log structure"""
    try:
        import csv
        
        # Get last 7 days
        trend_data = []
        for i in range(6, -1, -1):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime('%Y%m%d')
            csv_file = LOGS_DIR / 'attendance_daily' / f'attendance_{date_str}.csv'
            
            count = 0
            if csv_file.exists():
                encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                for encoding in encodings:
                    try:
                        with open(csv_file, 'r', encoding=encoding) as f:
                            reader = csv.DictReader(f)
                            count = len(list(reader))
                        break
                    except UnicodeDecodeError:
                        continue
            
            trend_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'day': date.strftime('%a'),  # Mon, Tue, etc.
                'count': count
            })
        
        return jsonify({
            'success': True,
            'data': trend_data
        })
        
    except Exception as e:
        print(f"[ERROR] Error in get_weekly_trend: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Dashboard Summary (OLD - For Backward Compatibility)
# ============================================================================

@app.route('/api/summary')
def get_summary():
    """Get today's attendance summary"""
    try:
        summary = csv_manager.get_today_summary()
        return jsonify({
            'success': True,
            'data': summary
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/summary/weekly')
def get_weekly_summary():
    """Get weekly attendance summary"""
    try:
        weekly = csv_manager.get_weekly_attendance()
        return jsonify({
            'success': True,
            'data': weekly
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Attendance Records
# ============================================================================

@app.route('/api/attendance/today')
def get_today_attendance():
    """Get today's attendance records"""
    try:
        records = csv_manager.get_today_attendance()
        return jsonify({
            'success': True,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/attendance/range')
def get_attendance_range():
    """Get attendance records for a date range"""
    try:
        # Get query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({
                'success': False,
                'error': 'start_date and end_date parameters required'
            }), 400
        
        records = csv_manager.get_attendance_by_date_range(start_date, end_date)
        return jsonify({
            'success': True,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/attendance/person/<person_name>')
def get_person_attendance(person_name):
    """Get attendance records for a specific person"""
    try:
        days = request.args.get('days', default=30, type=int)
        records = csv_manager.get_attendance_by_person(person_name, days=days)
        
        return jsonify({
            'success': True,
            'person': person_name,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/attendance/recent')
def get_recent_attendance():
    """Get recent attendance records"""
    try:
        limit = request.args.get('limit', default=10, type=int)
        records = csv_manager.get_recent_records(limit=limit)
        
        return jsonify({
            'success': True,
            'count': len(records),
            'data': records
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - People Management
# ============================================================================

@app.route('/api/people')
def get_all_people():
    """Get all registered people"""
    try:
        people = csv_manager.get_all_people()
        return jsonify({
            'success': True,
            'count': len(people),
            'data': people
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/people/<person_name>')
def get_person_info(person_name):
    """Get information about a specific person"""
    try:
        info = csv_manager.get_person_info(person_name)
        
        if info:
            return jsonify({
                'success': True,
                'data': info
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Person not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/people/<person_name>/statistics')
def get_person_statistics(person_name):
    """Get statistics for a specific person"""
    try:
        days = request.args.get('days', default=30, type=int)
        stats = csv_manager.get_person_statistics(person_name, days=days)
        
        return jsonify({
            'success': True,
            'person': person_name,
            'period_days': days,
            'data': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Statistics & Analytics
# ============================================================================

@app.route('/api/statistics/overview')
def get_statistics_overview():
    """Get overall statistics"""
    try:
        # Get various statistics
        today_summary = csv_manager.get_today_summary()
        weekly_data = csv_manager.get_weekly_attendance()
        top_performers = csv_manager.get_top_performers(limit=10)
        
        return jsonify({
            'success': True,
            'data': {
                'today': today_summary,
                'weekly': weekly_data,
                'top_performers': top_performers
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/statistics/top-performers')
def get_top_performers():
    """Get top performers (highest attendance rate)"""
    try:
        days = request.args.get('days', default=30, type=int)
        limit = request.args.get('limit', default=10, type=int)
        
        top = csv_manager.get_top_performers(days=days, limit=limit)
        
        return jsonify({
            'success': True,
            'period_days': days,
            'count': len(top),
            'data': top
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/statistics/attendance-trend')
def get_attendance_trend():
    """Get attendance trend for the last N days"""
    try:
        days = request.args.get('days', default=7, type=int)
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days-1)
        
        # Get attendance for each day
        trend_data = []
        current_date = start_date
        
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            records = csv_manager.get_attendance_by_date_range(date_str, date_str)
            
            trend_data.append({
                'date': date_str,
                'count': len(records),
                'unique_people': len(set(r['name'] for r in records))
            })
            
            current_date += timedelta(days=1)
        
        return jsonify({
            'success': True,
            'period_days': days,
            'data': trend_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Export
# ============================================================================

@app.route('/api/export/excel')
def export_excel():
    """Export attendance data to Excel"""
    try:
        # Get date range from query parameters (optional)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'attendance_report_{timestamp}.xlsx'
        filepath = Path(__file__).parent.parent / 'logs' / filename
        
        # Export to Excel
        csv_manager.export_to_excel(
            str(filepath),
            start_date=start_date,
            end_date=end_date
        )
        
        # Send file for download
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/export/daily-report')
def export_daily_report():
    """Export today's attendance report to Excel"""
    try:
        date_str = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
        
        # Generate filename
        filename = f'daily_report_{date_str}.xlsx'
        filepath = Path(__file__).parent.parent / 'logs' / filename
        
        # Export daily report
        csv_manager.export_daily_report(str(filepath), date_str)
        
        # Send file for download
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - System Info
# ============================================================================

@app.route('/api/system/info')
def get_system_info():
    """Get system information"""
    try:
        # Count files in dataset
        dataset_path = Path(__file__).parent.parent / 'dataset'
        people_folders = [d for d in dataset_path.iterdir() if d.is_dir()]
        total_photos = sum(len(list(folder.glob('*.jpg'))) + len(list(folder.glob('*.png'))) 
                          for folder in people_folders)
        
        # Check if encodings exist
        encodings_file = Path(__file__).parent.parent / 'encodings' / 'encodings.pkl'
        encodings_exist = encodings_file.exists()
        encodings_modified = datetime.fromtimestamp(encodings_file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S') if encodings_exist else None
        
        # Count attendance records from new structure (last 30 days)
        attendance_records = 0
        for i in range(30):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime("%Y%m%d")
            csv_file = ATTENDANCE_DAILY_DIR / f"attendance_{date_str}.csv"
            
            if csv_file.exists():
                try:
                    # Try multiple encodings
                    encodings = ['utf-8', 'utf-8-sig', 'latin1', 'cp1252']
                    for encoding in encodings:
                        try:
                            df = pd.read_csv(csv_file, encoding=encoding)
                            attendance_records += len(df)
                            break
                        except UnicodeDecodeError:
                            continue
                except:
                    pass
        
        return jsonify({
            'success': True,
            'data': {
                'registered_people': len(people_folders),
                'total_photos': total_photos,
                'encodings_exist': encodings_exist,
                'encodings_last_updated': encodings_modified,
                'attendance_records': attendance_records,
                'logs_dir': str(LOGS_DIR),
                'server_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# API ENDPOINTS - Settings
# ============================================================================

@app.route('/api/settings', methods=['GET'])
def get_settings_api():
    """Get all settings"""
    try:
        return jsonify({
            'success': True,
            'data': settings.get_all()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/settings', methods=['POST'])
def update_settings_api():
    """Update settings"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Get old settings for comparison (for activity log)
        old_settings = settings.get_all()
        
        # Validate time formats if present
        for time_key in ['start_time', 'late_after', 'end_time']:
            if time_key in data and not settings.validate_time(data[time_key]):
                return jsonify({
                    'success': False,
                    'error': f'Invalid time format for {time_key}. Use HH:MM'
                }), 400
        
        # Update settings
        success = settings.update(data)
        
        if success:
            # Reload settings in attendance logger
            attendance_logger.load_settings()
            
            # Log schedule changes to activity log
            new_settings = settings.get_all()
            
            # Check if check-in schedule changed
            checkin_keys = ['checkin_start', 'checkin_late_after', 'checkin_end']
            if any(old_settings.get(k) != new_settings.get(k) for k in checkin_keys):
                old_checkin = {k: old_settings.get(k) for k in checkin_keys}
                new_checkin = {k: new_settings.get(k) for k in checkin_keys}
                activity_logger.log_schedule_change('check_in', old_checkin, new_checkin, user='admin')
            
            # Check if check-out schedule changed
            checkout_keys = ['checkout_start', 'checkout_end']
            if any(old_settings.get(k) != new_settings.get(k) for k in checkout_keys):
                old_checkout = {k: old_settings.get(k) for k in checkout_keys}
                new_checkout = {k: new_settings.get(k) for k in checkout_keys}
                activity_logger.log_schedule_change('check_out', old_checkout, new_checkout, user='admin')
            
            # Log other settings changes
            for key in data.keys():
                if key not in checkin_keys + checkout_keys:
                    if old_settings.get(key) != new_settings.get(key):
                        activity_logger.log_settings_update(key, old_settings.get(key), new_settings.get(key), user='admin')
            
            return jsonify({
                'success': True,
                'message': 'Settings updated successfully',
                'data': new_settings
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to save settings'
            }), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/settings/reset', methods=['POST'])
def reset_settings_api():
    """Reset settings to defaults"""
    try:
        success = settings.reset_to_defaults()
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Settings reset to defaults',
                'data': settings.get_all()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to reset settings'
            }), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# NEW V2 API ENDPOINTS - Dashboard with Check-In/Check-Out
# ============================================================================

@app.route('/api/v2/dashboard/stats')
def get_dashboard_stats_v2():
    """
    Get dashboard statistics with session awareness (V2)
    Returns stats for current session (check-in/check-out)
    """
    try:
        # Get current session
        current_session = attendance_logger.get_current_session()
        session_name = current_session if current_session else 'closed'
        
        # Get today's stats
        stats = attendance_logger.get_today_stats()
        
        # Count total registered people
        total_registered = 0
        if DATASET_DIR.exists():
            total_registered = len([d for d in DATASET_DIR.iterdir() if d.is_dir()])
        
        # Calculate absent
        absent = total_registered - stats['total']
        
        # Get recent check-ins (last 10)
        recent_checkins = []
        today_str = datetime.now().strftime("%Y%m%d")
        csv_file = LOGS_DIR / 'attendance_daily' / f"attendance_{today_str}.csv"
        
        if csv_file.exists():
            try:
                df = pd.read_csv(csv_file, encoding='utf-8')
                if current_session:
                    # Filter by current session
                    df = df[df['session'] == current_session]
                
                # Get last 10 records
                recent_df = df.tail(10).iloc[::-1]  # Reverse to show newest first
                
                for _, row in recent_df.iterrows():
                    # Convert NaN to None or empty string - handle all fields
                    def safe_value(val, default=''):
                        """Convert pandas NaN to safe value"""
                        if pd.isna(val) or val == '' or val == 'nan':
                            return default
                        return str(val)
                    
                    late_time = safe_value(row.get('late_time', ''), None)
                    
                    recent_checkins.append({
                        'name': safe_value(row['name']),
                        'timestamp': safe_value(row['timestamp']),
                        'status': safe_value(row['status'], 'unknown'),
                        'late_time': late_time,
                        'session': safe_value(row['session'], 'unknown')
                    })
            except Exception as e:
                print(f"Error reading recent checkins: {e}")
        
        # Get hourly distribution for histogram
        hourly_distribution = get_hourly_distribution(current_session)
        
        return jsonify({
            'success': True,
            'data': {
                'session': session_name,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'total_registered': total_registered,
                'present_on_time': stats['on_time'],
                'present_late': stats['late'],
                'absent': absent,
                'recent_checkins': recent_checkins,
                'hourly_distribution': hourly_distribution
            }
        })
    
    except Exception as e:
        print(f"[ERROR] Dashboard stats V2: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def get_hourly_distribution(session):
    """Helper function to get hourly distribution for histogram"""
    try:
        # Read last 7 days of data
        distribution = []
        
        # Define time ranges based on session using attendance logger settings
        if session == 'check_in':
            # Generate hourly ranges from start to end
            start_hour = attendance_logger.checkin_start.hour
            end_hour = attendance_logger.checkin_end.hour
            
            time_ranges = []
            for h in range(start_hour, end_hour):
                time_ranges.append((f"{h:02d}:00", f"{h+1:02d}:00"))
                
        elif session == 'check_out':
            # Generate hourly ranges from start to end
            start_hour = attendance_logger.checkout_start.hour
            end_hour = attendance_logger.checkout_end.hour
            
            time_ranges = []
            for h in range(start_hour, end_hour):
                time_ranges.append((f"{h:02d}:00", f"{h+1:02d}:00"))
        else:
            return []
        
        # Count records for each time range
        for start_time, end_time in time_ranges:
            count = 0
            
            # Check last 7 days
            for i in range(7):
                date = datetime.now() - timedelta(days=i)
                date_str = date.strftime("%Y%m%d")
                csv_file = LOGS_DIR / 'attendance_daily' / f"attendance_{date_str}.csv"
                
                if csv_file.exists():
                    try:
                        df = pd.read_csv(csv_file, encoding='utf-8')
                        
                        # Filter by session
                        if session:
                            df = df[df['session'] == session]
                        
                        # Parse timestamps and filter by hour range
                        for _, row in df.iterrows():
                            timestamp = pd.to_datetime(row['timestamp'])
                            hour_str = timestamp.strftime('%H:%M')
                            
                            if start_time <= hour_str < end_time:
                                count += 1
                    except Exception as e:
                        print(f"Error processing {csv_file}: {e}")
            
            distribution.append({
                'time_range': f"{start_time}-{end_time}",
                'count': count
            })
        
        return distribution
    
    except Exception as e:
        print(f"Error in hourly distribution: {e}")
        return []

@app.route('/api/v2/attendance/today/<session>')
def get_attendance_by_session(session):
    """
    Get today's attendance records filtered by session
    session: 'check_in', 'check_out', or 'all'
    """
    try:
        today_str = datetime.now().strftime("%Y%m%d")
        csv_file = LOGS_DIR / 'attendance_daily' / f"attendance_{today_str}.csv"
        
        if not csv_file.exists():
            return jsonify({
                'success': True,
                'session': session,
                'count': 0,
                'data': []
            })
        
        # Read CSV
        df = pd.read_csv(csv_file, encoding='utf-8')
        
        # Filter by session if not 'all'
        if session != 'all':
            df = df[df['session'] == session]
        
        # Convert to list of dicts
        records = []
        for _, row in df.iterrows():
            records.append({
                'name': row['name'],
                'session': row['session'],
                'timestamp': row['timestamp'],
                'status': row['status'],
                'late_time': row['late_time'] if row['late_time'] else None,
                'image_path': row['image_path'] if 'image_path' in row and row['image_path'] else None
            })
        
        return jsonify({
            'success': True,
            'session': session,
            'count': len(records),
            'data': records
        })
    
    except Exception as e:
        print(f"[ERROR] Get attendance by session: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/v2/attendance/range')
def get_attendance_range_v2():
    """Get attendance records for date range with session filter"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        session = request.args.get('session', 'all')
        person_name = request.args.get('person', None)
        
        if not start_date or not end_date:
            return jsonify({
                'success': False,
                'error': 'start_date and end_date required'
            }), 400
        
        # Parse dates
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        all_records = []
        
        # Iterate through date range
        current = start
        while current <= end:
            date_str = current.strftime("%Y%m%d")
            csv_file = LOGS_DIR / 'attendance_daily' / f"attendance_{date_str}.csv"
            
            if csv_file.exists():
                try:
                    df = pd.read_csv(csv_file, encoding='utf-8')
                    
                    # Apply filters
                    if session != 'all':
                        df = df[df['session'] == session]
                    
                    if person_name:
                        df = df[df['name'] == person_name]
                    
                    # Add to results
                    for _, row in df.iterrows():
                        # Handle NaN values
                        late_time = row.get('late_time', '')
                        if pd.isna(late_time) or late_time == '':
                            late_time = None
                        
                        image_path = row.get('image_path', '')
                        if pd.isna(image_path) or image_path == '':
                            image_path = None
                        
                        all_records.append({
                            'name': str(row['name']),
                            'session': str(row['session']),
                            'timestamp': str(row['timestamp']),
                            'status': str(row['status']),
                            'late_time': late_time,
                            'image_path': image_path
                        })
                except Exception as e:
                    print(f"Error reading {csv_file}: {e}")
            
            current += timedelta(days=1)
        
        return jsonify({
            'success': True,
            'count': len(all_records),
            'filters': {
                'start_date': start_date,
                'end_date': end_date,
                'session': session,
                'person': person_name
            },
            'data': all_records
        })
    
    except Exception as e:
        print(f"[ERROR] Get attendance range: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# NEW V2 API ENDPOINTS - People Management (CRUD Dataset)
# ============================================================================

@app.route('/api/v2/people/list')
def get_people_list():
    """Get list of all registered people from dataset folder"""
    try:
        if not DATASET_DIR.exists():
            return jsonify({
                'success': True,
                'count': 0,
                'data': []
            })
        
        people = []
        
        for person_dir in sorted(DATASET_DIR.iterdir()):
            if person_dir.is_dir():
                # Convert folder name: adrian_pratama -> Adrian Pratama
                folder_name = person_dir.name
                display_name = ' '.join(word.capitalize() for word in folder_name.split('_'))
                
                # Count photos
                photo_count = len(list(person_dir.glob('*.jpg'))) + len(list(person_dir.glob('*.png')))
                
                people.append({
                    'folder_name': folder_name,
                    'display_name': display_name,
                    'photo_count': photo_count,
                    'path': str(person_dir)
                })
        
        return jsonify({
            'success': True,
            'count': len(people),
            'data': people
        })
    
    except Exception as e:
        print(f"[ERROR] Get people list: {str(e)}")
        
        return jsonify({
            'success': True,
            'message': f'Photo {photo_name} deleted'
        })
    
    except Exception as e:
        print(f"[ERROR] Delete person photo: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/v2/people/add', methods=['POST'])
def add_new_person():
    """Add a new person (create folder and upload photos)"""
    try:
        # Get person name from form
        person_name = request.form.get('person_name', '').strip()
        
        if not person_name:
            return jsonify({
                'success': False,
                'error': 'Person name is required'
            }), 400
        
        # Validate name format (lowercase with underscores)
        if not person_name.replace('_', '').isalnum():
            return jsonify({
                'success': False,
                'error': 'Invalid name format. Use lowercase letters and underscores only (e.g., john_doe)'
            }), 400
        
        # Check if already exists
        person_dir = DATASET_DIR / person_name
        if person_dir.exists():
            return jsonify({
                'success': False,
                'error': 'Person already exists'
            }), 400
        
        # Create directory
        person_dir.mkdir(parents=True, exist_ok=True)
        
        # Save photos if provided
        saved_files = []
        if 'photos' in request.files:
            files = request.files.getlist('photos')
            
            for idx, file in enumerate(files):
                if file.filename:
                    # Generate filename
                    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'jpg'
                    
                    # Use descriptive names
                    position = ['depan', 'kiri', 'kanan', 'atas', 'bawah'][idx] if idx < 5 else str(idx + 1)
                    filename = f"{person_name}_{position}.{ext}"
                    
                    filepath = person_dir / filename
                    file.save(str(filepath))
                    saved_files.append(filename)
        
        return jsonify({
            'success': True,
            'message': f'Person {person_name} created with {len(saved_files)} photo(s)',
            'person_name': person_name,
            'files': saved_files
        })
    
    except Exception as e:
        print(f"[ERROR] Add new person: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/v2/people/<person_name>', methods=['DELETE'])
def delete_person(person_name):
    """Delete a person (remove folder and all photos)"""
    try:
        person_dir = DATASET_DIR / person_name
        
        if not person_dir.exists():
            return jsonify({
                'success': False,
                'error': 'Person not found'
            }), 404
        
        # Count photos before deletion
        photo_count = len(list(person_dir.glob('*.*')))
        
        # Delete directory and all contents
        shutil.rmtree(str(person_dir))
        
        return jsonify({
            'success': True,
            'message': f'Person {person_name} deleted ({photo_count} photos removed)'
        })
    
    except Exception as e:
        print(f"[ERROR] Delete person: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/v2/build-encodings', methods=['POST'])
def build_encodings():
    """Trigger rebuild of face encodings"""
    try:
        # Run build_encodings.py script
        script_path = Path(__file__).parent.parent / 'src' / 'build_encodings.py'
        
        if not script_path.exists():
            return jsonify({
                'success': False,
                'error': 'build_encodings.py script not found'
            }), 500
        
        # Run in subprocess
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes timeout
        )
        
        if result.returncode == 0:
            # Reload encodings
            load_encodings()
            
            return jsonify({
                'success': True,
                'message': 'Encodings built successfully',
                'output': result.stdout
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to build encodings',
                'output': result.stderr
            }), 500
    
    except subprocess.TimeoutExpired:
        return jsonify({
            'success': False,
            'error': 'Build encodings timeout (>5 minutes)'
        }), 500
    except Exception as e:
        print(f"[ERROR] Build encodings: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# NEW V2 API ENDPOINTS - Statistics
# ============================================================================

@app.route('/api/v2/statistics/daily-comparison')
def get_daily_comparison():
    """Get daily attendance comparison for last N days"""
    try:
        days = request.args.get('days', default=7, type=int)
        
        comparison_data = []
        
        for i in range(days - 1, -1, -1):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime("%Y%m%d")
            csv_file = LOGS_DIR / 'attendance_daily' / f"attendance_{date_str}.csv"
            
            total = 0
            on_time = 0
            late = 0
            
            if csv_file.exists():
                try:
                    df = pd.read_csv(csv_file, encoding='utf-8')
                    total = len(df)
                    on_time = len(df[df['status'] == 'on_time'])
                    late = len(df[df['status'] == 'late'])
                except Exception as e:
                    print(f"Error reading {csv_file}: {e}")
            
            comparison_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'day': date.strftime('%a'),
                'total': total,
                'on_time': on_time,
                'late': late
            })
        
        return jsonify({
            'success': True,
            'days': days,
            'data': comparison_data
        })
    
    except Exception as e:
        print(f"[ERROR] Daily comparison: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/v2/statistics/arrival-time-histogram')
def get_arrival_time_histogram():
    """Get histogram of arrival times for specific session"""
    try:
        session = request.args.get('session', 'check_in')
        days = request.args.get('days', default=7, type=int)
        
        # Define time ranges
        if session == 'check_in':
            time_ranges = [
                ('07:00', '08:00'),
                ('08:00', '09:00'),
                ('09:00', '10:00'),
                ('10:00', '11:00'),
                ('11:00', '12:00')
            ]
        else:  # check_out
            time_ranges = [
                ('16:00', '17:00'),
                ('17:00', '18:00'),
                ('18:00', '19:00')
            ]
        
        histogram_data = []
        all_times = []
        
        # Collect all arrival times first
        for i in range(days):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime("%Y%m%d")
            csv_file = LOGS_DIR / 'attendance_daily' / f"attendance_{date_str}.csv"
            
            if csv_file.exists():
                try:
                    df = pd.read_csv(csv_file, encoding='utf-8')
                    
                    # Filter by session
                    df = df[df['session'] == session]
                    
                    # Collect times
                    for _, row in df.iterrows():
                        try:
                            timestamp = pd.to_datetime(row['timestamp'])
                            all_times.append(timestamp)
                        except:
                            continue
                except Exception as e:
                    print(f"Error reading histogram data: {e}")
        
        # Count for each time range
        for start_time, end_time in time_ranges:
            count = 0
            for timestamp in all_times:
                hour_str = timestamp.strftime('%H:%M')
                if start_time <= hour_str < end_time:
                    count += 1
            
            histogram_data.append({
                'time_range': f"{start_time}-{end_time}",
                'count': count
            })
        
        # Calculate statistics
        total_count = len(all_times)
        if total_count > 0:
            avg_time = sum([t.hour * 60 + t.minute for t in all_times]) / total_count
            avg_hour = int(avg_time // 60)
            avg_minute = int(avg_time % 60)
            
            earliest = min(all_times)
            latest = max(all_times)
            
            # Find peak hour
            hour_counts = {}
            for t in all_times:
                hour = t.hour
                hour_counts[hour] = hour_counts.get(hour, 0) + 1
            peak_hour = max(hour_counts, key=hour_counts.get) if hour_counts else 0
        else:
            # Return safe default values when no data
            avg_hour = 0
            avg_minute = 0
            earliest = None
            latest = None
            peak_hour = 0
        
        return jsonify({
            'success': True,
            'session': session,
            'days': days,
            'total_records': total_count,
            'statistics': {
                'peak_hour': f"{peak_hour:02d}:00" if total_count > 0 else "N/A",
                'average_arrival': f"{avg_hour:02d}:{avg_minute:02d}" if total_count > 0 else "N/A",
                'earliest': earliest.strftime('%H:%M') if earliest else "N/A",
                'latest': latest.strftime('%H:%M') if latest else "N/A"
            },
            'data': histogram_data
        })
    
    except Exception as e:
        print(f"[ERROR] Arrival time histogram: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/v2/statistics/punctuality-trend')
def get_punctuality_trend():
    """Get punctuality trend (on-time vs late)"""
    try:
        days = request.args.get('days', default=30, type=int)
        session = request.args.get('session', 'check_in')
        
        total_on_time = 0
        total_late = 0
        total_absent = 0
        daily_trend = []
        
        for i in range(days - 1, -1, -1):
            date = datetime.now() - timedelta(days=i)
            date_str = date.strftime("%Y%m%d")
            csv_file = LOGS_DIR / 'attendance_daily' / f"attendance_{date_str}.csv"
            
            day_on_time = 0
            day_late = 0
            
            if csv_file.exists():
                try:
                    df = pd.read_csv(csv_file, encoding='utf-8')
                    
                    # Filter by session
                    df = df[df['session'] == session]
                    
                    day_on_time = len(df[df['status'] == 'on_time'])
                    day_late = len(df[df['status'] == 'late'])
                    
                    total_on_time += day_on_time
                    total_late += day_late
                except Exception as e:
                    print(f"Error reading punctuality data: {e}")
            
            daily_trend.append({
                'date': date.strftime('%Y-%m-%d'),
                'on_time': day_on_time,
                'late': day_late
            })
        
        total = total_on_time + total_late
        
        # Calculate percentages safely - avoid division by zero
        if total > 0:
            on_time_percentage = round((total_on_time / total) * 100, 1)
            late_percentage = round((total_late / total) * 100, 1)
        else:
            on_time_percentage = 0.0
            late_percentage = 0.0
        
        # Calculate trend direction - ensure we have enough data
        trend = "insufficient_data"
        trend_change = 0.0
        
        if len(daily_trend) >= 7:
            recent_week = sum(d['on_time'] for d in daily_trend[-7:])
            previous_week = sum(d['on_time'] for d in daily_trend[-14:-7]) if len(daily_trend) >= 14 else 0
            
            # Avoid division by zero
            if previous_week > 0:
                trend_change = round(((recent_week - previous_week) / previous_week) * 100, 1)
            elif recent_week > 0:
                # If previous was 0 but recent has data, it's improving
                trend_change = 100.0
                trend = "improving"
            else:
                # Both zero
                trend_change = 0.0
                trend = "stable"
            
            # Determine trend only if we calculated a valid change
            if previous_week > 0:
                if trend_change > 5:
                    trend = "improving"
                elif trend_change < -5:
                    trend = "declining"
                else:
                    trend = "stable"
        
        return jsonify({
            'success': True,
            'session': session,
            'days': days,
            'summary': {
                'on_time': total_on_time,
                'late': total_late,
                'total': total,
                'on_time_percentage': on_time_percentage,
                'late_percentage': late_percentage,
                'trend': trend,
                'trend_change': trend_change
            },
            'daily_trend': daily_trend
        })
    
    except Exception as e:
        print(f"[ERROR] Punctuality trend: {str(e)}")
        return jsonify({
           
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# ACTIVITY LOG API ENDPOINTS
# ============================================================================

@app.route('/api/activity-log/recent')
def get_recent_activities():
    """
    Get recent activity log entries
    Query params:
    - limit: Maximum number of entries (default: 50)
    - type: Filter by activity type (optional)
    - category: Filter by category (optional)
    """
    try:
        limit = request.args.get('limit', default=50, type=int)
        activity_type = request.args.get('type', default=None)
        category = request.args.get('category', default=None)
        
        activities = activity_logger.get_recent_activities(
            limit=limit,
            activity_type=activity_type,
            category=category
        )
        
        return jsonify({
            'success': True,
            'data': activities,
            'count': len(activities)
        })
    
    except Exception as e:
        print(f"[ERROR] Get recent activities: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
    

@app.route('/api/activity-log/schedule-changes')
def get_schedule_changes():
    """
    Get schedule change log entries
    Query params:
    - limit: Maximum number of entries (default: 50)
    - type: Filter by activity type (optional)
    """
    try:
        limit = request.args.get('limit', default=50, type=int)
        changes = activity_logger.get_schedule_changes(limit=limit)
        
        return jsonify({
            'success': True,
            'data': changes,
            'count': len(changes)
        })
    
    except Exception as e:
        print(f"[ERROR] Get schedule changes: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/activity-log/settings-changes')
def get_settings_changes():
    """
    Get settings change log entries
    Query params:
    - limit: Maximum number of entries (default: 50)
    """
    try:
        limit = request.args.get('limit', default=50, type=int)
        changes = activity_logger.get_settings_changes(limit=limit)
        
        return jsonify({
            'success': True,
            'data': changes,
            'count': len(changes)
        })
    
    except Exception as e:
        print(f"[ERROR] Get settings changes: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# DEBUGGING & DEVELOPMENT ENDPOINTS
# ============================================================================

@app.route('/api/debug/clear-logs', methods=['POST'])
def clear_logs():
    """Clear all logs and attendance records (for testing)"""
    try:
        # Clear logs directory
        if LOGS_DIR.exists():
            shutil.rmtree(str(LOGS_DIR))
        
        # Recreate directories
        LOGS_DIR.mkdir(exist_ok=True)
        ATTENDANCE_DAILY_DIR.mkdir(exist_ok=True)
        ATTENDANCE_IMAGES_DIR.mkdir(exist_ok=True)
        
        return jsonify({
            'success': True,
            'message': 'Logs and records cleared'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/debug/load-encodings', methods=['POST'])
def api_load_encodings():
    """API endpoint to manually trigger loading of face encodings"""
    try:
        load_encodings()
        return jsonify({
            'success': True,
            'message': 'Face encodings loaded'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/debug/test-email', methods=['POST'])
def test_email():
    """Test email sending (for development)"""
    try:
        # For testing, we'll just return a success message
        return jsonify({
            'success': True,
            'message': 'Test email sent successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/debug/generate-test-data', methods=['POST'])
def generate_test_data():
    """Generate test data (attendance records) for development"""
    try:
        # Generate dummy data
        for i in range(1, 6):
            name = f"Test User {i}"
            attendance_logger.record_attendance(name, confidence=1.0)
        
        return jsonify({
            'success': True,
            'message': 'Test data generated'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# Fallback route for 404 errors
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """404 Not Found handler"""
    return jsonify({
        'success': False,
        'error': 'Not Found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """500 Internal Server Error handler"""
    return jsonify({
        'success': False,
        'error': 'Internal Server Error'
    }), 500

@app.route('/api/camera/rtsp/test', methods=['GET'])
def test_rtsp_connection():
    """Test RTSP connection without starting continuous stream"""
    try:
        rtsp_url = get_rtsp_url()
        print(f"[INFO] Testing RTSP connection to: {rtsp_url}")
        
        # Test with multiple backends
        backends = [
            (cv2.CAP_FFMPEG, "FFmpeg"),
            (cv2.CAP_DSHOW, "DirectShow"),
            (cv2.CAP_ANY, "Any")
        ]
        
        results = []
        for backend, backend_name in backends:
            print(f"[INFO] Testing {backend_name} backend...")
            cap = cv2.VideoCapture(rtsp_url, backend)
            # Note: CAP_PROP_TIMEOUT not available in all OpenCV versions
            
            if cap.isOpened():
                # Try to read a frame
                ret, frame = cap.read()
                cap.release()
                
                if ret and frame is not None:
                    results.append({
                        'backend': backend_name,
                        'success': True,
                        'frame_size': f"{frame.shape[1]}x{frame.shape[0]}",
                        'message': 'Connection successful'
                    })
                    print(f"[OK] {backend_name} backend: Connection successful")
                else:
                    results.append({
                        'backend': backend_name,
                        'success': False,
                        'message': 'Opened but failed to read frame'
                    })
                    print(f"[WARN] {backend_name} backend: Opened but failed to read frame")
            else:
                cap.release()
                results.append({
                    'backend': backend_name,
                    'success': False,
                    'message': 'Failed to open'
                })
                print(f"[FAIL] {backend_name} backend: Failed to open")
        
        # Check if any backend succeeded
        any_success = any(r['success'] for r in results)
        
        return jsonify({
            'success': any_success,
            'rtsp_url': rtsp_url,
            'results': results,
            'opencv_version': cv2.__version__,
            'opencv_build_info': cv2.getBuildInformation().split('\n')[:20]  # First 20 lines
        })
    
    except Exception as e:
        print(f"[ERROR] RTSP test error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/camera/rtsp/stream')
def rtsp_mjpeg_stream():
    """MJPEG stream endpoint - OPTIMIZED like simple server"""
    def generate():
        """Generator for MJPEG stream with controlled frame rate"""
        while True:
            with rtsp_frame_lock:
                if rtsp_latest_frame is None:
                    time.sleep(0.01)
                    continue
                
                frame = rtsp_latest_frame.copy()
            
            # Encode to JPEG with quality 85 (same as simple server)
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            
            if not ret:
                continue
            
            # Yield frame in multipart format
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            
            # ✅ CRITICAL: Add delay to control frame rate (30 FPS = ~33ms)
            # Without this, browser can't keep up and shows black screen!
            time.sleep(0.033)
    
    return Response(generate(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # For development, enable debug mode and CORS
    app.run(host='0.0.0.0', port=5000, debug=True)