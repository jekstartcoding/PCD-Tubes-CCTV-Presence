# Configuration file for Face Recognition Attendance System

# Video Source Configuration
# RTSP URL Examples:
# - Hikvision: rtsp://username:password@IP:554/Streaming/Channels/101
# - Dahua: rtsp://username:password@IP:554/cam/realmonitor?channel=1&subtype=0
# - Generic: rtsp://IP:554/stream1
RTSP_URL = "rtsp://admin:admin@192.168.137.94:8554/Streaming/Channels/101"

# VIDEO_SOURCE options:
# - 0, 1, 2, etc. for camera index (0=default webcam, 1=second camera)
# - RTSP_URL for CCTV/IP Camera
# - Custom RTSP string: "rtsp://admin:password@192.168.1.100:554/stream1"
VIDEO_SOURCE = 0  # Change to RTSP_URL to use CCTV

# Performance Optimization Settings
# TIPS untuk meningkatkan FPS:
# 1. Naikkan PROCESS_EVERY_N_FRAMES (2-5 untuk balance, 1 untuk max accuracy)
# 2. Turunkan FACE_DETECTION_SCALE (0.25-0.35 untuk speed, 0.5 untuk accuracy)
# 3. GPU mode hanya mempercepat detection, encoding tetap CPU-bound (~20 FPS max)

PROCESS_EVERY_N_FRAMES = 2   # Process every 2 frames (balance speed & accuracy)
                              # 1 = every frame (slowest, most accurate)
                              # 2 = skip 1 frame (2x faster, still good)
                              # 3 = skip 2 frames (3x faster, acceptable)
                              # 5+ = skip 4+ frames (fast but may miss faces)

FACE_DETECTION_SCALE = 0.30  # Scale for face detection (0.30 = 1/3 size)
                              # Smaller = faster but less accurate
                              # 0.20 = very fast, may miss small faces
                              # 0.30 = balanced (recommended)
                              # 0.50 = accurate but slower

USE_CNN_MODEL = False  # Use CNN model for detection (True = more accurate but slower, False = faster HOG model)

# GPU Acceleration Settings (NEW!)
USE_GPU = False  # Enable GPU-accelerated face detection (requires mediapipe)
# Detection methods:
# - "dlib_hog": CPU-based HOG detector (default, fast but less accurate)
# - "dlib_cnn": CNN detector (more accurate, requires CUDA for GPU)
# - "mediapipe": MediaPipe detector (fastest, works on all GPUs, RECOMMENDED)
# - "yolo": YOLO detector (ultra-fast, requires ultralytics package)
DETECTION_METHOD = "dlib_hog"  # Change to "mediapipe" for GPU acceleration

# Recognition Parameters
FRAME_REQUIRED = 10  # Minimum consecutive frames for attendance confirmation
                     # Higher = more reliable, less false positives
                     # 5 = quick but may have false positives
                     # 10 = balanced (recommended)
                     # 15+ = very strict

TOLERANCE = 0.40  # Face recognition tolerance (lower = stricter, higher = more lenient)
                  # CRITICAL: Controls false positive rate!
                  # 0.35 = very strict (may reject genuine faces)
                  # 0.40 = strict (RECOMMENDED - prevents false positives)
                  # 0.45 = balanced
                  # 0.50 = lenient
                  # 0.55+ = too lenient (causes false positives!)

# Advanced Recognition Settings
MIN_CONFIDENCE = 0.55  # Minimum confidence score (1 - distance)
                       # Only accept recognition if confidence > this value
                       # Higher = fewer false positives
                       # 0.60 = lenient, 0.65 = balanced, 0.70 = strict

# File Paths
DATASET_PATH = "dataset"
ENCODINGS_PATH = "encodings/encodings.pkl"
ATTENDANCE_LOG = "logs/attendance.csv"

# Display Settings
DISPLAY_SCALE = 0.5  # Scale factor for display (0.5 = 50% of original size)
BBOX_COLOR = (0, 255, 0)  # Green bounding box
TEXT_COLOR = (255, 255, 255)  # White text
FONT_SCALE = 0.6
FONT_THICKNESS = 2

# Video Stream Settings
RECONNECT_DELAY = 2  # seconds
MAX_RECONNECT_ATTEMPTS = 5

# Attendance Settings
ATTENDANCE_COOLDOWN = 300  # seconds (5 minutes) before allowing re-attendance
