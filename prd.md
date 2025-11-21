Baik — saya akan membuat **PRD versi yang jauh lebih lengkap, lebih rinci, lebih teknis, dan lebih terstruktur**, sehingga bisa langsung diberikan ke Copilot / engineer untuk membangun proyek dari nol tanpa perlu interpretasi tambahan.

PRD ini akan bersifat **mendalam**: menjelaskan detail logika, algoritma, relasi antar modul, desain DB, data flow, contoh payload API, workflow sistem end-to-end, serta detail implementasi setiap file.

---

# 📘 **PRODUCT REQUIREMENT DOCUMENT (PRD) — Advanced Version**

## **Face Detection & Recognition System**

Menggunakan:

* **YOLOv8n-face** → Face detection
* **InsightFace** → Face embedding + recognition
* **FastAPI** → REST backend
* **Python** → main programming language
* **SQLite/Postgres** → embedding storage

---

# 🔥 **1. Purpose & Goals**

Sistem ini dibangun untuk:

1. **Mendeteksi wajah** dari gambar, video, atau RTSP stream.
2. **Mengubah wajah menjadi embedding** (vector representasi 512 dimensi).
3. **Menyimpan embedding ke database** dengan label (nama orang).
4. **Mencocokkan embedding baru terhadap database** menggunakan cosine similarity.
5. Menyediakan **REST API** agar aplikasi lain (frontend/mobile/NVR) dapat memakai sistem ini.

### Scope Sistem

✓ Face detection
✓ Face recognition
✓ Database CRUD untuk wajah
✓ API service
✗ Anti spoofing (bukan scope awal)
✗ Training ulang model (tidak perlu)

---

# 🔧 **2. System Architecture (Super Detail)**

## **2.1 Component Diagram**

```
[Client App / CCTV / Mobile App]
            |
            |  HTTP Request (image/base64/RTSP)
            v
        [FastAPI Backend]
            |
            |-- face_detector (YOLOv8-face)
            |-- face_embedder (InsightFace)
            |-- face_service (logic)
            |-- repository (DB ops)
            |
            v
      [Embedding Database]
```

## **2.2 Data Flow (End-to-end Recognition)**

1. Client mengirim gambar → `/recognize`
2. API menerima → convert ke numpy BGR
3. YOLO mendeteksi wajah → bounding box
4. Ambil face crop → normalize
5. InsightFace → generate embedding (512 dim)
6. DB → load semua embedding terdaftar
7. Cosine similarity:

   ```
   score = dot(a, b) / (||a|| * ||b||)
   ```
8. Ambil nilai tertinggi → jika > threshold → recognized
9. Return JSON:

   ```
   { name, score, bbox }
   ```

---

# 📁 **3. Folder Structure (Super Rigid + Copilot Friendly)**

```
project/
│
├── app/
│   ├── main.py                # Entry point FastAPI
│   │
│   ├── api/
│   │   ├── detect.py          # /detect endpoint
│   │   ├── recognize.py       # /recognize endpoint
│   │   ├── register.py        # /register endpoint
│   │   ├── faces.py           # /faces CRUD
│   │   ├── health.py          # /health ping
│   │   └── __init__.py
│   │
│   ├── core/
│   │   ├── config.py          # Global config
│   │   ├── logger.py          # Logging setup
│   │   └── __init__.py
│   │
│   ├── services/
│   │   ├── face_detector.py   # YOLOv8-face wrapper
│   │   ├── face_embedder.py   # InsightFace wrapper
│   │   ├── face_service.py    # Business Logic: detect+crop+embed+recognize
│   │   └── __init__.py
│   │
│   ├── db/
│   │   ├── database.py        # SQLite/Postgres engine
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── repository.py      # CRUD operations
│   │   └── __init__.py
│   │
│   ├── utils/
│   │   ├── image_utils.py     # Base64 decode, crop, resize
│   │   ├── similarity.py      # cosine similarity
│   │   ├── rtsp_reader.py     # Optional: frame generator
│   │   └── __init__.py
│   │
│   └── __init__.py
│
├── models/
│   ├── yolov8n-face.pt
│   └── insightface/
│       ├── model.onnx
│       ├── config.json
│       └── other files
│
├── data/
│   ├── registered_faces/
│   │     └── person_name_xxx.jpg
│   ├── db.sqlite3
│   └── logs/
│         └── system.log
│
├── tests/                    # pytest units
│   ├── test_detect.py
│   ├── test_recognize.py
│   └── test_register.py
│
├── requirements.txt
├── Dockerfile
└── README.md
```

---

# 💻 **4. Detailed Implementation Specification**

## **4.1 face_detector.py**

Functional Requirements:

* Load YOLOv8n-face using Ultralytics API
* Method:

  ```
  detect(image: np.ndarray) -> List[Detections]
  ```
* Must return list of dict:

  ```
  [{ "x1":..., "y1":..., "x2":..., "y2":..., "conf":... }]
  ```

---

## **4.2 face_embedder.py**

Functional Requirements:

* Load InsightFace model (ONNXRuntime)
* Accept cropped face 112×112 RGB
* Return 512-dim embedding `np.ndarray`

```
embed(face: np.ndarray) -> np.ndarray(512,)
```

Normalization:

```
embedding = embedding / np.linalg.norm(embedding)
```

---

## **4.3 face_service.py**

Ini yang menggabungkan seluruh logic.

Functions:

### `detect_faces(image) → list of bounding boxes`

* Menggunakan `face_detector`

### `extract_face(image, box) → numpy crop`

* Pastikan:

  * padding sedikit
  * konversi BGR → RGB
  * resize → (112,112)

### `get_embedding(image) → embedding`

* Panggil embedder

### `recognize(image) → {name, score}`

* Steps:

  1. detect face
  2. crop face
  3. embed
  4. DB: load all embeddings
  5. cosine similarity
  6. pick best match

---

## **4.4 Database Specification**

SQL Model:

```
Table: faces
-------------------------
id          TEXT (UUID)
name        TEXT
embedding   TEXT (JSON of float list length 512)
image_path  TEXT
created_at  TIMESTAMP
```

Repository Functions:

* `add_face(name, embedding, image_path)`
* `get_all_faces()`
* `delete_face(id)`
* `update_face(id, new_embedding)`

---

# 🌐 **5. API Contract (Super Clear)**

## **5.1 POST /detect**

Request:

* multipart file "image"

Response:

```json
{
  "faces": [
    {
      "bbox": [x1, y1, x2, y2],
      "conf": 0.97
    }
  ]
}
```

---

## **5.2 POST /register**

Request:

```json
{
  "name": "John Doe",
  "image": "<base64 string>"
}
```

Response:

```json
{
  "status": "success",
  "id": "uuid",
  "name": "John Doe"
}
```

---

## **5.3 POST /recognize**

Request:

```json
{
  "image": "<base64>"
}
```

Response:

```json
{
  "name": "John Doe",
  "score": 0.92,
  "bbox": [10, 20, 120, 160]
}
```

If unknown:

```json
{
  "name": "unknown",
  "score": 0.41
}
```

---

## **5.4 GET /faces**

Return all registered faces

---

## **5.5 DELETE /faces/{id}**

Delete face by UUID

---

# 🧪 **6. Testing Specification**

## Unit tests:

* test YOLO detection
* test embedding shape & normalization
* test cosine similarity
* test API endpoints

---

# 🐳 **7. Docker Deployment**

Dockerfile must:

1. Use Python 3.10 base
2. Install ONNXRuntime
3. Install Ultralytics
4. Copy models/
5. Expose port 8000
6. Run uvicorn main:app

---

# 🧠 **8. Performance Requirements**

* Detection speed: **< 40 ms**
* Embedding: **< 25 ms**
* Recognition DB (1000 faces): **< 10 ms**

---

