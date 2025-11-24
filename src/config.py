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
PROCESS_EVERY_N_FRAMES = 10  # Process face recognition every N frames (higher = faster FPS, lower accuracy)
FACE_DETECTION_SCALE = 0.20  # Scale down factor for face detection (0.20 = 1/5 size, smaller = faster)
USE_CNN_MODEL = False  # Use CNN model for detection (True = more accurate but slower, False = faster HOG model)

# Recognition Parameters
FRAME_REQUIRED = 5  # Minimum consecutive frames for attendance confirmation
TOLERANCE = 0.55  # Face recognition tolerance (lower = stricter, higher = more lenient)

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
