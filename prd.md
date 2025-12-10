# 📄 **PRD — Face Recognition Attendance System (Using face_recognition Library)**

**Version:** 1.0
**Author:** User
**Goal:** Membangun sistem absensi otomatis berbasis face recognition menggunakan webcam dan RTSP CCTV, dengan metode verifikasi 5-frame berurutan, logging absen, dan dataset wajah sederhana.

---

# 1. 🎯 **Tujuan Produk**

Sistem absensi otomatis yang mendeteksi wajah secara real-time dari:

* Webcam laptop (`cv2.VideoCapture(0)`)
* CCTV via RTSP (`rtsp://...`)

Kemudian:

* Mendeteksi wajah → mengenali wajah → mencocokkan ke dataset
* Wajah harus terlihat **minimal 5 frame berturut-turut** untuk dianggap valid
* Setelah valid → otomatis mencatat kehadiran (nama + waktu)
* Menampilkan bounding box dan nama di layar
* Menyimpan log absensi (CSV)

Tidak ada server, tidak ada API. Ini aplikasi standalone Python.

---

# 2. 🧱 **Arsitektur & Tech Stack**

### **2.1 Tech Stack**

* Python 3.10+
* face_recognition (dlib)
* OpenCV
* Numpy
* Pandas (untuk logging CSV)
* datetime (untuk timestamp)

### **2.2 Arsitektur Sederhana**

```
+------------------+
|   Video Source   |  <- Webcam or RTSP
+--------+---------+
         |
         v
+------------------------+
|   Face Detection       |
|   (face_recognition)   |
+------------------------+
         |
         v
+------------------------+
|   Face Encoding        |
|   (128-d embedding)    |
+------------------------+
         |
         v
+------------------------+
|  Recognition Matching  |
+------------------------+
         |
         v
+---------------------------+
|  Frame Consecutive Check  |
|   (min 5 frames)          |
+---------------------------+
         |
         v
+---------------------------+
|   Attendance Logging      |
+---------------------------+
```

---

# 3. 📂 **Struktur Folder**

```
project/
│
├── dataset/
│   ├── person1/
│   │   ├── 1.jpg
│   │   ├── 2.jpg
│   │   └── ...
│   ├── person2/
│   └── ...
│
├── encodings/
│   └── encodings.pkl        # Generated automatically
│
├── logs/
│   └── attendance.csv       # Auto-generated
│
├── src/
│   ├── build_encodings.py   # Generate embeddings
│   ├── video_stream.py      # Handles webcam/RTSP stream
│   ├── recognizer.py        # Core recognition logic
│   ├── attendance.py        # Logging logic
│   ├── config.py            # All settings (RTSP URL, frame threshold)
│   └── main.py              # Entry point
│
├── requirements.txt
└── README.md
```

---

# 4. ⚙️ **Detail Fitur**

## **4.1 Dataset Wajah**

* User menempatkan folder per orang:

```
dataset/Joko/1.jpg
dataset/Joko/2.jpg
dataset/Ani/1.jpg
dataset/Ani/2.jpg
```

* Minimal 1 foto per orang
* Foto harus wajah jelas, menghadap kamera, tidak blur

---

## **4.2 Pembuatan Encoding (build_encodings.py)**

Script melakukan:

* Load seluruh gambar dari dataset
* Deteksi wajah di setiap gambar
* Ambil embedding 128D
* Simpan ke file `encodings.pkl`

Format encodings.pkl:

```python
{
  "encodings": [np.array([...]), ...],
  "names": ["Joko", "Ani", ...]
}
```

---

## **4.3 Deteksi + Recognisi Real-Time (recognizer.py)**

### Proses:

1. Baca frame dari video stream
2. Konversi ke RGB
3. Deteksi lokasi wajah
4. Generate encoding wajah
5. Bandingkan dengan dataset encoding
6. Ambil nama dengan jarak terkecil
7. Tampilkan bounding box + nama

### Threshold:

* default: 0.6 (standar face_recognition)

---

## **4.4 Frame Consecutive Verification**

Agar seseorang dianggap hadir:

* Nama harus muncul **5 frame berturut-turut**
* Setelah dikonfirmasi:

  * Ditandai sebagai "Hadir"
  * Tidak akan dicatat lagi selama sesi berjalan

Disimpan dalam dictionary:

```python
consecutive_counter[name] += 1
```

Ketika ≥ 5 → dianggap valid

---

## **4.5 Attendance Logging (attendance.py)**

Format `logs/attendance.csv`:

```
timestamp, name
2025-01-21 09:02:11, Joko
2025-01-21 09:03:45, Ani
```

Jika seseorang sudah absen hari itu → jangan catat 2x.

---

## **4.6 RTSP + Webcam Support (video_stream.py)**

Program harus mendukung:

### Webcam:

```
VideoStream(0)
```

### RTSP:

```
VideoStream("rtsp://192.168.137.84:8554/Streaming/Channels/101")
```

Jika koneksi RTSP terputus:

* Script mencoba reconnect setiap 2 detik

---

## **4.7 Display/GUI**

Menggunakan OpenCV:

* Bounding box (rectangle)
* Nama orang (text)
* FPS counter
* Status "ABSEN TERCATAT" ketika valid

---

# 5. 🛠️ **File yang Harus Dibuat**

## ✔ `src/config.py`

Berisi semua parameter:

```python
RTSP_URL = "rtsp://192.168.137.84:8554/Streaming/Channels/101"
FRAME_REQUIRED = 5
TOLERANCE = 0.6
VIDEO_SOURCE = 0  # use RTSP_URL if using CCTV
```

---

## ✔ `src/build_encodings.py`

Generate encodings dari dataset.

---

## ✔ `src/video_stream.py`

Class wrapper VideoCapture:

* auto reconnect
* yield frames

---

## ✔ `src/recognizer.py`

Core logic:

* load encodings
* detection
* recognition
* consecutive check
* annotate frame

---

## ✔ `src/attendance.py`

Menyimpan log ke CSV.

---

## ✔ `src/main.py`

Entry point:

* Load config
* Start video stream
* Loop recognition
* Display result

---

# 6. 🧪 **Workflow Penggunaan**

### **Step 1 — Masukkan dataset ke folder `dataset/`**

```
dataset/Joko/*.jpg
dataset/Ani/*.jpg
```

### **Step 2 — Generate Encodings**

```
python src/build_encodings.py
```

### **Step 3 — Mulai Absensi**

```
python src/main.py
```

### **Step 4 — Lihat log absensi**

```
logs/attendance.csv
```

---

# 7. 🧩 Future Improvements (Opsional)

PRD ini hanya untuk v1 (MVP). V2 dapat menambahkan:

* Web dashboard absensi
* API server (FastAPI)
* Database SQLite
* Multi-camera (multi-thread)
* Face tracking (BYTETrack)

---

# 8. ✔ Apa output akhir PRD ini?

Dokumen ini akan menghasilkan:

* Struktur project yang rapi
* Source code skeleton yang jelas
* Sangat cocok untuk Copilot membangunnya langsung
* Tidak terlalu kompleks (beda dengan YOLO/InsightFace)
* Bisa langsung kamu eksekusi di ThinkPad T490

---