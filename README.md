# Face Recognition Attendance System

**Sistem Absensi Otomatis Berbasis Pengenalan Wajah**

---

## 📋 Daftar Isi

1. [Teknologi yang Digunakan](#1-teknologi-yang-digunakan)
2. [Persiapan Proyek](#2-persiapan-proyek)
3. [Langkah-langkah Menjalankan Proyek](#3-langkah-langkah-menjalankan-proyek)
4. [Cara Kerja Sistem](#4-cara-kerja-sistem)
5. [Fitur-fitur](#5-fitur-fitur)

---

## 1. 🔧 Teknologi yang Digunakan

### 1.1 Teknologi Utama

#### **Python 3.12**

#### **OpenCV (cv2) v4.12**

- Library computer vision untuk capture dan manipulasi video/image
- Digunakan untuk:
  - Mengakses webcam dan RTSP stream CCTV
  - Preprocessing frame (resize, color conversion)
  - Menampilkan bounding box dan annotasi
  - Real-time video processing

#### **face_recognition v1.3.0**

- Library berbasis dlib untuk face recognition
- Fitur utama:
  - Face detection menggunakan HOG (Histogram of Oriented Gradients) atau CNN
  - Face encoding: mengubah wajah menjadi 128-dimensional embedding vector
  - Face matching dengan euclidean distance calculation
  - Tolerance threshold untuk menentukan kecocokan wajah

#### **dlib v19.24**

- Menyediakan:
  - Face landmark detection (68 titik wajah)
  - Face encoding model (ResNet-based deep learning)
  - Pre-trained models untuk face recognition

#### **NumPy v1.26.4**

- Library komputasi array dan matrix operations
- Digunakan untuk:
  - Manipulasi frame sebagai array
  - Vector operations untuk face encoding comparison
  - Optimasi perhitungan matematika

#### **Pandas v2.3.3**

- Library data manipulation dan analysis
- Fungsi:
  - Membuat dan mengelola CSV attendance logs
  - Data aggregation untuk statistik
  - Export data ke berbagai format (Excel, CSV)

### 1.2 Teknologi Web Dashboard

#### **Flask v3.1.2**

- Micro web framework Python untuk backend
- Fitur:
  - REST API endpoints untuk attendance management
  - Template rendering dengan Jinja2
  - Session management
  - File upload handling

#### **Flask-SocketIO v5.5.1**

- Extension untuk real-time bidirectional communication
- Implementasi:
  - WebSocket protocol untuk push notifications
  - Live attendance updates tanpa refresh
  - Real-time video streaming ke browser
  - Event-driven architecture

#### **Bootstrap 5**

- Frontend CSS framework untuk responsive UI
- Komponen yang digunakan:
  - Grid system untuk layout
  - Cards untuk konten
  - Tables untuk data display
  - Modals untuk forms
  - Charts untuk visualisasi

### 1.3 Teknologi AI/ML untuk Fitur Lanjutan

#### **MediaPipe v0.10.21**

- Google's ML framework untuk real-time perception
- Implementasi dalam proyek:
  - **Face Mesh**: 468 face landmarks untuk liveness detection
  - **Hand Tracking**: 21 hand landmarks untuk gesture recognition
  - **GPU Acceleration**: Optimasi performa dengan MediaPipe GPU

#### **Liveness Detection (Anti-Spoofing)**

- Menggunakan MediaPipe Face Mesh untuk mendeteksi:
  - **Blink Detection**: Eye Aspect Ratio (EAR) calculation
  - **Head Movement**: Pitch, yaw, roll detection
  - **Texture Analysis**: Membedakan wajah asli vs foto/video

#### **Gesture Recognition**

- Hand gesture untuk contactless attendance:
  - High-five gesture detection
  - Palm open/close detection
  - Hand landmarks tracking

### 1.4 Database & Storage

#### **CSV-based Logging**

- File-based storage untuk simplicity dan portability
- Struktur:
  ```
  logs/
  ├── attendance_daily/
  │   └── attendance_YYYYMMDD.csv
  └── attendance_images/
      └── {username}/
          └── {username}_YYYYMMDD_HHMMSS.jpg
  ```

#### **Pickle Serialization**

- Menyimpan face encodings dalam binary format
- File: `encodings/encodings.pkl`
- Struktur data:
  ```python
  {
      "encodings": [array_128d, ...],
      "names": ["person1", "person2", ...]
  }
  ```

---

## 2. 🛠️ Persiapan Proyek

### 2.1 Prasyarat Sistem

#### **Hardware Requirements**

- **Processor**: Intel Core i5 atau setara (untuk CPU mode)
- **RAM**: Minimal 4GB (disarankan 8GB)
- **Webcam**: Built-in atau USB camera dengan minimal 720p
- **Storage**: Minimal 500MB untuk dependencies dan dataset

#### **Software Requirements**

- **Operating System**: Windows 10/11, macOS, atau Linux
- **Python**: Version 3.10 atau lebih tinggi (direkomendasikan 3.12)
- **Microsoft Visual C++ Build Tools** (untuk Windows)
  - Diperlukan untuk compile dlib
  - Download dari Visual Studio installer

### 2.2 Instalasi Dependencies

#### **Step 1: Setup Virtual Environment (Opsional tapi Direkomendasikan)**

```powershell
# Buat virtual environment
python -m venv venv

# Aktivasi virtual environment
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

#### **Step 2: Install dlib (Khusus Windows)**

```powershell
# Windows + Python 3.12 memerlukan pre-compiled wheel
pip install https://github.com/z-mahmud22/Dlib_Windows_Python3.x/raw/main/dlib-19.24.99-cp312-cp312-win_amd64.whl
```

#### **Step 3: Install Dependencies Lainnya**

```powershell
pip install -r requirements.txt
```

**Daftar Package yang Terinstall:**

- numpy>=1.21.0,<2.0 (kompatibilitas dengan dlib)
- opencv-python>=4.8.0
- pandas>=2.0.0
- face-recognition>=1.3.0
- mediapipe>=0.10.0
- flask>=3.1.0
- flask-socketio>=5.5.0
- scipy>=1.10.0

### 2.3 Persiapan Dataset

#### **Struktur Folder Dataset**

```
dataset/
├── person1_name/
│   ├── 1.jpg
│   ├── 2.jpg
│   ├── 3.jpg
│   └── ... (5-7 foto disarankan)
├── person2_name/
│   ├── 1.jpg
│   └── ...
└── person3_name/
    └── ...
```

#### **Tips Pengumpulan Foto:**

1. **Kualitas Foto:**

   - Resolusi minimal 300x300 pixel
   - Wajah menghadap kamera (frontal)
   - Pencahayaan yang baik dan merata
   - Background yang tidak terlalu ramai

2. **Variasi Foto (untuk Akurasi Lebih Baik):**

   - Berbagai ekspresi wajah (tersenyum, serius, dll)
   - Slight angle variations (sedikit miring kiri/kanan)
   - Berbagai kondisi pencahayaan
   - Dengan/tanpa kacamata (jika sehari-hari pakai kacamata)

3. **Format File yang Didukung:**

   - JPG / JPEG
   - PNG
   - BMP

4. **Jumlah Foto per Orang:**
   - Minimal: 1 foto (sudah bisa berfungsi)
   - Disarankan: 5-7 foto (untuk akurasi optimal)
   - Maksimal: Tidak dibatasi, tapi 10 foto sudah sangat cukup

### 2.4 Generate Face Encodings

#### **Proses Encoding:**

```powershell
python src/build_encodings.py
```

**Yang Terjadi di Balik Layar:**

1. Scan folder `dataset/` untuk semua subfolder
2. Untuk setiap foto:
   - Load image menggunakan face_recognition
   - Detect face menggunakan HOG detector
   - Extract 128-d face encoding vector
   - Simpan encoding + nama orang
3. Serialize semua encodings ke `encodings/encodings.pkl`

**Output yang Diharapkan:**

```
=== Face Recognition Encoding Builder ===
Dataset path: dataset
Output path: encodings/encodings.pkl

Found 3 images for Fadilah Akbar
  Processing: 1.jpg
    ✓ Encoding generated for Fadilah Akbar
  Processing: 2.jpg
    ✓ Encoding generated for Fadilah Akbar
  Processing: 3.jpg
    ✓ Encoding generated for Fadilah Akbar

Found 2 images for Muhammad Rafli
  Processing: 1.jpg
    ✓ Encoding generated for Muhammad Rafli
  Processing: 2.jpg
    ✓ Encoding generated for Muhammad Rafli

Saving 5 encodings...
✓ Encodings saved to encodings/encodings.pkl

Summary:
  Total encodings: 5
  Unique people: 2
    Fadilah Akbar: 3 encoding(s)
    Muhammad Rafli: 2 encoding(s)
```

### 2.5 Konfigurasi Sistem (Opsional)

#### **File: `src/config.py`**

```python
# Video Source Configuration
VIDEO_SOURCE = 0  # 0 = webcam, atau path ke video file
RTSP_URL = "rtsp://username:password@192.168.1.100:554/stream"

# Face Recognition Parameters
TOLERANCE = 0.6  # 0.4 = ketat (lebih akurat), 0.8 = longgar (lebih permisif)
FRAME_REQUIRED = 5  # Minimum frame berturut-turut sebelum record

# Performance Settings
PROCESS_EVERY_N_FRAMES = 2  # Process setiap 2 frame (lebih cepat)
FACE_DETECTION_SCALE = 0.25  # Resize frame ke 25% untuk detection (lebih cepat)
USE_CNN_MODEL = False  # False = HOG (cepat), True = CNN (akurat tapi lambat)

# Display Settings
DISPLAY_SCALE = 0.5  # Scale display window (0.5 = 50% ukuran)
```

#### **File: `config/settings.json` (Web Dashboard)**

```json
{
  "operation_hours": {
    "start": "07:00",
    "end": "17:00"
  },
  "recognition": {
    "tolerance": 0.6,
    "frame_required": 5,
    "cooldown_seconds": 3
  },
  "anti_spoofing": {
    "enabled": true,
    "blink_required": 2,
    "timeout_seconds": 5
  }
}
```

---

## 3. 🚀 Langkah-langkah Menjalankan Proyek

### 3.1 Mode Web Dashboard (RECOMMENDED) ⭐

Web Dashboard adalah mode **production-ready** dengan fitur paling lengkap.

#### **Langkah Menjalankan:**

```powershell
# Masuk ke folder web_dashboard
cd web_dashboard

# Jalankan aplikasi Flask
python app.py
```

#### **Output Terminal:**

```
✓ Loaded 5 encodings for 3 people
  Known people: ['fadilah_akbar', 'muhammad_rafli', 'muhammad_zaky']

 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in production.
Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

#### **Akses Web Interface:**

1. **Dashboard Admin** → http://localhost:5000/

   - Overview statistik kehadiran
   - Real-time updates
   - Recent check-ins

2. **User Attendance (Auto Detection)** → http://localhost:5000/user/attendance-auto

   - Halaman untuk user melakukan absensi
   - Auto face detection setiap 300ms
   - Gesture control untuk trigger
   - Liveness detection (blink)

3. **Statistics** → http://localhost:5000/statistics

   - Weekly comparison chart
   - Monthly overview
   - Top performers
   - Attendance rate trends

4. **Attendance Records** → http://localhost:5000/attendance

   - View all attendance logs
   - Filter by date range
   - Filter by person
   - Export to Excel

5. **People Management** → http://localhost:5000/people

   - Daftar semua orang yang terdaftar
   - Individual statistics per person
   - Attendance rate per person

6. **Settings** → http://localhost:5000/settings
   - Konfigurasi jam operasional
   - Recognition settings (tolerance, frames)
   - Anti-spoofing settings
   - System preferences

### 3.2 Mode Desktop Application

#### **Mode Standard (CPU)**

```powershell
python src/main.py
```

- FPS: 10-15 FPS
- CPU Usage: 40-60%
- Cocok untuk: Testing dan development

#### **Mode Optimized (Better Performance)**

```powershell
python run_optimized.py
```

- FPS: 20-25 FPS
- CPU Usage: 30-50%
- Menggunakan: Frame skipping dan GPU acceleration
- Cocok untuk: Production dengan hardware terbatas

#### **Mode Production (Best Performance)**

```powershell
python run_production.py
```

- FPS: 25-30 FPS
- CPU Usage: 20-40%
- Full optimization enabled
- Cocok untuk: Deployment production

#### **Mode Secure (with Anti-Spoofing)**

```powershell
python run_secure.py
```

- FPS: 15-20 FPS (lebih lambat karena liveness detection)
- Includes: Blink detection dan liveness check
- Cocok untuk: High-security environments

### 3.3 Kontrol Keyboard (Desktop Mode)

Saat aplikasi desktop berjalan:

| Key     | Fungsi                     |
| ------- | -------------------------- |
| `q`     | Quit/Keluar dari aplikasi  |
| `r`     | Reset consecutive counters |
| `s`     | Show attendance summary    |
| `e`     | Export attendance report   |
| `SPACE` | Pause/Resume video stream  |

### 3.4 Command Line Options (Advanced)

```powershell
# Paksa gunakan webcam (override config)
python src/main.py --webcam

# Gunakan RTSP URL custom
python src/main.py --rtsp "rtsp://192.168.1.100:554/stream"

# Ubah tolerance setting
python src/main.py --tolerance 0.5

# Ubah required frames
python src/main.py --frames 3

# Kombinasi multiple options
python src/main.py --webcam --tolerance 0.5 --frames 3
```

---

## 4. ⚙️ Cara Kerja Sistem

### 4.1 Alur Kerja Utama (Main Workflow)

```
┌─────────────────────────────────────────────────────────────┐
│                     1. VIDEO CAPTURE                         │
│                                                              │
│  ┌──────────┐         atau        ┌──────────────┐         │
│  │ Webcam   │                      │ RTSP Camera  │         │
│  │ (USB)    │                      │ (IP/CCTV)    │         │
│  └────┬─────┘                      └──────┬───────┘         │
│       └──────────────┬──────────────────┘                   │
└───────────────────────┼──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                  2. FRAME PREPROCESSING                      │
│                                                              │
│  • Capture frame dari video source                          │
│  • Convert BGR → RGB (OpenCV ke face_recognition)           │
│  • Resize untuk optimasi (scale factor: 0.25-0.5)           │
│  • Frame skipping (process setiap N frame)                  │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                   3. FACE DETECTION                          │
│                                                              │
│  Menggunakan HOG (fast) atau CNN (accurate):                │
│  • Scan frame untuk face patterns                           │
│  • Return bounding boxes: [(top, right, bottom, left), ...] │
│  • Filter faces yang terlalu kecil/terlalu besar            │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                  4. FACE ENCODING                            │
│                                                              │
│  Untuk setiap wajah yang terdeteksi:                        │
│  • Extract 68 face landmarks (dlib)                         │
│  • Pass ke ResNet deep learning model                       │
│  • Generate 128-dimensional embedding vector                │
│  • Vector ini merepresentasikan fitur unik wajah            │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                 5. FACE RECOGNITION                          │
│                                                              │
│  Compare dengan database encodings:                         │
│  • Load known encodings dari encodings.pkl                  │
│  • Calculate Euclidean distance untuk setiap known face     │
│  • distance = sqrt(sum((enc1 - enc2)^2))                    │
│  • Jika distance < tolerance → MATCH                        │
│  • Ambil match dengan distance terkecil                     │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│            6. CONSECUTIVE FRAME VERIFICATION                 │
│                                                              │
│  Anti-false positive mechanism:                             │
│  • Track berapa kali wajah yang sama terdeteksi berturut-turut│
│  • consecutive_counter[person_name] += 1                    │
│  • Jika counter >= FRAME_REQUIRED (default: 5)              │
│  •   → Wajah dianggap VALID                                 │
│  • Jika wajah hilang di frame berikutnya → counter = 0      │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│             7. GESTURE DETECTION (Web Dashboard)             │
│                                                              │
│  Contactless trigger menggunakan MediaPipe:                 │
│  • Detect hand landmarks (21 points)                        │
│  • Identify gesture pattern:                                │
│    - High-five: All fingers extended                        │
│    - Palm open: Hand facing camera                          │
│  • Gesture detected → Proceed to liveness check             │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│           8. LIVENESS DETECTION (Anti-Spoofing)              │
│                                                              │
│  Verify user is real person (not photo/video):              │
│  • MediaPipe Face Mesh: 468 face landmarks                  │
│  • Eye Aspect Ratio (EAR) calculation                       │
│  •   EAR = (||p2-p6|| + ||p3-p5||) / (2*||p1-p4||)         │
│  • Monitor EAR changes over time                            │
│  • Detect blink: EAR < threshold → EAR > threshold          │
│  • Require minimum 2 blinks within timeout                  │
│  • Optional: Head movement detection                        │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                9. ATTENDANCE LOGGING                         │
│                                                              │
│  Save attendance record:                                    │
│  • Generate timestamp: YYYY-MM-DD HH:MM:SS                  │
│  • Check if already recorded today (prevent duplicates)     │
│  • Capture current frame as photo                           │
│  • Save image: logs/attendance_images/{name}/{timestamp}.jpg│
│  • Write to CSV: logs/attendance_daily/attendance_{date}.csv│
│  • Emit Socket.IO event untuk real-time update              │
│                                                              │
│  CSV Format:                                                │
│  image_path,name,timestamp                                  │
│  logs/attendance_images/john/john_20260106_093015.jpg,...   │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              10. VISUAL FEEDBACK & DISPLAY                   │
│                                                              │
│  Annotate frame dengan informasi:                           │
│  • Draw bounding box (rectangle) around face                │
│  • Display name + confidence score                          │
│  • Show consecutive counter progress                        │
│  • Display FPS dan system stats                             │
│  • Success notification setelah attendance recorded         │
│                                                              │
│  Color coding:                                              │
│  • Green box: Recognized person                             │
│  • Red box: Unknown person                                  │
│  • Yellow box: Pending verification (consecutive < required)│
└───────────────────────┬──────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              11. COOLDOWN & STATE RESET                      │
│                                                              │
│  Prevent duplicate attendance:                              │
│  • Start 3-second cooldown timer                            │
│  • Display "Attendance Recorded! Refreshing..."             │
│  • Reset consecutive counters                               │
│  • Clear detection cache                                    │
│  • Ready for next person                                    │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 Detail Algoritma Face Recognition

#### **Face Detection dengan HOG (Histogram of Oriented Gradients)**

1. **Convert frame ke grayscale**
2. **Compute gradients** (magnitude dan direction)
3. **Divide image into cells** (8x8 pixels)
4. **Create histogram of gradients** untuk setiap cell
5. **Normalize histograms** dalam blocks
6. **Slide detection window** across image
7. **Compare dengan trained face pattern**
8. **Return bounding boxes** untuk detected faces

**Keunggulan HOG:**

- ✅ Cepat: ~20-30 FPS
- ✅ Efisien untuk CPU
- ✅ Good balance antara speed dan accuracy
- ❌ Kurang akurat untuk wajah miring/extreme angles

#### **Face Detection dengan CNN (Convolutional Neural Network)**

1. **Deep learning model** (pre-trained)
2. **Multiple convolutional layers** untuk feature extraction
3. **Pooling layers** untuk dimensionality reduction
4. **Fully connected layers** untuk classification
5. **Output: bounding boxes + confidence scores**

**Keunggulan CNN:**

- ✅ Lebih akurat: mendeteksi wajah dari berbagai angle
- ✅ Robust terhadap occlusion (sebagian wajah tertutup)
- ✅ Better untuk low-light conditions
- ❌ Lebih lambat: ~5-10 FPS (butuh GPU untuk real-time)

## 5. ✨ Fitur-fitur

### 5.1 Fitur Utama

#### **1. Auto Face Detection**

**Deskripsi:**

- Sistem secara otomatis mendeteksi wajah di frame setiap 300ms
- Tidak perlu klik button atau trigger manual
- Continuous monitoring untuk multiple faces

**Teknologi:**

- face_recognition library dengan HOG detector
- Background thread untuk non-blocking detection
- Caching mechanism untuk reduce CPU load

**User Experience:**

- "Look at camera, and you're detected automatically"
- Real-time bounding box muncul di layar
- Nama dan confidence score ditampilkan

#### **2. Real-time Face Recognition**

**Deskripsi:**

- Identifikasi wajah dari database secara real-time
- Multiple faces dapat dikenali simultaneously
- Confidence score untuk setiap recognition

**Teknologi:**

- 128-d face encoding comparison
- Euclidean distance calculation
- Vectorized operations dengan NumPy untuk speed

**Accuracy:**

- Tolerance 0.6: ~95% accuracy dalam controlled environment
- False positive rate: <5% dengan proper dataset
- Recognition time: <100ms per face

**Visual Feedback:**

```
┌─────────────────────────┐
│  ✓ Fadilah Akbar        │
│    Confidence: 92%      │
│    Status: Verified     │
│    [Green Box]          │
└─────────────────────────┘

┌─────────────────────────┐
│  ⚠ Unknown              │
│    Confidence: 45%      │
│    Status: Not in DB    │
│    [Red Box]            │
└─────────────────────────┘
```

#### **3. Gesture Control (Contactless)**

**Deskripsi:**

- User perform gesture untuk trigger attendance
- Contactless - tidak perlu touch screen/mouse
- Hygienic solution untuk high-traffic areas

**Supported Gestures:**

**High-Five Gesture:**

- Tangan terbuka menghadap kamera
- Semua 5 jari extended
- Palm facing forward
- Distance dari kamera: 30-60cm

**User Flow:**

1. Face detected dan recognized
2. "Please show high-five gesture" prompt muncul
3. User raises hand
4. Gesture detected → proceed to liveness check
5. "Gesture confirmed! Checking liveness..."

#### **4. Anti-Spoofing (Liveness Detection)**

**Deskripsi:**

- Mencegah photo attack (menunjukkan foto ke kamera)
- Mencegah video replay attack
- Ensure user adalah person yang sebenarnya, bukan spoofing

**Metode: Blink Detection**

**Teknologi:**

- MediaPipe Face Mesh: 468 face landmarks
- Eye landmarks: 6 points per eye
- Eye Aspect Ratio (EAR) calculation

**Requirements:**

- Minimum 2 blinks dalam 5 detik
- Blink duration: 100-400ms (natural blink)
- Too fast (<50ms) atau too slow (>1s) → rejected

**User Feedback:**

```
┌──────────────────────────────────┐
│  Liveness Check                  │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│  👁 Blink detected: 1/2          │
│  ⏱ Time remaining: 3s            │
│  💡 Tip: Blink naturally         │
└──────────────────────────────────┘
```

**Alternative Liveness Methods (dapat ditambahkan):**

- Head movement detection (nod, shake)
- Smile detection
- Random challenge (blink left eye, tilt head, etc.)

#### **5. Consecutive Frame Verification**

**Deskripsi:**

- Wajah harus terdeteksi berturut-turut minimal 5 frame
- Mencegah false positive dari noise atau random similar face
- Increase confidence sebelum log attendance

**Visual Progress:**

```
Frame 1: John (1/5) ▰▱▱▱▱
Frame 2: John (2/5) ▰▰▱▱▱
Frame 3: John (3/5) ▰▰▰▱▱
Frame 4: John (4/5) ▰▰▰▰▱
Frame 5: John (5/5) ▰▰▰▰▰ ✓ VERIFIED!
```

**User dapat adjust di settings:**

- Strict mode: 10 frames (lebih reliable)
- Fast mode: 3 frames (lebih cepat)
- Balanced: 5 frames (default)

#### **6. Automatic Attendance Logging**

**Deskripsi:**

- Setelah verifikasi selesai, attendance dicatat otomatis
- Photo capture untuk proof of attendance
- Structured logging dengan timestamp

**Log Structure:**

```
logs/
├── attendance_daily/
│   ├── attendance_20260106.csv      # Daily log
│   ├── attendance_20260107.csv
│   └── ...
├── attendance_images/
│   ├── fadilah_akbar/
│   │   ├── fadilah_akbar_20260106_083015.jpg
│   │   ├── fadilah_akbar_20260106_173045.jpg
│   │   └── ...
│   ├── muhammad_rafli/
│   └── ...
└── activity_log.csv                 # System activity log
```

**CSV Format:**

```csv
image_path,name,timestamp
logs/attendance_images/fadilah_akbar/fadilah_akbar_20260106_083015.jpg,fadilah_akbar,2026-01-06 08:30:15
logs/attendance_images/muhammad_rafli/muhammad_rafli_20260106_091234.jpg,muhammad_rafli,2026-01-06 09:12:34
```

**Features:**

- ✅ One entry per person per day (prevent duplicates)
- ✅ Timestamp dengan millisecond precision
- ✅ Image path untuk reference
- ✅ Automatic directory creation
- ✅ CSV format untuk easy analysis dengan Excel/Pandas

**Photo Capture:**

- Captured dari frame saat attendance logged
- Resolution: Original camera resolution
- Format: JPEG dengan quality 95%
- Naming: `{name}_{YYYYMMDD}_{HHMMSS}.jpg`

#### **7. 3-Second Cooldown**

**Deskripsi:**

- Setelah attendance recorded, sistem pause 3 detik
- Prevent accidental duplicate entries
- Give time untuk user untuk move away dari camera

### 5.2 Web Dashboard Features

#### **8. Admin Dashboard**

**Halaman:** http://localhost:5000/

**Fitur:**

**Real-time Statistics Cards:**

```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   PRESENT   │  │    LATE     │  │   ABSENT    │
│     15      │  │      3      │  │      2      │
│  ▲ +3 today │  │  ▼ -1 today │  │  ▲ +1 today │
└─────────────┘  └─────────────┘  └─────────────┘
```

**Weekly Attendance Trend Chart:**

- Line chart untuk 7 hari terakhir
- Compare dengan week sebelumnya
- Highlight peak days
- Technology: Chart.js

**Recent Check-ins Table:**

- Last 10 attendance records
- Photo thumbnail
- Name, timestamp, status
- Real-time updates via Socket.IO

**System Information:**

- Total registered people
- Average attendance rate
- Today's check-in rate
- System uptime

#### **9. User Attendance Page (Auto Mode)**

**Halaman:** http://localhost:5000/user/attendance-auto

**Interface Components:**

**Video Feed:**

- Real-time camera stream
- Bounding boxes around faces
- Name labels dengan confidence
- FPS counter

**Status Panel:**

```
┌────────────────────────────────────┐
│  Status: Detecting...              │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━    │
│                                    │
│  👤 Face: Fadilah Akbar            │
│  ✓ Verified (5/5 frames)           │
│                                    │
│  🖐 Gesture: Waiting for high-five │
│  💡 Tip: Show open palm            │
│                                    │
│  👁 Liveness: Checking...           │
│  Blinks detected: 1/2              │
│  Time remaining: 3s                │
└────────────────────────────────────┘
```

**Progress Indicators:**

- Face detection: ⚪ → 🟡 → 🟢
- Gesture: ⚪ → 🟡 → 🟢
- Liveness: ⚪ → 🟡 → 🟢
- Attendance: ⚪ → ✅

**Success Feedback:**

```
┌────────────────────────────────────┐
│  ✅ ATTENDANCE RECORDED!            │
│                                    │
│  Name: Fadilah Akbar               │
│  Time: 08:30:15                    │
│  Date: 2026-01-06                  │
│                                    │
│  [View Photo]                      │
│                                    │
│  Redirecting in 3s...              │
└────────────────────────────────────┘
```

#### **10. Statistics Page**

**Halaman:** http://localhost:5000/statistics

**Visualisations:**

**Weekly Comparison Bar Chart:**

```
Attendance Count
    30 │     ┌──┐
    25 │     │  │ ┌──┐
    20 │ ┌──┐│  │ │  │     ┌──┐
    15 │ │  ││  │ │  │ ┌──┐│  │
    10 │ │  ││  │ │  │ │  ││  │
     5 │ │  ││  │ │  │ │  ││  │
     0 └─┴──┴┴──┴─┴──┴─┴──┴┴──┴────
       Mon Tue Wed Thu Fri Sat Sun
```

**Monthly Overview:**

- Total attendance per month
- Trend analysis (increasing/decreasing)
- Busiest days
- Slowest days

**Top Performers:**

```
🥇 1. Fadilah Akbar  - 28/30 days (93%)
🥈 2. Muhammad Rafli - 27/30 days (90%)
🥉 3. Muhammad Zaky  - 25/30 days (83%)
```

**Attendance Rate Trends:**

- Line chart per person
- Compare multiple people
- Identify patterns
- Filter by date range

**Exportable Reports:**

- Export to Excel (.xlsx)
- Export to PDF
- Custom date ranges
- Include/exclude specific people

#### **11. Attendance Records Page**

**Halaman:** http://localhost:5000/attendance

**Features:**

**Data Table:**

- Sortable columns (name, date, time)
- Pagination (50 rows per page)
- Search filter
- Photo preview on hover

**Filters:**

```
┌─────────────────────────────────────┐
│  Filters                            │
├─────────────────────────────────────┤
│  Date Range: [2026-01-01] to [now] │
│  Person: [All] ▼                    │
│  Status: [All] ▼                    │
│  [Apply] [Reset]                    │
└─────────────────────────────────────┘
```

**Bulk Actions:**

- Select multiple entries
- Bulk delete
- Bulk export
- Mark as absent

**Individual Record Actions:**

- View photo (full size)
- Edit timestamp (admin only)
- Delete entry
- Download photo

#### **12. People Management**

**Halaman:** http://localhost:5000/people

**People List:**

```
┌──────────────────────────────────────────┐
│  Fadilah Akbar                           │
│  ┌────┐  📸 7 photos                     │
│  │    │  📊 28/30 days (93%)             │
│  │ FA │  ⏰ Last seen: 2026-01-06 08:30  │
│  │    │  [View] [Edit] [Delete]          │
│  └────┘                                  │
├──────────────────────────────────────────┤
│  Muhammad Rafli                          │
│  ┌────┐  📸 5 photos                     │
│  │    │  📊 27/30 days (90%)             │
│  │ MR │  ⏰ Last seen: 2026-01-06 09:12  │
│  │    │  [View] [Edit] [Delete]          │
│  └────┘                                  │
└──────────────────────────────────────────┘
```

**Add New Person:**

- Upload photos (drag & drop)
- Multiple photos at once
- Auto-generate encodings
- Validation checks

**Edit Person:**

- Add more photos
- Delete photos
- Rename
- View attendance history

#### **13. Settings Page**

**Halaman:** http://localhost:5000/settings

**Configuration Sections:**

**Operation Hours:**

**Recognition Settings:**

**Anti-Spoofing Settings:**

**Camera Settings:**

**Notification Settings:**

- Email notifications
- Webhook alerts
- Sound alerts
- Browser notifications

### 5.3 Advanced Features

#### **14. RTSP Camera Support**

**Deskripsi:**

- Connect ke IP cameras / CCTV
- Support multiple camera streams
- Automatic reconnection on failure

**Supported Formats:**

- RTSP: `rtsp://user:pass@ip:port/path`
- HTTP MJPEG: `http://ip:port/video`
- Direct video files

**Configuration:**

```python
RTSP_URL = "rtsp://admin:password@192.168.1.100:554/stream"
RTSP_TRANSPORT = "tcp"  # or "udp"
RTSP_RECONNECT_DELAY = 5  # seconds
```

**Features:**

- Automatic reconnection
- Buffer management
- Multi-camera support
- Bandwidth optimization

#### **15. Export & Reporting**

**Export Formats:**

- CSV: Raw data for analysis
- Excel (.xlsx): Formatted reports with charts
- PDF: Print-ready reports
- JSON: API integration

**Report Types:**

- Daily attendance summary
- Weekly comparison
- Monthly overview
- Individual person report
- Department-wise (jika ada grouping)

**Scheduled Reports:**

- Auto-generate daily reports
- Email delivery
- Archive old reports
- Retention policy

#### **16. Activity Logging**

**System Events Logged:**

```csv
timestamp,event_type,details,user
2026-01-06 08:30:15,ATTENDANCE_RECORDED,fadilah_akbar,system
2026-01-06 08:30:20,PHOTO_SAVED,fadilah_akbar_20260106_083015.jpg,system
2026-01-06 09:00:00,SYSTEM_START,Web dashboard started,admin
2026-01-06 10:15:30,SETTINGS_CHANGED,tolerance: 0.6 -> 0.5,admin
2026-01-06 11:20:45,PERSON_ADDED,new_person_name,admin
```

**Use Cases:**

- Audit trail
- Troubleshooting
- Performance monitoring
- Security analysis

---

## 🎯 Kesimpulan

Sistem **Face Recognition Attendance System** ini merupakan solusi modern untuk absensi otomatis dengan fitur-fitur canggih:

✅ **Teknologi Modern**: Computer vision, deep learning, real-time streaming  
✅ **User-Friendly**: Auto-detection, gesture control, web-based interface  
✅ **Secure**: Anti-spoofing, liveness detection, activity logging  
✅ **Scalable**: Mendukung banyak users, multiple cameras, cloud-ready  
✅ **Customizable**: Extensive configuration options, flexible deployment

**Ideal untuk:**

- Kantor & perusahaan
- Sekolah & universitas
- Gym & fitness centers
- Events & conferences
- Security checkpoints

---

## 📚 Referensi

**Libraries:**

- face_recognition: https://github.com/ageitgey/face_recognition
- dlib: http://dlib.net/
- OpenCV: https://opencv.org/
- MediaPipe: https://mediapipe.dev/
- Flask: https://flask.palletsprojects.com/

**Research Papers:**

- Face Recognition dengan Deep Learning
- Liveness Detection Methods
- Real-time Face Detection Algorithms

**Dibuat untuk:** Tugas Akhir Semester - Pengolahan Citra Digital  
**Version:** 2.0
