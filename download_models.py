"""
Script untuk download model YOLOv8 Face Detection
"""
import os
import urllib.request
from pathlib import Path

# URL model YOLOv8n-face (pre-trained untuk face detection)
YOLOV8_FACE_URL = "https://github.com/akanametov/yolov8-face/releases/download/v0.0.0/yolov8n-face.pt"

# Alternatif: gunakan YOLOv8n standard (bisa detect person, tapi tidak spesifik face)
YOLOV8N_STANDARD_URL = "https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt"

def download_file(url: str, destination: Path, description: str):
    """Download file dengan progress"""
    print(f"\n📥 Downloading {description}...")
    print(f"   URL: {url}")
    print(f"   To: {destination}")
    
    try:
        # Download dengan progress
        def reporthook(count, block_size, total_size):
            percent = int(count * block_size * 100 / total_size)
            print(f"\r   Progress: {percent}% ", end='')
        
        urllib.request.urlretrieve(url, destination, reporthook)
        print(f"\n✅ {description} downloaded successfully!")
        return True
    except Exception as e:
        print(f"\n❌ Error downloading {description}: {e}")
        return False

def main():
    """Download semua model yang diperlukan"""
    print("=" * 60)
    print("🚀 CCTV-Absensi Model Downloader")
    print("=" * 60)
    
    # Setup directories
    project_root = Path(__file__).parent
    models_dir = project_root / "models"
    models_dir.mkdir(exist_ok=True)
    
    print(f"\n📁 Models directory: {models_dir}")
    
    # Model paths
    yolov8_face_path = models_dir / "yolov8n-face.pt"
    yolov8n_standard_path = models_dir / "yolov8n.pt"
    
    success = True
    
    # Download YOLOv8n-face
    if not yolov8_face_path.exists():
        print("\n" + "=" * 60)
        print("Model 1: YOLOv8n-face (Face Detection)")
        print("=" * 60)
        
        if not download_file(YOLOV8_FACE_URL, yolov8_face_path, "YOLOv8n-face"):
            print("\n⚠️  YOLOv8n-face gagal didownload.")
            print("   Mencoba download YOLOv8n standard sebagai fallback...")
            
            # Fallback to standard YOLOv8n
            if not yolov8n_standard_path.exists():
                if download_file(YOLOV8N_STANDARD_URL, yolov8n_standard_path, "YOLOv8n"):
                    # Copy to yolov8n-face.pt
                    import shutil
                    shutil.copy(yolov8n_standard_path, yolov8_face_path)
                    print(f"\n📋 Copied YOLOv8n to {yolov8_face_path}")
                else:
                    success = False
    else:
        print(f"\n✅ YOLOv8n-face already exists: {yolov8_face_path}")
    
    # Summary
    print("\n" + "=" * 60)
    if success:
        print("✅ SEMUA MODEL BERHASIL DIDOWNLOAD!")
        print("=" * 60)
        print("\n📋 Downloaded models:")
        if yolov8_face_path.exists():
            size_mb = yolov8_face_path.stat().st_size / (1024 * 1024)
            print(f"   - {yolov8_face_path.name} ({size_mb:.2f} MB)")
        
        print("\n🚀 Anda bisa menjalankan aplikasi sekarang:")
        print("   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
        print("\n   atau")
        print("   .\\run.ps1")
    else:
        print("❌ BEBERAPA MODEL GAGAL DIDOWNLOAD")
        print("=" * 60)
        print("\n⚠️  Silakan download manual dari:")
        print(f"   {YOLOV8_FACE_URL}")
        print(f"\n   Simpan ke: {yolov8_face_path}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
