# 🎯 Face Recognition Attendance System

Sistem absensi otomatis berbasis face recognition menggunakan webcam dan RTSP CCTV dengan verifikasi 5-frame berurutan.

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

| Key | Fungsi |
|-----|--------|
| `q` | Quit/Keluar |
| `r` | Reset consecutive counters |
| `s` | Show attendance summary |
| `e` | Export attendance report |
| `SPACE` | Pause/Resume |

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

## 🔮 Future Features (V2)

- [ ] Web dashboard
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
