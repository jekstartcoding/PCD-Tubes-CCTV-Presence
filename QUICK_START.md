# ✅ Face Recognition Attendance System - Quick Start

## 🎉 Status Instalasi

Semua package telah berhasil diinstall di virtual environment:

```
✅ Python 3.12.8
✅ OpenCV 4.12.0
✅ NumPy 1.26.4 (<2.0 for dlib compatibility)
✅ Pandas 2.3.3
✅ dlib 19.24.99 (pre-compiled)
✅ face-recognition 1.3.0
✅ MediaPipe 0.10.21 (hands + face mesh)
✅ Flask 3.1.2 (web dashboard)
✅ Flask-SocketIO 5.5.1 (real-time updates)
✅ Webcam terdeteksi (640x480)
```

## 🚀 Cara Menjalankan Sistem

### 🌐 WEB DASHBOARD MODE - Production Ready ⭐⭐⭐

**🏆 RECOMMENDED - Full-Featured Web Application:**

```powershell
cd web_dashboard
python app.py
```

**Access Points:**

- 🏠 **Admin Dashboard:** http://localhost:5000/
- 👤 **User Attendance:** http://localhost:5000/user/attendance-auto
- 📊 **Statistics:** http://localhost:5000/statistics
- 📋 **Attendance Records:** http://localhost:5000/attendance
- 👥 **People Management:** http://localhost:5000/people
- ⚙️ **Settings:** http://localhost:5000/settings

**Features:**

- ✅ **Auto Face Detection** - No manual button, 300ms detection interval
- ✅ **Gesture Control** - High-five gesture to trigger attendance
- ✅ **Anti-Spoofing** - Blink detection with MediaPipe Face Mesh
- ✅ **3-Second Cooldown** - Prevents duplicate entries
- ✅ **Real-time Updates** - Socket.IO for live dashboard updates
- ✅ **Photo Capture** - Saves attendance photo with timestamp
- ✅ **Structured Logs** - Daily CSV + per-user image folders
- ✅ **Admin Dashboard** - Statistics, trends, and analytics
- ✅ **Responsive UI** - Bootstrap 5 with modern design

**How It Works:**

1. **Face Detection** (auto, every 300ms)
2. **Face Recognition** (identify person)
3. **Gesture Detection** (wait for high-five)
4. **Anti-Spoofing** (blink detection)
5. **Save Attendance** (CSV + photo)
6. **3s Cooldown** (prevent duplicates)

**New Log Structure:**

```
logs/
├── attendance_daily/
│   └── attendance_YYYYMMDD.csv
└── attendance_images/
    └── {username}/
        └── {username}_YYYYMMDD_HHMMSS.jpg
```

**CSV Format:**

```csv
image_path,name,timestamp
logs/attendance_images/ahmad_fatan/ahmad_fatan_20251206_091523.jpg,ahmad_fatan,2025-12-06 09:15:23
```

---

### 📊 Dashboard Features

**Admin Dashboard (`/`):**

- Present/Late/Absent count
- Total registered people
- Weekly attendance trend (7 days)
- Recent check-ins (last 10)
- Attendance rate percentage
- System information

**Statistics Page (`/statistics`):**

- Weekly comparison chart
- Monthly overview
- Top performers
- Time distribution

**Attendance Page (`/attendance`):**

- Filter by date range
- Filter by person
- Export to Excel
- View attendance history

**People Page (`/people`):**

- View all registered people
- Individual statistics
- Photo count
- Attendance rate

**Settings Page (`/settings`):**

- Operation hours configuration
- Recognition settings (tolerance, frames)
- Anti-spoofing settings
- System preferences

---

## 🚀 Setup Awal - First Time Use

### Step 1: Collect Photos (NEW - Interactive Tool!)

**Recommended - Use Photo Collection Tool:**

```powershell
python collect_photos.py
```

**Features:**

- ✅ Real-time quality checks (brightness, size, centering)
- ✅ Interactive guide circle
- ✅ Auto-reject bad photos
- ✅ Press H for help overlay
- ✅ Tips during collection

**Manual Method (Old Way):**

Buat folder untuk setiap orang di `dataset/`:

```
dataset/
├── fadilah_akbar/
│   ├── 1.jpg
│   ├── 2.jpg
│   └── ... (5-7 photos)
├── muhammad_rafli/
│   └── ... (5-7 photos)
└── muhammad_zaky/
    └── ... (5-7 photos)
```

**Tips Dataset:**

- ✅ **5-7 foto per orang** (untuk accuracy terbaik)
- ✅ Foto wajah jelas, menghadap kamera
- ✅ Berbagai variasi: angle, ekspresi, lighting
- ✅ Hindari foto blur atau gelap
- ✅ Format: JPG, PNG, atau BMP

### Step 2: Generate Face Encodings

**Cara 1 - Double Click:**

```
build_encodings.bat
```

**Cara 2 - Manual:**

```powershell
python src/build_encodings.py
```

Output yang diharapkan:

```
=== Face Recognition Encoding Builder ===
Found 3 images for Joko
  ✓ Encoding generated for Joko
Found 2 images for Ani
  ✓ Encoding generated for Ani

Saving 5 encodings...
✓ Encodings saved to encodings/encodings.pkl

Summary:
  Total encodings: 5
  Unique people: 2
```

### Step 3: Jalankan Web Dashboard

**🏆 RECOMMENDED - Web Dashboard:**

```powershell
cd web_dashboard
python app.py
```

**Or use batch file:**

```powershell
start_web_server.bat
```

**Then open browser:**

- Admin: http://localhost:5000/
- User: http://localhost:5000/user/attendance-auto

## 🎮 Kontrol Web Dashboard

**User Attendance Page:**

- ✋ **High-five gesture** - Trigger attendance capture
- 🎥 **Auto detection** - Face detection otomatis setiap 300ms
- 👁️ **Blink detection** - Anti-spoofing aktif otomatis
- ⏱️ **3s cooldown** - Otomatis setelah sukses attendance

**Admin Dashboard:**

- 🔄 **Auto-refresh** - 30 detik sekali
- 📊 **Real-time updates** - Socket.IO untuk live data
- 📥 **Export** - Tombol export di halaman attendance
- 🔍 **Filters** - Date range dan person filters

## 📊 Output & Logs

### New Log Structure (December 2025)

**Daily CSV Files:**

```
logs/attendance_daily/
└── attendance_20251206.csv
```

Format:

```csv
image_path,name,timestamp
logs/attendance_images/ahmad_fatan/ahmad_fatan_20251206_091523.jpg,ahmad_fatan,2025-12-06 09:15:23
```

**Per-User Image Folders:**

```
logs/attendance_images/
├── ahmad_fatan/
│   ├── ahmad_fatan_20251206_091523.jpg
│   └── ahmad_fatan_20251206_143011.jpg
├── muhammad_rafli/
│   └── muhammad_rafli_20251206_092045.jpg
└── ...
```

**Documentation:**

```
logs/
├── README.md
├── attendance_daily/
│   └── README.md
└── attendance_images/
    └── README.md
```

### Face Encodings

```
encodings/encodings.pkl
```

## ⚙️ Konfigurasi (Optional)

Edit `src/config.py` untuk customization:

```python
# Recognition settings
TOLERANCE = 0.6  # 0.4 = ketat, 0.8 = longgar
FRAME_REQUIRED = 5  # konsekutif frames untuk konfirmasi

# Detection interval (ms)
DETECTION_INTERVAL = 300  # 300ms = ~3 FPS detection

# Cooldown after successful attendance
COOLDOWN_SECONDS = 3  # 3 detik

# Anti-spoofing settings
BLINK_THRESHOLD = 0.21  # Eye aspect ratio threshold
BLINK_REQUIRED = 2      # Minimal 2 blinks
BLINK_TIMEOUT = 5       # dalam 5 detik
```

**Or use Settings Page:**
Konfigurasi juga bisa dilakukan via web UI:
http://localhost:5000/settings

## 🐛 Troubleshooting

### Jika ada error "No module named..."

```powershell
# Pastikan virtual environment aktif
.\venv\Scripts\Activate

# Check packages installed
pip list
```

### Jika webcam tidak terdeteksi

1. Tutup aplikasi lain yang menggunakan webcam (Zoom, Teams, dll)
2. Restart aplikasi
3. Coba `run_demo.bat` untuk test basic detection

### Jika recognition tidak akurat

1. Tambah lebih banyak foto training (3-5 foto per orang)
2. Turunkan TOLERANCE di config.py (misal: 0.4)
3. Pastikan foto dataset berkualitas baik

## 📁 Struktur Project

```
PCD-Tubes-EAS-Face-Recognition/
├── dataset/              # ← Letakkan foto di sini
├── encodings/            # ← Hasil build_encodings
├── logs/                 # ← Attendance logs
├── src/                  # ← Source code
├── venv/                 # ← Virtual environment
├── build_encodings.bat   # ← Step 2
├── run_webcam.bat        # ← Step 3
└── run_demo.bat          # ← Test mode
```

## 📖 Documentation

Baca dokumentasi lengkap:

- `README.md` - Overview & features
- `INSTALL_WINDOWS.md` - Instalasi detail untuk Windows
- `prd.md` - Product Requirements Document

## 🎓 Untuk Tugas Kuliah

Checklist sebelum submit:

- [ ] Dataset minimal 3 orang (2-3 foto per orang)
- [ ] Screenshot sistem running
- [ ] File attendance.csv dengan beberapa record
- [ ] Source code lengkap
- [ ] README/documentation

## 💡 Tips Penggunaan

1. **Test dengan Demo Mode dulu** (`run_demo.bat`) untuk memastikan webcam bekerja
2. **Gunakan foto berkualitas baik** untuk dataset
3. **Test recognition** dengan wajah yang ada di dataset
4. **Catat hasil attendance** di logs/attendance.csv
5. **Export report** dengan menekan 'e' saat sistem running

---

**Sistem sudah siap digunakan! Good luck dengan project Anda! 🚀**

Jika ada pertanyaan, lihat troubleshooting di atas atau baca INSTALL_WINDOWS.md
