# 📖 Panduan Penggunaan Lengkap - Face Recognition System

## Daftar Isi
1. [Persiapan Awal](#1-persiapan-awal)
2. [Instalasi dan Setup](#2-instalasi-dan-setup)
3. [Setup Dataset Wajah](#3-setup-dataset-wajah)
4. [Menjalankan Aplikasi](#4-menjalankan-aplikasi)
5. [Mendaftarkan Wajah (Registration)](#5-mendaftarkan-wajah-registration)
6. [Melakukan Pengenalan Wajah (Recognition)](#6-melakukan-pengenalan-wajah-recognition)
7. [Monitoring Berkelanjutan (Continuous Monitoring)](#7-monitoring-berkelanjutan-continuous-monitoring)
8. [Analisis Log dan Laporan](#8-analisis-log-dan-laporan)
9. [Mengelola Database Wajah](#9-mengelola-database-wajah)
10. [Workflow Penggunaan Harian](#10-workflow-penggunaan-harian)
11. [Tips dan Best Practices](#11-tips-dan-best-practices)
12. [Troubleshooting](#12-troubleshooting)

---

# 1. Persiapan Awal

## 1.1 Requirement Sistem

### Hardware Minimum:
- **Processor**: Intel Core i3 atau AMD Ryzen 3 (dual-core)
- **RAM**: 4 GB (8 GB direkomendasikan)
- **Storage**: 2 GB ruang kosong
- **Webcam**: Diperlukan untuk live capture dan monitoring
- **GPU**: Opsional (NVIDIA untuk akselerasi)

### Software:
- **Windows 10/11** (atau Linux/macOS)
- **Python 3.10** atau lebih baru (3.12 direkomendasikan)
- **Git** (opsional, untuk clone repository)
- **Code Editor**: VS Code, PyCharm, atau text editor lainnya

### Backend Face Recognition:
Sistem akan **otomatis detect** backend yang tersedia:
1. **DeepFace** ✅ Direkomendasikan (mudah install di Windows)
2. **InsightFace** (memerlukan Visual C++ Build Tools)
3. **face_recognition** (alternatif backup)

## 1.2 Persiapan Foto untuk Dataset

### Kualitas Foto yang Baik:
✅ **Wajah frontal** (menghadap kamera)
✅ **Pencahayaan baik** (tidak terlalu gelap/terang)
✅ **Latar belakang bersih** (tidak terlalu ramai)
✅ **Wajah terlihat jelas** (tidak blur)
✅ **Resolusi minimal**: 640x480 pixel
✅ **Format**: JPG, JPEG, PNG
✅ **Ekspresi netral** (untuk hasil terbaik)
✅ **Multiple foto per orang** (3-5 foto berbeda untuk akurasi lebih baik)

### Struktur Folder Dataset:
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

### Hindari:
❌ Foto terlalu gelap/silhouette
❌ Wajah terlalu kecil dalam frame
❌ Wajah tertutup (masker, kacamata hitam)
❌ Angle terlalu miring
❌ Motion blur
❌ Kualitas foto sangat rendah

---

# 2. Instalasi dan Setup

## 2.1 Setup Environment

### Langkah 1: Buka PowerShell
```powershell
# Navigasi ke folder project
cd "c:\My Assignment\Kampus\Semester 5\Pengolahan Citra Digital\Praktik\Pertemuan 16 (EAS)\CCTV-Absensi"
```

### Langkah 2: Buat Virtual Environment
```powershell
# Buat virtual environment
python -m venv venv

# Aktifkan virtual environment
.\venv\Scripts\Activate.ps1
```

**Catatan:** Jika muncul error "cannot be loaded because running scripts is disabled", jalankan:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Langkah 3: Install Dependencies
```powershell
# Upgrade pip terlebih dahulu
python -m pip install --upgrade pip

# Install semua package yang diperlukan (Windows)
pip install -r requirements-windows.txt

# Atau untuk Linux/macOS
pip install -r requirements.txt
```

**Proses ini memakan waktu 5-10 menit** tergantung koneksi internet.

## 2.2 Setup Model

### Download Model YOLOv8-face

```powershell
python download_models.py
```

Script ini akan:
- Download YOLOv8n-face model (~6 MB)
- Menyimpan ke folder `models/yolov8n-face.pt`
- Menampilkan progress download

### InsightFace Model
- Model akan **otomatis didownload** saat pertama kali digunakan
- Ukuran sekitar 400MB
- Lokasi download: `~/.insightface/models/`

## 2.3 Verifikasi Instalasi

### Test Import Packages:
```powershell
python -c "import fastapi; import cv2; import numpy; print('✅ Instalasi berhasil!')"
```

Jika muncul output `✅ Instalasi berhasil!`, maka setup sudah benar.

---

# 3. Setup Dataset Wajah

## 3.1 Struktur Folder Per Orang

Sistem menggunakan struktur **satu folder per orang**:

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
        └── jane_smith_001.jpg
```

**Keuntungan struktur ini:**
- ✅ Mudah manage foto per orang
- ✅ Mendukung multiple foto per orang
- ✅ Folder name = nama orang
- ✅ File name terstruktur dan konsisten

## 3.2 Membuat Folder Dataset Baru

### Cara Manual:
```powershell
# Buat folder utama
mkdir data\registered_faces

# Buat folder per orang
mkdir data\registered_faces\fadilah_akbar
mkdir data\registered_faces\john_doe
mkdir data\registered_faces\jane_smith

# Copy foto dengan konvensi penamaan
# Contoh: fadilah_akbar_001.jpg, fadilah_akbar_002.jpg, dst.
```

### Konvensi Penamaan File:
- Format: `{nama_orang}_{nomor_urut}.jpg`
- Nomor urut: 3 digit (001, 002, 003, ...)
- Contoh: 
  - `fadilah_akbar_001.jpg`
  - `fadilah_akbar_002.jpg`
  - `john_doe_001.jpg`

## 3.3 Reorganisasi File Lama (Jika Ada)

Jika Anda sudah punya foto dengan struktur lama (semua file di root folder), gunakan script reorganisasi:

### Preview Perubahan (Dry Run):
```powershell
python reorganize_faces.py
```

Akan menampilkan:
```
====================================================================
📁 REORGANISASI REGISTERED FACES
====================================================================
Source: C:\...\data\registered_faces
Mode: DRY RUN (Preview)
====================================================================

📊 Ditemukan 3 orang dengan total 8 file

👤 fadilah_akbar (3 foto)
   fadilah_001.jpg -> fadilah_akbar/fadilah_akbar_001.jpg
   fadilah_002.jpg -> fadilah_akbar/fadilah_akbar_002.jpg
   fadilah_003.jpg -> fadilah_akbar/fadilah_akbar_003.jpg

👤 john_doe (2 foto)
   john_001.jpg -> john_doe/john_doe_001.jpg
   john_002.jpg -> john_doe/john_doe_002.jpg
```

### Eksekusi Reorganisasi:
```powershell
python reorganize_faces.py --execute
```

Script akan:
1. Kelompokkan file berdasarkan nama orang
2. Buat folder per orang
3. Rename & pindahkan file dengan konvensi baru
4. Konfirmasi sebelum eksekusi

## 3.4 Verifikasi Struktur Folder

Pastikan struktur folder sudah benar:

```powershell
# List isi folder
dir data\registered_faces
dir data\registered_faces\fadilah_akbar
```

---

# 4. Menjalankan Aplikasi

## 4.1 Start Server API

### Metode 1: Menggunakan Script (Mudah)
```powershell
.\run.ps1
```

### Metode 2: Manual dengan Uvicorn
```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 4.2 Verifikasi Server Berjalan

### Cek di Browser:
1. Buka browser
2. Akses: `http://localhost:8000/health`
3. Anda akan melihat response:
```json
{
  "status": "healthy",
  "message": "Face Recognition API is running",
  "backend": "deepface"
}
```

### Akses API Documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 4.3 Output yang Akan Anda Lihat

```
==========================================
Face Recognition API Starting...
Backend: deepface
Models Directory: c:\...\models
Data Directory: c:\...\data
Database: sqlite:///data/db.sqlite3
==========================================
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Server siap digunakan!** ✅

---

# 5. Mendaftarkan Wajah (Registration)

## 5.1 Persiapan Data Wajah

**⚠️ PENTING - Pemilihan Kamera:**
Jika webcam tidak terdeteksi atau menampilkan layar hitam, kemungkinan sistem menggunakan kamera yang salah.

**Cara mengatasi:**
1. **Deteksi kamera tersedia:**
   ```powershell
   python detect_cameras.py
   ```

2. **Test kamera spesifik:**
   ```powershell
   python quick_camera_test.py 0  # Test camera 0
   python quick_camera_test.py 1  # Test camera 1
   ```

3. **Jalankan client dengan kamera yang benar:**
   ```powershell
   python example_client.py --camera 1  # Gunakan camera 1
   ```

## 5.2 Batch Registration dari Folder (Direkomendasikan)

Setelah setup struktur folder, register semua wajah sekaligus:

```powershell
# Di terminal baru (server harus running di terminal lain)
python batch_register_folders.py
```

Output:
```
================================================================================
📸 BATCH REGISTER FACES FROM FOLDERS
================================================================================
Source: C:\...\data\registered_faces
API: http://localhost:8000/api/register
================================================================================

📊 Ditemukan 3 orang

👤 fadilah_akbar (3 foto)
────────────────────────────────────────────────────────────────────────────
   [1/3] fadilah_akbar_001.jpg... ✅
   [2/3] fadilah_akbar_002.jpg... ✅
   [3/3] fadilah_akbar_003.jpg... ✅

👤 john_doe (2 foto)
────────────────────────────────────────────────────────────────────────────
   [1/2] john_doe_001.jpg... ✅
   [2/2] john_doe_002.jpg... ✅

================================================================================
📊 SUMMARY
================================================================================
Total orang: 3
Total foto: 8
✅ Berhasil: 8
❌ Gagal: 0
Success rate: 100.0%
================================================================================
```

## 5.3 Registrasi Menggunakan Interactive Client (MUDAH)

```powershell
# Jalankan client interaktif (default camera 0)
python example_client.py

# Atau dengan kamera spesifik
python example_client.py --camera 1
```

**Menu akan muncul:**
```
==================================================
🎭 Face Recognition System
==================================================
Current camera: 0
==================================================
Webcam Options:
  1. Register face from webcam
  2. Recognize face from webcam
  3. Recognize face from image

CCTV/RTSP Options:
  4. Configure RTSP/CCTV
  5. Test RTSP connection
  6. Register face from CCTV
  7. Recognize face from CCTV (Manual)
  8. 🎥 CONTINUOUS MONITORING (Auto + Logging)

Management:
  9. List registered faces
  10. View monitoring logs
  11. Change camera
  12. Test camera
  13. Exit
==================================================
Choose option (1-13):
```

**Untuk register, pilih opsi 1**, lalu:
1. Masukkan nama: `John Doe`
2. Webcam akan terbuka
3. Posisikan wajah di tengah
4. Tekan **SPASI** untuk capture
5. Sistem akan otomatis mendaftarkan

**Note:** Jika ingin menggunakan kamera lain (misal kamera 1), pilih **opsi 11** terlebih dahulu untuk mengganti kamera. Pilihan kamera akan digunakan untuk semua operasi webcam termasuk continuous monitoring (opsi 8).

## 5.4 Registrasi Menggunakan Swagger UI (WEB INTERFACE)

1. Buka browser: `http://localhost:8000/docs`
2. Cari endpoint: **POST /register**
3. Klik **"Try it out"**
4. Isi form:
   - **name**: `John Doe`
   - **file**: [Pilih file foto]
5. Klik **"Execute"**
6. Lihat response:

```json
{
  "status": "success",
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "name": "John Doe",
  "bbox": [120, 180, 380, 520]
}
```

## 5.5 Verifikasi Registrasi Berhasil

### Cek Database:
```powershell
# Lihat semua wajah terdaftar
python example_client.py
# Pilih opsi 9: List registered faces
```

Atau lewat API:
```powershell
curl -X GET "http://localhost:8000/faces"
```

Response:
```json
{
  "status": "success",
  "count": 3,
  "faces": [
    {
      "id": "uuid-1",
      "name": "John Doe",
      "image_path": "data/registered_faces/john_doe_abc123.jpg",
      "created_at": "2024-11-21T10:00:00"
    }
  ]
}
```

---

# 6. Melakukan Pengenalan Wajah (Recognition)

## 6.1 Recognition dari Webcam (Single Capture)

### Menggunakan Interactive Client:

```powershell
python example_client.py
```

**Pilih opsi 2: Recognize face from webcam**

1. Webcam akan terbuka
2. Posisikan wajah di depan kamera
3. Tekan **SPASI** untuk recognize
4. Sistem akan menampilkan hasil:
   - ✅ **Recognized**: "John Doe (confidence: 0.92)"
   - ❓ **Unknown**: "Unknown person"

## 6.2 Recognition dari File Foto

### Cara 1: Interactive Client

```powershell
python example_client.py
```

**Pilih opsi 3: Recognize face from image**
1. Masukkan path foto: `C:\path\to\test_photo.jpg`
2. Hasil akan ditampilkan di console
3. Foto dengan bounding box akan muncul

### Cara 2: Python Script

Buat file `test_recognition.py`:

```python
import requests
import json

def recognize_face(image_path):
    """Recognize wajah dari file foto"""
    
    url = "http://localhost:8000/recognize"
    
    print(f"🔍 Mengenali wajah dalam: {image_path}")
    
    with open(image_path, "rb") as f:
        files = {"file": f}
        response = requests.post(url, files=files)
    
    result = response.json()
    
    print(json.dumps(result, indent=2))
    
    if result.get("status") == "recognized":
        name = result["name"]
        score = result["score"]
        print(f"\n✅ Teridentifikasi: {name}")
        print(f"   Confidence: {score:.2%}")
    elif result.get("status") == "unknown":
        print(f"\n❓ Wajah tidak dikenali")
    else:
        print(f"\n❌ Error: {result.get('message')}")
    
    return result

# Test recognition
recognize_face("test_images/photo1.jpg")
```

### Cara 3: Swagger UI

1. Buka: `http://localhost:8000/docs`
2. Pilih: **POST /recognize**
3. Klik **"Try it out"**
4. Upload file foto
5. Klik **"Execute"**
6. Lihat hasil di response body

### Cara 4: cURL

```powershell
curl -X POST "http://localhost:8000/recognize" `
  -F "file=@C:\path\to\test_photo.jpg"
```

## 6.3 Interpretasi Hasil Recognition

### Response Structure:

```json
{
  "status": "recognized",
  "name": "John Doe",
  "id": "uuid-string",
  "score": 0.92,
  "bbox": [120, 180, 380, 520]
}
```

### Interpretasi Score (Confidence):

| Score Range | Interpretasi | Keterangan |
|-------------|--------------|------------|
| 0.90 - 1.00 | **Sangat Tinggi** | Hampir pasti orang yang benar |
| 0.75 - 0.89 | **Tinggi** | Kemungkinan besar benar |
| 0.60 - 0.74 | **Medium** | Cukup yakin (threshold default) |
| 0.40 - 0.59 | **Rendah** | Kurang yakin, perlu verifikasi |
| < 0.40 | **Sangat Rendah** | Kemungkinan bukan orang yang sama |

**Threshold Default**: 0.6 (dapat diubah di `app/core/config.py`)

---

# 7. Monitoring Berkelanjutan (Continuous Monitoring)

## 7.1 Overview Fitur Monitoring

Sistem mendukung **continuous monitoring** untuk:
- ✅ **Webcam** - Monitor kamera lokal secara real-time
- ✅ **CCTV/RTSP** - Monitor stream CCTV melalui RTSP
- ✅ **Auto-detect** - Deteksi dan kenali wajah otomatis
- ✅ **Logging** - Simpan semua aktivitas ke log file
- ✅ **Alerts** - Notifikasi untuk wajah tidak dikenal

## 7.2 Monitoring dengan Webcam

### Cara 1: Menggunakan Interactive Client (Mudah)

```powershell
python example_client.py
```

**Pilih opsi 7: Start continuous monitoring (webcam)**

Sistem akan:
1. Membuka webcam
2. Mendeteksi wajah secara real-time
3. Menampilkan nama jika recognized
4. Menyimpan log setiap deteksi
5. Menampilkan kotak merah untuk unknown, hijau untuk recognized

**Kontrol:**
- **SPASI**: Pause/resume monitoring
- **S**: Simpan screenshot
- **Q**: Quit monitoring

Output log:
```
2024-11-21 14:30:15 | RECOGNIZED | John Doe | confidence: 0.92
2024-11-21 14:30:45 | UNKNOWN    | Unknown person detected
2024-11-21 14:31:20 | RECOGNIZED | Jane Smith | confidence: 0.88
```

### Cara 2: Langsung dengan cctv_monitor.py

```powershell
# Monitor webcam default (camera 0)
python cctv_monitor.py --source 0

# Monitor webcam spesifik
python cctv_monitor.py --source 1

# Dengan custom API URL
python cctv_monitor.py --source 0 --api-url http://192.168.1.100:8000
```

**Parameter:**
- `--source`: Camera index atau RTSP URL
- `--api-url`: URL server API (default: http://localhost:8000)
- `--confidence`: Minimum confidence threshold (default: 0.6)

## 7.3 Monitoring dengan CCTV/RTSP

### Setup RTSP Configuration

Edit file `rtsp_config.py`:

```python
RTSP_CONFIGS = {
    "cctv1": {
        "url": "rtsp://admin:password@192.168.1.10:554/stream1",
        "name": "Front Door Camera",
        "description": "Main entrance CCTV"
    },
    "cctv2": {
        "url": "rtsp://admin:password@192.168.1.11:554/stream1",
        "name": "Back Door Camera",
        "description": "Service entrance CCTV"
    },
    "cctv3": {
        "url": "rtsp://192.168.1.12:8554/stream",
        "name": "Parking Lot Camera",
        "description": "Outdoor parking area"
    }
}
```

### Format RTSP URL:

**Umum:**
```
rtsp://[username]:[password]@[ip]:[port]/[path]
```

**Contoh berbagai merek:**

**Hikvision:**
```
rtsp://admin:12345@192.168.1.64:554/Streaming/Channels/101
```

**Dahua:**
```
rtsp://admin:admin@192.168.1.108:554/cam/realmonitor?channel=1&subtype=0
```

**Xiaomi:**
```
rtsp://192.168.1.100:8554/live
```

**TP-Link:**
```
rtsp://admin:admin@192.168.1.200:554/stream1
```

### Test RTSP Connection

```powershell
# Test CCTV connection
python test_cctv.py cctv1
```

Output jika berhasil:
```
==================================================
🎥 CCTV Connection Test
==================================================
Testing CCTV: cctv1
Name: Front Door Camera
URL: rtsp://admin:***@192.168.1.10:554/stream1
==================================================

✅ Successfully connected to CCTV!
Frame size: 1920x1080
FPS: 25.0

Press 'q' to quit...
```

### Start CCTV Monitoring

**Menggunakan Interactive Client:**

```powershell
python example_client.py
```

**Pilih opsi 8: Start continuous monitoring (CCTV/RTSP)**

Sistem akan menampilkan daftar CCTV tersedia:
```
Available CCTV streams:
1. cctv1: Front Door Camera
2. cctv2: Back Door Camera
3. cctv3: Parking Lot Camera

Choose CCTV (1-3): 1
```

**Langsung dengan cctv_monitor.py:**

```powershell
# Monitor CCTV by ID
python cctv_monitor.py --source cctv1

# Monitor CCTV dengan RTSP URL langsung
python cctv_monitor.py --source "rtsp://admin:password@192.168.1.10:554/stream1"

# Dengan custom confidence
python cctv_monitor.py --source cctv1 --confidence 0.7
```

### Multi-CCTV Monitoring

Untuk monitor beberapa CCTV sekaligus, jalankan multiple instance:

```powershell
# Terminal 1
python cctv_monitor.py --source cctv1

# Terminal 2
python cctv_monitor.py --source cctv2

# Terminal 3
python cctv_monitor.py --source cctv3
```

## 7.4 Logging dan Alerts

### Format Log

Log disimpan di: `logs/monitoring_YYYYMMDD.log`

Contoh:
```
2024-11-21 14:30:15 | SOURCE: webcam_0 | RECOGNIZED | John Doe | confidence: 0.92
2024-11-21 14:30:45 | SOURCE: webcam_0 | UNKNOWN    | Unknown person detected
2024-11-21 14:31:20 | SOURCE: cctv1    | RECOGNIZED | Jane Smith | confidence: 0.88
2024-11-21 14:31:50 | SOURCE: cctv1    | UNKNOWN    | Unknown person detected
```

### Konfigurasi Alert

Edit `cctv_monitor.py` untuk custom alerts:

```python
# Tambahkan di function recognize_face()
if result.get("status") == "unknown":
    # Send email alert
    send_alert_email(f"Unknown person detected at {source_name}")
    
    # Play sound alert
    import winsound
    winsound.Beep(1000, 500)  # Beep 1000Hz for 500ms
    
    # Save alert image
    alert_path = f"alerts/unknown_{datetime.now():%Y%m%d_%H%M%S}.jpg"
    cv2.imwrite(alert_path, frame)
```

---

# 8. Analisis Log dan Laporan

## 8.1 Viewing Logs dengan Interactive Client

```powershell
python example_client.py
```

**Pilih opsi 9: View monitoring logs**

Menu akan muncul:
```
==================================================
📊 Monitoring Logs Viewer
==================================================
1. 📋 Show all logs (latest first)
2. 🔍 Filter logs by date
3. 👤 Filter logs by person name
4. ⚠️  Show only unknown detections
5. 📊 Show statistics summary
6. 💾 Export logs to CSV
7. 🔙 Back to main menu
==================================================
Choose option (1-7):
```

### Opsi 1: Show All Logs
Menampilkan 50 log terbaru:
```
================================================
📋 Latest 50 logs:
================================================
2024-11-21 14:35:42 | RECOGNIZED | John Doe | confidence: 0.92
2024-11-21 14:35:15 | UNKNOWN | Unknown person
2024-11-21 14:34:50 | RECOGNIZED | Jane Smith | confidence: 0.88
...
```

### Opsi 2: Filter by Date
```
Enter date (YYYY-MM-DD): 2024-11-21

Found 150 logs for 2024-11-21:
14:35:42 | RECOGNIZED | John Doe | 0.92
14:35:15 | UNKNOWN | Unknown person
...
```

### Opsi 3: Filter by Person Name
```
Enter person name: John

Found 25 logs for 'John':
2024-11-21 14:35:42 | John Doe | 0.92
2024-11-21 14:20:15 | John Doe | 0.89
...
```

### Opsi 4: Show Only Unknown
```
Found 15 unknown detections:
2024-11-21 14:35:15 | Unknown person
2024-11-21 14:10:30 | Unknown person
...
```

### Opsi 5: Statistics Summary
```
================================================
📊 Monitoring Statistics Summary
================================================
Total logs: 250
Date range: 2024-11-21 to 2024-11-21
================================================

Recognition Statistics:
  ✅ Recognized: 235 (94.0%)
  ❓ Unknown: 15 (6.0%)

Top 5 Most Detected:
  1. John Doe: 85 times
  2. Jane Smith: 70 times
  3. Bob Wilson: 50 times
  4. Alice Brown: 30 times
  5. Charlie Davis: 25 times

Hourly Distribution:
  08:00-09:00: 45 detections
  09:00-10:00: 38 detections
  10:00-11:00: 42 detections
  ...
```

### Opsi 6: Export to CSV
```
Enter output filename [logs_export.csv]: attendance_nov21.csv

✅ Successfully exported 250 logs to: attendance_nov21.csv
```

CSV format:
```csv
timestamp,status,name,confidence,source
2024-11-21 14:35:42,recognized,John Doe,0.92,webcam_0
2024-11-21 14:35:15,unknown,Unknown,0.00,cctv1
2024-11-21 14:34:50,recognized,Jane Smith,0.88,webcam_0
```

## 8.2 Langsung dengan view_logs.py

```powershell
# Lihat semua log
python view_logs.py

# Lihat log tanggal tertentu
python view_logs.py --date 2024-11-21

# Filter by person
python view_logs.py --person "John Doe"

# Show statistics
python view_logs.py --stats

# Export to CSV
python view_logs.py --export attendance.csv

# Kombinasi filter
python view_logs.py --date 2024-11-21 --person "John" --export john_nov21.csv
```

## 8.3 Analisis Log dengan Python Script

Buat file `analyze_attendance.py`:

```python
import pandas as pd
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

def analyze_attendance(log_file):
    """Analisis pola kehadiran dari log"""
    
    # Baca log
    df = pd.read_csv(log_file)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Filter hanya recognized
    df_recognized = df[df['status'] == 'recognized']
    
    # Statistik per orang
    person_stats = df_recognized.groupby('name').agg({
        'timestamp': ['count', 'min', 'max']
    }).round(2)
    
    print("📊 Attendance Statistics:")
    print(person_stats)
    
    # Jam puncak
    df_recognized['hour'] = df_recognized['timestamp'].dt.hour
    hourly = df_recognized.groupby('hour').size()
    
    print("\n📈 Peak Hours:")
    print(hourly.sort_values(ascending=False).head(5))
    
    # Plot
    hourly.plot(kind='bar', title='Detections by Hour')
    plt.xlabel('Hour')
    plt.ylabel('Number of Detections')
    plt.savefig('attendance_analysis.png')
    plt.show()
    
    return df_recognized

# Jalankan analisis
analyze_attendance('logs_export.csv')
```

## 8.4 Membuat Laporan Otomatis

Buat file `generate_report.py`:

```python
import pandas as pd
from datetime import datetime
import os

def generate_daily_report(date_str):
    """Generate daily attendance report"""
    
    log_file = f"logs/monitoring_{date_str.replace('-', '')}.log"
    
    if not os.path.exists(log_file):
        print(f"❌ Log file not found: {log_file}")
        return
    
    # Parse log file
    logs = []
    with open(log_file, 'r') as f:
        for line in f:
            parts = line.strip().split(' | ')
            if len(parts) >= 4:
                logs.append({
                    'timestamp': parts[0],
                    'status': parts[1].strip(),
                    'name': parts[2].strip(),
                    'confidence': parts[3].split(':')[-1].strip() if len(parts) > 3 else '0.0'
                })
    
    df = pd.DataFrame(logs)
    
    # Generate report
    report = f"""
====================================================================
📊 DAILY ATTENDANCE REPORT
====================================================================
Date: {date_str}
Generated: {datetime.now():%Y-%m-%d %H:%M:%S}
====================================================================

📈 SUMMARY:
  Total Detections: {len(df)}
  Recognized: {len(df[df['status'] == 'RECOGNIZED'])}
  Unknown: {len(df[df['status'] == 'UNKNOWN'])}

👥 ATTENDANCE LIST:
"""
    
    # List semua orang yang terdeteksi
    recognized = df[df['status'] == 'RECOGNIZED']
    for name in recognized['name'].unique():
        person_logs = recognized[recognized['name'] == name]
        first_seen = person_logs['timestamp'].iloc[0]
        last_seen = person_logs['timestamp'].iloc[-1]
        count = len(person_logs)
        
        report += f"\n  ✅ {name}\n"
        report += f"     First seen: {first_seen}\n"
        report += f"     Last seen: {last_seen}\n"
        report += f"     Total detections: {count}\n"
    
    # Unknown detections
    unknown_count = len(df[df['status'] == 'UNKNOWN'])
    if unknown_count > 0:
        report += f"\n⚠️  ALERTS:\n"
        report += f"   {unknown_count} unknown person(s) detected\n"
    
    report += "\n" + "="*68 + "\n"
    
    # Save report
    report_file = f"reports/daily_report_{date_str}.txt"
    os.makedirs('reports', exist_ok=True)
    
    with open(report_file, 'w') as f:
        f.write(report)
    
    print(report)
    print(f"✅ Report saved to: {report_file}")

# Generate report untuk hari ini
generate_daily_report(datetime.now().strftime('%Y-%m-%d'))
```

---

# 9. Mengelola Database Wajah

## 9.1 Melihat Semua Wajah Terdaftar

### Cara 1: Interactive Client
```powershell
python example_client.py
# Pilih opsi 9: List all registered faces
```

Output:
```
==================================================
📋 Registered Faces
==================================================
Total: 3 faces

1. John Doe (ID: a1b2c3d4-e5f6-7890-abcd-ef1234567890)
   Created: 2024-11-21 10:00:00
   
2. Jane Smith (ID: b2c3d4e5-f6a7-8901-bcde-f12345678901)
   Created: 2024-11-21 10:05:00
   
3. Bob Wilson (ID: c3d4e5f6-a7b8-9012-cdef-123456789012)
   Created: 2024-11-21 10:10:00
==================================================
```

### Cara 2: API Call
```powershell
curl -X GET "http://localhost:8000/faces"
```

### Cara 3: Python Script
```python
import requests

response = requests.get("http://localhost:8000/api/faces")
data = response.json()

print(f"Total wajah terdaftar: {data['count']}")
for face in data['faces']:
    print(f"- {face['name']} (ID: {face['id']})")
```

## 9.2 Mencari Wajah Spesifik

### By Name (Manual Filter):
```python
import requests

def find_by_name(name):
    response = requests.get("http://localhost:8000/api/faces")
    faces = response.json()['faces']
    
    results = [f for f in faces if name.lower() in f['name'].lower()]
    
    for face in results:
        print(f"Found: {face['name']} (ID: {face['id']})")
    
    return results

# Cari
find_by_name("John")
```

### By ID:
```powershell
curl -X GET "http://localhost:8000/faces/{face-id}"
```

## 9.3 Menghapus Wajah dari Database

### Via API:
```powershell
# Ganti {face-id} dengan ID sebenarnya
curl -X DELETE "http://localhost:8000/faces/{face-id}"
```

### Python Script:
```python
import requests

def delete_face(face_id):
    url = f"http://localhost:8000/faces/{face_id}"
    response = requests.delete(url)
    
    result = response.json()
    
    if result['status'] == 'success':
        print(f"✅ Wajah berhasil dihapus")
    else:
        print(f"❌ Gagal menghapus")

# Hapus wajah
delete_face("uuid-disini")
```

## 9.4 Backup dan Restore Database

### Backup Database:

```powershell
# Copy file database
Copy-Item "data\db.sqlite3" "backup\db_backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').sqlite3"

# Backup registered faces folder
Copy-Item -Recurse "data\registered_faces" "backup\registered_faces_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
```

### Restore Database:

```powershell
# Stop server dulu, lalu:
Copy-Item "backup\db_backup_20241121_100000.sqlite3" "data\db.sqlite3"
Copy-Item -Recurse "backup\registered_faces_20241121_100000" "data\registered_faces"
```

### Export ke JSON:

```python
import requests
import json

# Get all faces
response = requests.get("http://localhost:8000/api/faces")
data = response.json()

# Save to JSON
with open("backup_faces.json", "w") as f:
    json.dump(data, f, indent=2)

print("✅ Backup berhasil ke backup_faces.json")
```

---

# 10. Workflow Penggunaan Harian

## 10.1 Sistem Absensi (Use Case)

### Setup Awal (Sekali):

**Day 1: Registrasi Semua Karyawan**

1. Siapkan foto karyawan di struktur folder
2. Jalankan batch registration:
```powershell
python batch_register_folders.py
```

### Penggunaan Harian:

**Pagi: Absen Masuk**

```powershell
# Start monitoring di pintu masuk
python cctv_monitor.py --source cctv1

# Atau menggunakan webcam
python cctv_monitor.py --source 0
```

Sistem akan otomatis:
- ✅ Deteksi wajah yang masuk
- ✅ Log semua aktivitas
- ✅ Tampilkan nama di layar

**Sore: Generate Laporan**

```powershell
# View logs dan export
python example_client.py
# Pilih opsi 9 -> Export to CSV

# Atau langsung
python view_logs.py --date 2024-11-21 --export attendance_today.csv
```

## 10.2 Security Monitoring (Use Case)

### 24/7 Monitoring Setup:

```powershell
# Terminal 1: Monitor pintu depan
python cctv_monitor.py --source cctv1

# Terminal 2: Monitor pintu belakang
python cctv_monitor.py --source cctv2

# Terminal 3: Monitor area parkir
python cctv_monitor.py --source cctv3
```

### Alert Configuration:

Edit `cctv_monitor.py`:

```python
# Tambahkan alert untuk unknown person
if result.get("status") == "unknown":
    # Log dengan priority tinggi
    logger.warning(f"⚠️  ALERT: Unknown person at {source_name}")
    
    # Save screenshot
    alert_dir = "alerts"
    os.makedirs(alert_dir, exist_ok=True)
    alert_path = f"{alert_dir}/alert_{datetime.now():%Y%m%d_%H%M%S}.jpg"
    cv2.imwrite(alert_path, frame)
    
    # Send notification (implement sesuai kebutuhan)
    # send_telegram_alert(alert_path)
    # send_email_alert(alert_path)
```

## 10.3 Event Check-in (Use Case)

```python
# Script: event_checkin.py
import requests
import cv2
from datetime import datetime

def event_kiosk():
    """Check-in kiosk untuk event"""
    
    print("=" * 60)
    print("📋 EVENT CHECK-IN KIOSK")
    print("=" * 60)
    
    cap = cv2.VideoCapture(0)
    attendees = set()  # Track unique attendees
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Display instructions
        cv2.putText(frame, "Press SPACE to check-in", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, f"Checked in: {len(attendees)} people", (10, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.imshow('Event Check-in', frame)
        
        key = cv2.waitKey(1)
        
        if key == ord('q'):
            break
        elif key == ord(' '):
            # Save and recognize
            cv2.imwrite("temp_checkin.jpg", frame)
            
            with open("temp_checkin.jpg", "rb") as f:
                files = {"file": f}
                response = requests.post(
                    "http://localhost:8000/recognize",
                    files=files
                )
            
            result = response.json()
            
            if result.get("status") == "recognized":
                name = result["name"]
                
                if name not in attendees:
                    attendees.add(name)
                    
                    # Log check-in
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    with open("event_attendance.txt", "a") as f:
                        f.write(f"{timestamp} | {name}\n")
                    
                    print(f"✅ Welcome, {name}! You're checked in.")
                else:
                    print(f"ℹ️  {name} already checked in.")
            else:
                print("❌ Not recognized. Please register first.")
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Print summary
    print("\n" + "=" * 60)
    print(f"📊 EVENT SUMMARY")
    print("=" * 60)
    print(f"Total attendees: {len(attendees)}")
    print("Attendees list:")
    for i, name in enumerate(sorted(attendees), 1):
        print(f"  {i}. {name}")

# Run kiosk
event_kiosk()
```

---

# 11. Tips dan Best Practices

## 11.1 Tips Mendapatkan Hasil Recognition Terbaik

### 1. **Kualitas Foto Registrasi**
- ✅ Gunakan foto dengan pencahayaan baik
- ✅ Wajah frontal (straight to camera)
- ✅ Ekspresi netral
- ✅ Resolusi minimal 640x480
- ✅ Hindari bayangan di wajah

### 2. **Konsistensi**
- ✅ Gunakan kondisi pencahayaan yang mirip saat registrasi dan recognition
- ✅ Jika memakai kacamata saat registrasi, pakai juga saat recognition
- ✅ Angle kamera yang sama

### 3. **Multiple Photos per Person**
Untuk akurasi lebih baik, daftarkan 2-3 foto per orang dengan kondisi berbeda:
```
- john_doe_001.jpg (wajah lurus)
- john_doe_002.jpg (sedikit miring)
- john_doe_003.jpg (dengan kacamata, jika relevan)
```

### 4. **Adjust Threshold**
Edit `app/core/config.py`:
```python
RECOGNITION_THRESHOLD = 0.6  # Default

# Untuk akurasi lebih tinggi (lebih strict):
RECOGNITION_THRESHOLD = 0.75

# Untuk lebih toleran:
RECOGNITION_THRESHOLD = 0.50
```

## 11.2 Performance Optimization

### 1. **Untuk Speed**
- Gunakan GPU (CUDA) jika tersedia
- Resize frame input menjadi 1280x720 max
- Gunakan format JPEG (lebih cepat dari PNG)
- Kurangi FPS monitoring jika tidak perlu real-time

### 2. **Untuk Akurasi**
- Gunakan foto berkualitas tinggi
- Pastikan wajah cukup besar dalam frame (min 100x100 pixel)
- Hindari motion blur
- Multiple photos per person

### 3. **Database Management**
- Backup database secara berkala
- Clean up data lama yang tidak terpakai
- Monitor ukuran database
- Archive old logs regularly

## 11.3 CCTV Best Practices

### 1. **Network Optimization**
```python
# Gunakan lower resolution untuk RTSP jika bandwidth terbatas
# Edit RTSP URL untuk sub-stream:
# Main stream: /Streaming/Channels/101
# Sub stream:  /Streaming/Channels/102
```

### 2. **Camera Placement**
- ✅ Height: 1.5-2m dari lantai
- ✅ Angle: Slight downward (10-15 degrees)
- ✅ Distance: 1-3m dari subject
- ✅ Lighting: Avoid backlight

### 3. **Buffer Management**
```python
# Tambahkan di cctv_monitor.py untuk reduce latency
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
```

## 11.4 Security Best Practices

### Production Deployment:
```python
# Tambahkan di app/main.py untuk production

# 1. API Key Authentication
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = "your-secret-key"
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")

# 2. Rate Limiting
from slowapi import Limiter
limiter = Limiter(key_func=lambda: "global")

@app.post("/recognize")
@limiter.limit("10/minute")
async def recognize_limited():
    pass

# 3. HTTPS Only
# Deploy behind nginx with SSL certificate
```

## 11.5 Logging Best Practices

### 1. **Log Rotation**
Implement automatic log rotation:

```python
# Tambahkan di cctv_monitor.py
import logging
from logging.handlers import RotatingFileHandler

# Max 10MB per file, keep 5 backup files
handler = RotatingFileHandler(
    'logs/monitoring.log',
    maxBytes=10*1024*1024,
    backupCount=5
)
logging.basicConfig(handlers=[handler])
```

### 2. **Regular Log Analysis**
```powershell
# Schedule daily report generation
# Buat Windows Task Scheduler task untuk:
python generate_report.py
```

### 3. **Archive Old Logs**
```powershell
# Archive logs older than 30 days
$date = (Get-Date).AddDays(-30).ToString("yyyyMMdd")
Move-Item "logs\monitoring_*.log" "archive\"
```

---

# 12. Troubleshooting

## 12.1 Common Issues

### Issue: "No face detected"

**Penyebab:**
- Wajah terlalu kecil
- Pencahayaan buruk
- Wajah tidak frontal

**Solusi:**
```python
# Lower detection confidence di config.py
DETECTION_CONFIDENCE = 0.3  # Default: 0.5
```

### Issue: "Unknown person" padahal sudah terdaftar

**Penyebab:**
- Foto registrasi dan recognition berbeda (pencahayaan, angle)
- Threshold terlalu tinggi

**Solusi:**
1. Cek similarity score:
```python
# Akan menampilkan score meskipun unknown
print(result['score'])  # Jika > 0.5 tapi < 0.6, turunkan threshold
```

2. Lower threshold:
```python
RECOGNITION_THRESHOLD = 0.55  # Default: 0.6
```

3. Re-register dengan foto lebih baik

### Issue: Webcam tidak terdeteksi / layar hitam

**Penyebab:**
- Menggunakan camera index yang salah
- Multiple cameras di sistem

**Solusi:**
```powershell
# Deteksi semua kamera
python detect_cameras.py

# Test kamera spesifik
python quick_camera_test.py 0
python quick_camera_test.py 1

# Gunakan kamera yang benar
python example_client.py --camera 1
```

### Issue: CCTV stream tidak terhubung

**Penyebab:**
- RTSP URL salah
- Network issue
- CCTV credentials salah

**Solusi:**
```powershell
# Test koneksi CCTV
python test_cctv.py cctv1

# Test dengan RTSP URL langsung
python cctv_monitor.py --source "rtsp://admin:password@192.168.1.10:554/stream1"

# Cek network connectivity
ping 192.168.1.10
```

### Issue: Server lambat

**Penyebab:**
- Model besar
- CPU inference
- Frame resolution terlalu besar

**Solusi:**
1. Resize frame sebelum process
2. Enable GPU (jika ada)
3. Reduce FPS monitoring
```python
# Di cctv_monitor.py
time.sleep(0.1)  # Process 10 FPS instead of max FPS
```

### Issue: Monitoring lag/latency tinggi

**Penyebab:**
- RTSP stream buffer
- Network latency
- Processing bottleneck

**Solusi:**
```python
# Set buffer size minimal
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# Skip frames jika perlu
frame_skip = 2
frame_count = 0

while True:
    ret, frame = cap.read()
    frame_count += 1
    
    if frame_count % frame_skip != 0:
        continue
    
    # Process frame
    ...
```

### Issue: Database locked

**Solusi:**
```powershell
# Stop semua instance server dan client
# Restart server
python app/main.py
```

## 12.2 Error Messages Guide

| Error | Penyebab | Solusi |
|-------|----------|--------|
| `Import "fastapi" could not be resolved` | Package belum terinstall | `pip install -r requirements.txt` |
| `Port 8000 already in use` | Server sudah running | Stop server atau ubah port |
| `Model not found` | YOLOv8 model tidak ada | `python download_models.py` |
| `Database locked` | Multiple access | Stop semua instance, restart |
| `Invalid image file` | Format foto salah | Gunakan JPG/PNG |
| `RTSP connection failed` | CCTV tidak terhubung | Cek URL, network, credentials |
| `Camera not found` | Camera index salah | Gunakan `detect_cameras.py` |

## 12.3 Debug Mode

### Enable Debug Logging:

Edit `app/main.py`:
```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Test Individual Components:

```python
# Test detection only
from app.services.face_detector import FaceDetector
import cv2

detector = FaceDetector()
image = cv2.imread("test.jpg")
faces = detector.detect(image)
print(f"Detected {len(faces)} faces")
```

### Check Logs:
```powershell
# View recent logs
Get-Content logs\monitoring_$(Get-Date -Format 'yyyyMMdd').log -Tail 50

# View system logs
Get-Content data\logs\system.log -Tail 50

# Follow logs in real-time
Get-Content logs\monitoring_$(Get-Date -Format 'yyyyMMdd').log -Wait
```

---

# 📚 Appendix

## A. Quick Command Reference

```powershell
# Server
python app/main.py                    # Start API server
curl http://localhost:8000/health     # Check server health

# Registration
python batch_register_folders.py     # Batch register from folders
python example_client.py              # Interactive registration

# Recognition
python example_client.py              # Interactive recognition
curl -X POST http://localhost:8000/recognize -F "file=@test.jpg"

# Monitoring
python cctv_monitor.py --source 0                    # Webcam monitoring
python cctv_monitor.py --source cctv1                # CCTV monitoring
python example_client.py                             # Interactive monitoring

# Logs
python view_logs.py                                  # View logs
python view_logs.py --date 2024-11-21               # Filter by date
python view_logs.py --export attendance.csv          # Export to CSV

# Utilities
python detect_cameras.py              # Detect available cameras
python quick_camera_test.py 0         # Test specific camera
python test_cctv.py cctv1            # Test CCTV connection
python reorganize_faces.py            # Reorganize face folders
```

## B. Configuration Files

| File | Purpose |
|------|---------|
| `app/core/config.py` | Main configuration (thresholds, paths) |
| `rtsp_config.py` | CCTV/RTSP stream configuration |
| `requirements-windows.txt` | Python dependencies for Windows |
| `requirements.txt` | Python dependencies for Linux/macOS |

## C. Directory Structure

```
CCTV-Absensi/
├── app/                        # Main application
│   ├── main.py                # FastAPI server
│   ├── core/                  # Core configs
│   ├── models/                # Data models
│   ├── routes/                # API routes
│   └── services/              # Business logic
├── data/                      # Data storage
│   ├── registered_faces/      # Face database
│   ├── db.sqlite3            # SQLite database
│   └── logs/                 # System logs
├── logs/                      # Monitoring logs
│   └── monitoring_YYYYMMDD.log
├── models/                    # ML models
│   └── yolov8n-face.pt
├── example_client.py          # Interactive client
├── cctv_monitor.py           # Monitoring script
├── view_logs.py              # Log viewer
├── rtsp_config.py            # CCTV configuration
├── batch_register_folders.py # Batch registration
├── README.md                 # Project overview
└── PANDUAN_LENGKAP.md        # This guide
```

## D. API Endpoints Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Check API health |
| POST | `/register` | Register new face |
| POST | `/recognize` | Recognize face from image |
| GET | `/faces` | List all registered faces |
| GET | `/faces/{id}` | Get specific face |
| DELETE | `/faces/{id}` | Delete face |
| GET | `/docs` | Swagger UI documentation |
| GET | `/redoc` | ReDoc documentation |

## E. Keyboard Shortcuts

### During Monitoring:
- **SPACE**: Pause/Resume
- **S**: Save screenshot
- **Q**: Quit

### During Capture:
- **SPACE**: Capture/Recognize
- **ESC** or **Q**: Cancel

---

## 📞 Support & Documentation

### Available Documentation:
- **README.md** - Quick start and overview
- **PANDUAN_LENGKAP.md** - This comprehensive guide

### Getting Help:
1. ✅ Check this documentation
2. ✅ Check logs: `logs/monitoring_*.log`
3. ✅ Test with: `python example_client.py`
4. ✅ Review API docs: http://localhost:8000/docs

---

**Selamat menggunakan Face Recognition System! 🎉**

*Sistem ini mendukung monitoring berkelanjutan melalui webcam dan CCTV, dengan logging dan analisis lengkap untuk berbagai use case seperti absensi, security monitoring, dan event check-in.*

**Last Updated:** November 21, 2024
**Version:** 2.0.0
