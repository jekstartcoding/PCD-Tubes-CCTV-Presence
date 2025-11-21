# Face Detection & Recognition System

Sistem Face Detection dan Recognition menggunakan **YOLOv8n-face** untuk deteksi wajah dan **DeepFace/InsightFace** untuk face embedding & recognition. Sistem ini mendukung **Webcam**, **CCTV/RTSP streaming**, dan **Continuous Monitoring** dengan auto-logging untuk kebutuhan absensi dan security monitoring.

## 📚 Dokumentasi

- **[PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md)** - 📘 Panduan penggunaan lengkap step-by-step (WAJIB BACA!)
- **README.md** (file ini) - 🚀 Overview, instalasi cepat, dan referensi API

## 🚀 Features

### Core Features
- ✅ **Face Detection** - YOLOv8-face untuk deteksi wajah cepat dan akurat
- ✅ **Face Recognition** - DeepFace/InsightFace dengan auto-backend detection
- ✅ **Face Registration** - Sistem registrasi dengan struktur per-person folder
- ✅ **REST API** - FastAPI dengan dokumentasi interaktif (Swagger UI)
- ✅ **SQLite Database** - Lightweight database untuk menyimpan embeddings
- ✅ **Multiple Face Detection** - Deteksi dan recognize multiple faces dalam 1 frame
- ✅ **Batch Registration** - Register banyak wajah sekaligus dari folder

### Advanced Features
- ✅ **Webcam Support** - Live camera dengan auto camera selection
- ✅ **CCTV/RTSP Integration** - Support IP camera dan CCTV streaming
- ✅ **Continuous Monitoring** - Auto face recognition dengan interval configurable
- ✅ **Automatic Logging** - Log semua deteksi dengan timestamp (JSON & CSV)
- ✅ **Video Recording** - Optional video recording dengan face annotation
- ✅ **Summary Reports** - Statistik lengkap per session dan per person
- ✅ **Log Viewer** - Interactive dan CLI tool untuk analisis log
- ✅ **Attendance Export** - Export data kehadiran ke CSV untuk reporting

### Management Tools
- 📂 Dataset reorganization (per-person folder structure)
- 🔧 System health check and diagnostics
- 📸 Camera detection and testing utilities
- 🎥 RTSP/CCTV configuration and testing tools
- 📊 Interactive menu client untuk semua operasi

## 📋 Requirements

- **Python 3.10+** (3.12 recommended)
- **CUDA** (optional, untuk GPU acceleration)
- **Webcam** atau **IP Camera/CCTV** (optional, untuk live capture)

## 🔧 Installation

### Quick Install (Windows)

```powershell
# 1. Clone atau navigasi ke folder project
cd "c:\My Assignment\Kampus\Semester 5\Pengolahan Citra Digital\Praktik\Pertemuan 16 (EAS)\CCTV-Absensi"

# 2. Buat virtual environment
python -m venv venv

# 3. Aktifkan virtual environment
.\venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements-windows.txt

# 5. Download models (otomatis)
python download_models.py

# 6. Verify installation
python check_system.py
```

**Troubleshooting Windows:**
- Jika ada error "running scripts is disabled", jalankan:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```
- Jika InsightFace gagal install, sistem akan otomatis gunakan DeepFace (sudah cukup bagus)
- Lihat **[PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md)** untuk troubleshooting detail

### Manual Install (All Platforms)

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 3. Install dependencies
# Windows:
pip install -r requirements-windows.txt
# Linux/macOS:
pip install -r requirements.txt

# 4. Download models
python download_models.py
```

## 📁 Struktur Folder Dataset

Sistem menggunakan struktur **per-folder per-person** untuk kemudahan management:

```
data/
└── registered_faces/
    ├── fadilah_akbar/
    │   ├── fadilah_akbar_001.jpg
    │   ├── fadilah_akbar_002.jpg
    │   └── fadilah_akbar_003.jpg
    ├── john_doe/
    │   ├── john_doe_001.jpg
    │   └── john_doe_002.jpg
    └── jane_smith/
        ├── jane_smith_001.jpg
        ├── jane_smith_002.jpg
        └── jane_smith_003.jpg
```

**Keuntungan struktur ini:**
- ✅ Mudah manage foto per orang
- ✅ Mendukung multiple foto per orang (meningkatkan akurasi)
- ✅ Folder name = nama orang yang akan terdeteksi
- ✅ File naming terstruktur dan konsisten

### Reorganisasi Dataset (Jika Punya Struktur Lama)

Jika sudah punya foto dengan struktur lama (semua file di root folder):

```bash
# Preview perubahan terlebih dahulu
python reorganize_faces.py

# Setelah yakin, eksekusi reorganisasi
python reorganize_faces.py --execute
```

### Batch Registration

Setelah struktur folder siap, register semua wajah sekaligus:

```bash
# Pastikan API server running terlebih dahulu
# Di terminal pertama:
uvicorn app.main:app --reload

# Di terminal kedua, jalankan batch register
python batch_register_folders.py
```

Script akan otomatis:
- Scan semua folder di `data/registered_faces/`
- Register semua foto ke database
- Menampilkan progress dan summary

## 🏃 Running the Application

### 1. Check System Status

Sebelum mulai, verifikasi semua requirement terpenuhi:

```bash
python check_system.py
```

Output akan menampilkan:
- ✅ Status packages terinstall
- ✅ Status models tersedia
- ✅ Status dataset
- ✅ Status database
- ✅ Backend yang digunakan (DeepFace/InsightFace)

### 2. Start API Server

```bash
# Metode 1: Menggunakan PowerShell script (Windows)
.\run.ps1

# Metode 2: Manual dengan uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API akan berjalan di: `http://localhost:8000`

Verifikasi server running:
- Browser: `http://localhost:8000/api/health`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 3. Register Dataset (Jika Sudah Ada Foto)

```bash
# Di terminal baru (server harus tetap running)
python batch_register_folders.py
```

### 4. Gunakan Interactive Client

```bash
# Interactive menu untuk semua operasi
python example_client.py

# Dengan specific camera
python example_client.py --camera 1

# Test camera sebelum menggunakan
python example_client.py --test 0
```

## 📝 Usage Guide

### Interactive Client (Recommended untuk Pemula)

Client menyediakan menu interaktif untuk semua operasi:

```bash
python example_client.py
```

**Menu Options:**
1. **Register face from webcam** - Ambil foto dari kamera untuk registrasi
2. **Recognize face from webcam** - Kenali wajah dari kamera live
3. **Detect face from webcam** - Hanya detect wajah tanpa recognize
4. **Test endpoints** - Test API health dan koneksi
5. **Select camera** - Pilih kamera yang akan digunakan
6. **Test camera** - Preview kamera sebelum digunakan
7. **Configure RTSP/CCTV** - Setup CCTV/RTSP credentials
8. **Test RTSP connection** - Test koneksi ke CCTV
9. **Register face from CCTV** - Register wajah dari CCTV stream
10. **Recognize face from CCTV** - Kenali wajah dari CCTV stream
11. **Start continuous monitoring (Webcam)** - Mode monitoring otomatis dengan webcam
12. **Start continuous monitoring (CCTV)** - Mode monitoring otomatis dengan CCTV
13. **View monitoring logs** - Analisis log hasil monitoring
14. **Exit**

### Webcam Usage

#### 1. Camera Selection

```bash
# Detect semua kamera tersedia
python detect_cameras.py

# Test specific camera
python quick_camera_test.py 0  # Test camera 0
python quick_camera_test.py 1  # Test camera 1

# Run client dengan specific camera
python example_client.py --camera 1
```

**Tips:**
- Laptop biasanya: Camera 0 = external USB, Camera 1 = built-in
- Gunakan `detect_cameras.py` untuk melihat semua kamera tersedia
- Pilih kamera via menu option 11 jika camera default tidak bekerja
- Continuous monitoring (option 8) akan menggunakan camera yang sudah dipilih

#### 2. Register Face dari Webcam

```bash
# Via interactive client (option 1)
python example_client.py

# Output:
# 📷 Opening camera 0...
# ✅ Camera opened successfully!
# ✅ Face registered successfully!
#    ID: 123
#    Name: fadilah_akbar
#    Confidence: 0.95
```

#### 3. Recognize Face dari Webcam

```bash
# Via interactive client (option 2)
python example_client.py

# Real-time recognition dengan:
# - Bounding box hijau untuk known faces
# - Bounding box merah untuk unknown faces
# - Nama dan confidence score
# - Press 'q' untuk quit
```

### CCTV/RTSP Usage

#### 1. Configure RTSP Settings

Edit file `rtsp_config.py`:

```python
# RTSP/CCTV Configuration
USER = "admin"              # ONVIF username
PASSWORD = "yourpassword"   # ONVIF password
IP = "192.168.1.100"       # Camera IP address
PORT = "8554"              # RTSP port (default: 554 atau 8554)
CHANNEL = "101"            # Channel number

# Auto-generated RTSP URL:
# rtsp://admin:yourpassword@192.168.1.100:8554/Streaming/Channels/101
```

#### 2. Test CCTV Connection

```bash
# Test langsung
python test_cctv.py

# Atau via interactive client (option 8)
python example_client.py
```

Output:
```
📡 Connecting to RTSP: rtsp://admin:***@192.168.1.100:8554/Streaming/Channels/101
✅ Connected successfully!
Resolution: 1920x1080
FPS: 25.0
Press 'q' to quit...
```

#### 3. Register & Recognize dari CCTV

Via interactive client:
- **Option 9** - Register face from CCTV
- **Option 10** - Recognize face from CCTV

### Continuous Monitoring (Auto-Logging)

Mode monitoring otomatis untuk absensi dan security. Sistem akan:
- ✅ Otomatis recognize faces setiap N detik
- ✅ Log semua deteksi dengan timestamp
- ✅ Export ke JSON dan CSV
- ✅ Generate summary report
- ✅ Optional: record video dengan annotasi

#### 1. Monitoring dengan Webcam

```bash
# Menggunakan interactive client (option 11)
python example_client.py

# Atau langsung via command line
python cctv_monitor.py --source webcam --camera 0 --interval 2.0

# Dengan video recording
python cctv_monitor.py --source webcam --save-video

# Headless mode (no display window, untuk server)
python cctv_monitor.py --source webcam --no-video
```

#### 2. Monitoring dengan CCTV

```bash
# Via interactive client (option 12)
python example_client.py

# Atau langsung via command line
python cctv_monitor.py --source rtsp --interval 3.0

# Dengan video recording
python cctv_monitor.py --source rtsp --save-video --interval 5.0
```

#### 3. Command Line Options

```bash
python cctv_monitor.py [OPTIONS]

Options:
  --source TEXT         Video source: 'webcam' or 'rtsp' (default: webcam)
  --camera INTEGER      Camera index for webcam (default: 0)
  --api-url TEXT        Face recognition API URL (default: http://localhost:8000)
  --interval FLOAT      Recognition interval in seconds (default: 3.0)
  --save-video          Save video recording with annotations
  --no-video            Headless mode - no video display (untuk server)
```

#### 4. Monitoring Output

Selama monitoring, akan muncul:
```
🔄 CONTINUOUS MONITORING ACTIVE
Source: Webcam 0
Recognition Interval: 3.0s
Logs: logs/monitor_cam0_20250126_143022.json

Session Time: 00:05:32
Total Detections: 45
Unique Persons: 3
Unknown: 2

✅ fadilah_akbar (0.92) at 14:30:45
✅ john_doe (0.88) at 14:31:02
❌ Unknown person at 14:31:15

Press 'q' to stop monitoring...
```

#### 5. Log Files Generated

```
logs/
├── monitor_cam0_20250126_143022.json      # Detailed log (JSON)
├── monitor_cam0_20250126_143022.csv       # Attendance CSV
└── monitor_cam0_20250126_143022.mp4       # Video (if --save-video)
```

**JSON Log Structure:**
```json
{
  "session_id": "20250126_143022",
  "source": "webcam",
  "camera_index": 0,
  "start_time": "2025-01-26T14:30:22",
  "end_time": "2025-01-26T14:36:15",
  "duration_seconds": 353,
  "total_detections": 45,
  "unique_persons": 3,
  "detections": [
    {
      "timestamp": "2025-01-26T14:30:45",
      "name": "fadilah_akbar",
      "confidence": 0.92,
      "status": "recognized"
    }
  ]
}
```

**CSV Structure:**
```csv
timestamp,name,confidence,status
2025-01-26 14:30:45,fadilah_akbar,0.92,recognized
2025-01-26 14:31:02,john_doe,0.88,recognized
2025-01-26 14:31:15,Unknown,0.00,unknown
```

### Log Viewer & Analysis

#### 1. Interactive Log Viewer

```bash
# Via interactive client (option 13)
python example_client.py

# Atau langsung
python view_logs.py
```

Menu options:
1. **View summary** - Statistik lengkap per session
2. **View per-person details** - Detail per orang (first/last seen, frequency)
3. **View timeline** - Timeline kronologis deteksi
4. **View statistics** - Statistik lengkap (rate, distribution, dll)
5. **Export to CSV** - Export attendance data
6. **Back to log selection**

#### 2. Command Line Log Viewer

```bash
# List all logs
python view_logs.py --list

# View specific log
python view_logs.py --log logs/monitor_cam0_20250126_143022.json --summary

# Export to CSV
python view_logs.py --log logs/monitor_cam0_20250126_143022.json --export attendance_report.csv
```

#### 3. Example Output

**Summary:**
```
📊 MONITORING SESSION SUMMARY
Session ID: 20250126_143022
Start: 2025-01-26 14:30:22
End: 2025-01-26 14:36:15
Duration: 0h 5m 53s

📊 Statistics:
Total Frames: 1,547
Total Detections: 45
Unique Persons: 3
Unknown Detections: 2
Detection Rate: 2.91%
```

**Per-Person Details:**
```
👤 PERSON DETAILS

fadilah_akbar (25 detections)
  First seen: 14:30:45
  Last seen: 14:36:10
  Total time: 5m 25s
  Avg confidence: 0.91

john_doe (18 detections)
  First seen: 14:31:02
  Last seen: 14:35:50
  Total time: 4m 48s
  Avg confidence: 0.87
```

## 📚 API Documentation

Setelah server berjalan, akses dokumentasi API di:
- **Swagger UI**: `http://localhost:8000/docs` (Interactive API testing)
- **ReDoc**: `http://localhost:8000/redoc` (Beautiful API docs)

## 🔌 API Endpoints

**📌 Penting:** Semua endpoint API menggunakan prefix `/api/`

### Health Check
```
GET /api/health           - Check API status
GET /                     - Welcome message
```

### Face Detection
```
POST /api/detect          - Detect faces in image
POST /api/detect/base64   - Detect from base64 image
```

### Face Registration
```
POST /api/register        - Register new face (file upload)
POST /api/register/base64 - Register from base64 image
```

### Face Recognition
```
POST /api/recognize       - Recognize face in image
POST /api/recognize/base64    - Recognize from base64
POST /api/recognize/multiple  - Multiple faces detection
```

### Face Management
```
GET /api/faces            - Get all registered faces
GET /api/faces/{id}       - Get face by ID
DELETE /api/faces/{id}    - Delete face
GET /api/faces/count      - Count faces
```

### Example API Requests

#### Using cURL

**Register Face:**
```bash
curl -X POST "http://localhost:8000/api/register" \
  -F "name=John Doe" \
  -F "file=@path/to/image.jpg"
```

**Recognize Face:**
```bash
curl -X POST "http://localhost:8000/api/recognize" \
  -F "file=@path/to/test_image.jpg"
```

**Detect Faces:**
```bash
curl -X POST "http://localhost:8000/api/detect" \
  -F "file=@path/to/image.jpg"
```

**Get All Registered Faces:**
```bash
curl -X GET "http://localhost:8000/api/faces"
```

#### Using Python Requests

```python
import requests

# Register face
with open("photo.jpg", "rb") as f:
    files = {"file": f}
    data = {"name": "John Doe"}
    response = requests.post("http://localhost:8000/api/register", files=files, data=data)
    print(response.json())

# Recognize face
with open("test.jpg", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:8000/api/recognize", files=files)
    print(response.json())
```

## 🗂️ Project Structure

```
cctv-absensi/
│
├── app/                              # Main application
│   ├── main.py                       # FastAPI entry point
│   ├── api/                          # API endpoints
│   │   ├── register.py               # Face registration endpoints
│   │   ├── recognize.py              # Face recognition endpoints
│   │   ├── detect.py                 # Face detection endpoints
│   │   ├── faces.py                  # Face management endpoints
│   │   └── health.py                 # Health check endpoints
│   ├── core/                         # Core configuration
│   │   ├── config.py                 # App configuration
│   │   └── logger.py                 # Logging configuration
│   ├── services/                     # Business logic
│   │   ├── face_detector.py          # YOLOv8 face detection
│   │   ├── face_embedder.py          # DeepFace/InsightFace embedding
│   │   └── face_service.py           # Main face service orchestrator
│   ├── db/                           # Database layer
│   │   ├── database.py               # Database connection
│   │   ├── models.py                 # SQLAlchemy models
│   │   └── repository.py             # Database operations
│   └── utils/                        # Utilities
│       ├── image_utils.py            # Image processing utilities
│       └── similarity.py             # Similarity calculation
│
├── data/                             # Data storage
│   ├── registered_faces/             # Registered face images (per-person folders)
│   ├── db.sqlite3                    # SQLite database
│   └── logs/                         # Monitoring logs (JSON, CSV, videos)
│
├── models/                           # AI models
│   ├── yolov8n-face.pt              # YOLOv8 face detection model
│   └── insightface/                  # InsightFace models (auto-downloaded)
│
├── logs/                             # Monitoring logs
│   ├── monitor_*.json                # Detailed logs
│   ├── monitor_*.csv                 # Attendance CSV
│   └── monitor_*.mp4                 # Video recordings (optional)
│
├── batch_register_folders.py        # Batch registration script
├── reorganize_faces.py               # Dataset reorganization tool
├── rename_files_in_folders.py       # File renaming utility
├── check_system.py                   # System health checker
├── example_client.py                 # Interactive client (main interface)
├── test_endpoints.py                 # API endpoint tester
├── restart_server.py                 # Server restart utility
├── detect_cameras.py                 # Camera detection tool
├── quick_camera_test.py              # Quick camera test
├── test_cctv.py                      # CCTV connection tester
├── rtsp_config.py                    # RTSP/CCTV configuration
├── cctv_monitor.py                   # Continuous monitoring script
├── view_logs.py                      # Log viewer and analyzer
├── download_models.py                # Model downloader
├── run.ps1                           # Server start script (Windows)
├── requirements.txt                  # Dependencies (Linux/macOS)
├── requirements-windows.txt          # Dependencies (Windows)
├── README.md                         # This file
└── PANDUAN_LENGKAP.md               # Complete usage guide (Indonesian)
```

## ⚙️ Configuration

Edit konfigurasi di `app/core/config.py` atau buat file `.env`:

```env
# Face Recognition Settings
RECOGNITION_THRESHOLD=0.6
DETECTION_CONFIDENCE=0.5

# API Settings
API_PORT=8000
API_HOST=0.0.0.0

# Database
DATABASE_URL=sqlite:///data/db.sqlite3

# Paths
MODELS_DIR=models
DATA_DIR=data
REGISTERED_FACES_DIR=data/registered_faces
```

## 📊 Performance

- **Face Detection**: < 40ms per frame
- **Face Embedding**: < 25ms per face
- **Recognition** (1000 faces): < 10ms
- **API Response Time**: < 100ms (typical)

**Optimization Tips:**
- Use GPU (CUDA) for better performance
- Lower detection confidence for faster detection (trade-off: accuracy)
- Use lower resolution images for faster processing
- Batch register faces beforehand untuk recognition lebih cepat

## 🛠️ Troubleshooting

### Model tidak ditemukan
```bash
# Download models manually
python download_models.py
```

Model akan disimpan di:
- YOLOv8: `models/yolov8n-face.pt`
- InsightFace: `~/.insightface/models/`

### Camera tidak terdeteksi

```bash
# Detect available cameras
python detect_cameras.py

# Test specific camera
python quick_camera_test.py 0
python quick_camera_test.py 1

# Use different camera index
python example_client.py --camera 1
```

**Tips:**
- Pastikan camera tidak digunakan aplikasi lain
- Coba camera index berbeda (0, 1, 2, ...)
- Restart camera atau laptop

### RTSP/CCTV tidak konek

1. **Verify RTSP URL:**
   ```bash
   python test_cctv.py
   ```

2. **Check configuration** di `rtsp_config.py`:
   - Username/password benar
   - IP address benar
   - Port benar (554 atau 8554)
   - Channel benar (101, 102, dll)

3. **Test dengan VLC Player:**
   - Open Network Stream: `rtsp://user:pass@ip:port/path`
   - Jika tidak bisa di VLC, berarti ada masalah di CCTV/network

4. **Common Issues:**
   - Firewall blocking RTSP port
   - Camera tidak support RTSP
   - Wrong credentials
   - Network unreachable

### Database error

```bash
# Database akan auto-create jika belum ada
# Lokasi: data/db.sqlite3

# Untuk reset database, hapus file:
rm data/db.sqlite3

# Kemudian restart server, database baru akan dibuat
```

### Import error / Package tidak ditemukan

```bash
# Reinstall dependencies
pip install -r requirements-windows.txt  # Windows
pip install -r requirements.txt          # Linux/macOS

# Atau install specific package
pip install fastapi
pip install ultralytics
pip install deepface
```

### InsightFace gagal install (Windows)

System akan otomatis fallback ke DeepFace. Tidak masalah, DeepFace sudah cukup bagus.

Jika tetap ingin install InsightFace:
```bash
# Install Visual C++ Build Tools terlebih dahulu
# Download dari: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Kemudian:
pip install insightface --no-build-isolation
```

### Recognition tidak akurat

1. **Gunakan foto berkualitas baik:**
   - Resolusi minimal 640x480
   - Wajah frontal
   - Pencahayaan baik
   - Tidak blur

2. **Register multiple foto per orang** (3-5 foto):
   - Berbeda ekspresi
   - Berbeda pencahayaan
   - Berbeda angle (sedikit)

3. **Adjust threshold** di `app/core/config.py`:
   ```python
   RECOGNITION_THRESHOLD = 0.5  # Lower = more lenient (default: 0.6)
   ```

4. **Re-register dengan foto lebih baik**

### API server tidak bisa diakses

```bash
# Check server running
curl http://localhost:8000/api/health

# Check port tidak bentrok
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/macOS

# Gunakan port berbeda
uvicorn app.main:app --reload --port 8001
```

### Monitoring log tidak tersimpan

```bash
# Pastikan folder logs ada
mkdir logs

# Check permissions
# Pastikan aplikasi punya write access ke folder logs/
```

## 🎯 Use Cases

### 1. Absensi Kelas/Kantor
- Setup kamera di pintu masuk
- Continuous monitoring mode
- Auto-log semua yang masuk
- Export ke CSV untuk laporan

### 2. Security Monitoring
- Setup CCTV monitoring
- Continuous monitoring 24/7
- Alert jika unknown person detected
- Video recording untuk audit trail

### 3. Event Check-in
- Setup kamera di registration desk
- Manual recognition (tidak continuous)
- Instant feedback ke attendee
- Export attendance report

### 4. Access Control
- Integrate dengan door lock
- Face recognition sebelum unlock
- Log semua access attempts
- Audit trail lengkap

## 🔐 Security Considerations

- **Database**: SQLite file-based, pastikan file permissions proper
- **API**: Consider adding authentication (JWT, API key) untuk production
- **RTSP**: Use strong password untuk CCTV credentials
- **Network**: Use VPN atau network isolation untuk production
- **Data Privacy**: Comply dengan GDPR/local regulations untuk face data storage

## 🐳 Docker (Optional)

```bash
# Build image
docker build -t face-recognition-api .

# Run container
docker run -p 8000:8000 -v $(pwd)/data:/app/data face-recognition-api

# Dengan GPU support
docker run --gpus all -p 8000:8000 -v $(pwd)/data:/app/data face-recognition-api
```

## 📄 License

MIT License

## 👨‍💻 Author

Dibuat untuk tugas Pengolahan Citra Digital

---

## 📚 Quick Reference

### Common Commands

```bash
# Start server
.\run.ps1  # Windows
uvicorn app.main:app --reload  # Manual

# Interactive client
python example_client.py

# System check
python check_system.py

# Camera tools
python detect_cameras.py
python quick_camera_test.py 0

# CCTV tools
python test_cctv.py
# Edit rtsp_config.py untuk configuration

# Monitoring
python cctv_monitor.py --source webcam --interval 2.0
python cctv_monitor.py --source rtsp --save-video

# View logs
python view_logs.py

# Dataset management
python reorganize_faces.py --execute
python batch_register_folders.py
```

### File Structure

- **data/registered_faces/** - Your face dataset (per-person folders)
- **data/db.sqlite3** - Database
- **logs/** - Monitoring logs (JSON, CSV, videos)
- **models/** - AI models
- **app/** - Main application code

### Important Notes

1. **Always start API server first** before running scripts
2. **Use per-person folder structure** untuk dataset
3. **Multiple photos per person** = better accuracy
4. **Test camera/CCTV connection** before using
5. **Check logs/ folder** for monitoring results

---

**Happy Coding! 🚀**

**Untuk panduan lengkap step-by-step, baca [PANDUAN_LENGKAP.md](PANDUAN_LENGKAP.md)**
