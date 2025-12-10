# 🎯 Face Recognition Attendance System

Sistem absensi otomatis berbasis face recognition dengan **Auto-Detection**, **Gesture Control**, dan **Anti-Spoofing**. Mendukung webcam, RTSP CCTV, dan web dashboard dengan real-time updates.

## 🎉 NEW: RTSP MJPEG Streaming Upgrade! ⚡

**Major Performance Upgrade** - RTSP streaming kini 3x lebih cepat dan stabil!

✅ **200-300% Faster** - From 5-10 FPS → 20-30 FPS  
✅ **70% Less CPU** - From 60-80% → 20-30%  
✅ **No Memory Leaks** - Stable memory usage  
✅ **75% Lower Latency** - < 200ms response  
✅ **Rock Solid** - No crashes or freezes  

**Quick Start**: See [RTSP_QUICK_START.md](RTSP_QUICK_START.md)  
**Full Docs**: See [RTSP_DOCUMENTATION_INDEX.md](RTSP_DOCUMENTATION_INDEX.md)

## ✨ Key Features

### 🖥️ Web Dashboard (NEW v2.0)

- ✅ **Auto Face Detection** - Continuous monitoring setiap 500ms
- ✅ **Gesture Control** - High-five gesture untuk trigger attendance (contactless)
- ✅ **Real-time Bounding Boxes** - Tampilkan nama + confidence di video feed
- ✅ **3 Detik Cooldown** - Auto-refresh setelah record attendance
- ✅ **Settings Page** - Admin configure operation hours & anti-spoofing
- ✅ **Live Statistics** - Dashboard dengan metrics dan charts
- ✅ **Socket.IO Real-time** - Update instant ke semua clients

### 🔐 Security

- ✅ **Anti-Spoofing** - Blink detection (MediaPipe Face Mesh)
- ✅ **Liveness Check** - Mencegah foto/video spoofing
- ✅ **Gesture Verification** - Hand gesture sebagai layer tambahan

### 💻 Desktop App

- ✅ **High Performance** - 25-30 FPS dengan GPU acceleration
- ✅ **RTSP Support** - Connect ke CCTV
- ✅ **Multi-mode** - Development, Performance, Production

## 🚀 Quick Start

### 1. Instalasi Dependencies

```bash
pip install -r requirements.txt
```

**Note:** Jika mengalami masalah dengan `dlib`, install Microsoft Visual C++ Build Tools terlebih dahulu.

### 2. Persiapan Dataset

Buat folder untuk setiap orang di dalam direktori `dataset/`:

```
dataset/
├── Joko/
│   ├── 1.jpg
│   ├── 2.jpg
│   └── 3.jpg
├── Ani/
│   ├── 1.jpg
│   └── 2.jpg
└── Budi/
    └── 1.jpg
```

**Tips Dataset:**

- Minimal 1 foto per orang (disarankan 2-3 foto)
- Foto wajah jelas, menghadap kamera
- Resolusi minimal 300x300 pixel
- Format: JPG, JPEG, PNG, atau BMP

### 3. Generate Face Encodings

```bash
python src/build_encodings.py
```

Output:

```
=== Face Recognition Encoding Builder ===
Dataset path: dataset
Output path: encodings/encodings.pkl

Found 3 images for Joko
  Processing: 1.jpg
    ✓ Encoding generated for Joko
  Processing: 2.jpg
    ✓ Encoding generated for Joko

Saving 5 encodings...
✓ Encodings saved to encodings/encodings.pkl

Summary:
  Total encodings: 5
  Unique people: 3
    Joko: 3 encoding(s)
    Ani: 1 encoding(s)
    Budi: 1 encoding(s)
```

### 4. Jalankan Sistem Absensi

```bash
python src/main.py
```

## ⚙️ Konfigurasi

Edit `src/config.py` untuk menyesuaikan pengaturan:

```python
# Video Source
VIDEO_SOURCE = 0  # 0 untuk webcam, atau gunakan RTSP_URL
RTSP_URL = "rtsp://192.168.137.84:8554/Streaming/Channels/101"

# Recognition Parameters
FRAME_REQUIRED = 5     # Minimum frame berturut-turut
TOLERANCE = 0.6        # Threshold pengenalan (0.4 = ketat, 0.8 = longgar)

# Display Settings
DISPLAY_SCALE = 0.5    # Skala tampilan (0.5 = 50% ukuran asli)
```

## 🎮 Kontrol Keyboard

Saat sistem berjalan:

| Key     | Fungsi                     |
| ------- | -------------------------- |
| `q`     | Quit/Keluar                |
| `r`     | Reset consecutive counters |
| `s`     | Show attendance summary    |
| `e`     | Export attendance report   |
| `SPACE` | Pause/Resume               |

## 📊 Output

### Attendance Log

File: `logs/attendance.csv`

```csv
timestamp,name
2025-01-21 09:02:11,Joko
2025-01-21 09:03:45,Ani
2025-01-21 09:15:22,Budi
```

### Console Output

```
✓ Loaded 5 encodings for 3 people
  Known people: ['Joko', 'Ani', 'Budi']
✓ Video stream connected successfully

🎉 ATTENDANCE RECORDED: Joko
✓ Attendance recorded: Joko at 09:02:11
```

## 🎯 Cara Kerja Sistem

1. **Face Detection**: Deteksi wajah menggunakan `face_recognition`
2. **Face Encoding**: Generate 128-dimensional embedding
3. **Face Recognition**: Bandingkan dengan database encoding
4. **Consecutive Verification**: Wajah harus muncul 5 frame berturut-turut
5. **Attendance Logging**: Catat kehadiran ke CSV setelah verifikasi

## 🔧 Command Line Options

```bash
# Paksa gunakan webcam
python src/main.py --webcam

# Gunakan RTSP URL custom
python src/main.py --rtsp "rtsp://192.168.1.100:554/stream"

# Ubah tolerance
python src/main.py --tolerance 0.5

# Ubah required frames
python src/main.py --frames 3
```

## 🐛 Troubleshooting

### RTSP Connection Issues (NEW!)

**Quick Diagnostic:**

```bash
# Interactive RTSP setup tool
rtsp_setup.bat

# Comprehensive diagnostics
python diagnose_rtsp.py "rtsp://username:password@IP:PORT/path"

# Test stream preview
python test_rtsp.py "rtsp://username:password@IP:PORT/path"
```

**Common RTSP Issues:**

1. **Connection timeout (30+ seconds)**

   - Try sub-stream path (usually /102 instead of /101)
   - Check if RTSP is enabled on camera
   - Verify camera is streaming

2. **"Could not open video source"**

   - Check RTSP URL format
   - Test network: `ping CAMERA_IP`
   - Try accessing camera web interface
   - Verify username/password

3. **No frames received**
   - Check camera is recording/streaming
   - Try main stream instead of sub-stream
   - Restart camera

**See:** `RTSP_TROUBLESHOOTING.md` for complete guide

### Error: "Could not import face_recognition"

```bash
# Windows
pip install cmake
pip install dlib
pip install face-recognition

# atau gunakan conda
conda install -c conda-forge dlib
pip install face-recognition
```

### Error: "No face found in image"

- Pastikan foto wajah jelas dan menghadap kamera
- Coba foto dengan pencahayaan yang baik
- Resize foto jika terlalu kecil

### Error: "Could not start video stream"

- Pastikan webcam tidak digunakan aplikasi lain
- Cek RTSP URL jika menggunakan CCTV
- Pastikan network connection stabil untuk RTSP

### Recognisi tidak akurat

- Turunkan `TOLERANCE` di config (misal: 0.4)
- Tambah lebih banyak foto training per orang
- Pastikan kualitas foto training baik

## 📁 Struktur Project

```
project/
├── dataset/           # Dataset foto wajah
├── encodings/         # Generated face encodings
├── logs/             # Attendance logs
├── src/              # Source code
│   ├── config.py     # Konfigurasi sistem
│   ├── build_encodings.py  # Generator encodings
│   ├── video_stream.py     # Handler video stream
│   ├── recognizer.py       # Core recognition logic
│   ├── attendance.py       # Attendance logging
│   └── main.py            # Entry point
├── requirements.txt   # Dependencies
└── README.md         # Dokumentasi
```

## 🌐 Web Dashboard

### Start Web Server:

```bash
cd web_dashboard
python app.py
```

Server akan berjalan di: `http://localhost:5000`

### Features:

#### 1. **Admin Dashboard** (`/`)

- 📊 Real-time metrics (Present, Late, Absent, Total)
- 📈 Statistics charts (daily, weekly, monthly)
- 📋 Attendance records table with filters
- 🔄 Auto-refresh via Socket.IO

#### 2. **User Attendance** (`/user/attendance`) - **NEW v2.0**

- 🎥 **Auto Face Detection:** Continuous monitoring (500ms interval)
- 🖐️ **Gesture Control:** High-five gesture untuk record attendance
- 📦 **Real-time Bounding Boxes:** Nama + confidence di video feed
- ⏱️ **3s Cooldown:** Auto-refresh setelah record
- 📱 **Activity Log:** Recent attendance dengan timestamp
- 📊 **Today Counter:** Total attendance hari ini

**How It Works:**

1. Open page → Allow camera access
2. System auto-detects face → Shows green bounding box + name
3. Raise hand (high-five gesture) → System detects gesture
4. Attendance recorded → 3s cooldown → Ready for next person

#### 3. **Settings Page** (`/settings`)

- ⚙️ **Operation Hours:** Start time, late threshold, end time
- 🎯 **Recognition Settings:** Tolerance, min confidence, cooldown
- 🛡️ **Anti-Spoofing:** Enable/disable liveness, required blinks, timeout

### API Endpoints:

```python
# Face Recognition
POST /api/camera/recognize          # Upload image for recognition

# Attendance Management
POST /api/attendance/record         # Record attendance
GET  /api/attendance/today          # Today's records + count
GET  /api/attendance/range          # Date range query
GET  /api/attendance/person/:name   # Person's history

# Settings
GET  /api/settings                  # Get all settings
POST /api/settings                  # Update settings
POST /api/settings/reset            # Reset to defaults

# Statistics
GET  /api/stats/overview            # Dashboard metrics
GET  /api/stats/daily               # Daily statistics
```

### Real-time Updates (Socket.IO):

```javascript
// Client-side
socket.on("new_attendance", (data) => {
  console.log("New attendance:", data);
  // Auto-update UI
});
```

---

## 🔐 Security Features

### Anti-Spoofing (Configurable)

- **Blink Detection:** MediaPipe Face Mesh + EAR calculation
- **Liveness Check:** User must blink 2-3 times before capture
- **Gesture Verification:** Hand gesture adds extra security layer
- **Admin Control:** Enable/disable via Settings page

### Configuration:

```json
{
  "liveness_settings": {
    "enable_liveness": true,
    "required_blinks": 2,
    "blink_timeout": 5.0
  }
}
```

---

## 📁 Struktur Project

```
project/
├── dataset/                    # Dataset foto wajah
├── encodings/                  # Generated face encodings
├── logs/                       # Attendance logs
│   └── attendance.csv         # Main attendance file
├── config/                     # Configuration files
│   └── settings.json          # System settings
├── src/                        # Core source code
│   ├── config.py              # System configuration
│   ├── build_encodings.py     # Encoding generator
│   ├── video_stream.py        # Video stream handler
│   ├── recognizer.py          # Face recognition logic
│   ├── attendance.py          # Attendance logger
│   ├── settings.py            # Settings manager
│   ├── liveness_detector.py   # Anti-spoofing
│   └── main.py                # Desktop app entry
├── web_dashboard/              # Web application
│   ├── app.py                 # Flask backend
│   ├── templates/             # HTML templates
│   │   ├── index.html         # Admin dashboard
│   │   ├── user_attendance_auto.html  # Auto-detection page (v2.0)
│   │   ├── settings.html      # Settings page
│   │   └── statistics.html    # Statistics page
│   └── static/                # CSS, JS, assets
├── run_production.py           # Production desktop app
├── requirements.txt            # Python dependencies
├── README.md                   # Main documentation
├── IMPLEMENTATION_SUMMARY.md   # Features summary
└── AUTO_DETECTION_GUIDE.md     # Auto-detection guide (v2.0)
```

---

## 📚 Documentation

- **README.md** - Main documentation (this file)
- **QUICK_START.md** - Quick start guide
- **IMPLEMENTATION_SUMMARY.md** - Features implementation details
- **AUTO_DETECTION_GUIDE.md** - Auto-detection system guide (v2.0)
- **RTSP_TROUBLESHOOTING.md** - RTSP troubleshooting
- **prd.md** - Product requirements document

---

## 🆚 Desktop vs Web Comparison

| Feature           | Desktop App            | Web Dashboard v2.0              |
| ----------------- | ---------------------- | ------------------------------- |
| Face Detection    | ✅ Continuous (30 FPS) | ✅ Continuous (2 FPS detection) |
| Bounding Boxes    | ✅ Real-time           | ✅ Real-time (Canvas overlay)   |
| Trigger Method    | ⌨️ Keyboard            | 🖐️ Hand gesture                 |
| Anti-Spoofing     | ✅ Blink detection     | ✅ Blink + Gesture              |
| Performance       | 🚀 High (25-30 FPS)    | 🌐 Web-optimized (28 FPS)       |
| Access            | 💻 Local only          | 🌍 Remote access                |
| Multi-user        | ❌ Single session      | ✅ Multiple clients             |
| Real-time Updates | ❌ Local only          | ✅ Socket.IO broadcast          |
| Settings UI       | ❌ Config file         | ✅ Web interface                |

---

## 🔮 Features Summary

### ✅ Implemented (v2.0)

- [x] Auto face detection (continuous monitoring)
- [x] Gesture control (high-five trigger)
- [x] Real-time bounding boxes with names
- [x] 3-second cooldown system
- [x] Settings page (operation hours, recognition, anti-spoofing)
- [x] Web dashboard with real-time updates
- [x] Socket.IO for live broadcasting
- [x] Activity log with timestamps
- [x] FPS counter for performance monitoring
- [x] Anti-spoofing (blink detection)
- [x] CSV attendance storage (4 columns)
- [x] Status calculation (Early/Present/Late)

### 🚀 Future Enhancements (Optional)

- [ ] Multi-face simultaneous processing
- [ ] Voice command trigger
- [ ] QR code backup method
- [ ] Mobile app version
- [ ] Facial expression analysis
- [ ] Access control integration

---

## 🔮 Previous: Future Features (V2)

- [ ] Database integration (SQLite/PostgreSQL)
- [ ] Multi-camera support
- [ ] Real-time notification
- [ ] Face tracking dengan BYTETrack
- [ ] Export ke Excel/PDF
- [ ] Admin panel untuk manage dataset

## 📝 License

MIT License - Silakan digunakan untuk keperluan akademik dan komersial.

## 👨‍💻 Author

Developed for Pengolahan Citra Digital - Semester 5
Kampus Assignment Project
