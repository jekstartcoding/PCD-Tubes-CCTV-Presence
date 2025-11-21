"""
Script untuk menampilkan summary sistem Face Recognition
"""
import sys
from pathlib import Path


def check_environment():
    """Check Python environment"""
    print("\n" + "=" * 70)
    print("🐍 PYTHON ENVIRONMENT")
    print("=" * 70)
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    
    # Check if in virtual environment
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    print(f"Virtual environment: {'✅ Yes' if in_venv else '❌ No (Please activate venv!)'}")


def check_packages():
    """Check installed packages"""
    print("\n" + "=" * 70)
    print("📦 INSTALLED PACKAGES")
    print("=" * 70)
    
    required_packages = [
        "fastapi",
        "uvicorn",
        "ultralytics",
        "opencv-python",
        "numpy",
        "sqlalchemy",
        "pillow",
        "pydantic",
        "requests",
    ]
    
    optional_packages = [
        ("deepface", "DeepFace (Primary backend)"),
        ("insightface", "InsightFace (Alternative backend)"),
        ("face_recognition", "Face Recognition (Fallback)"),
    ]
    
    print("\n✅ Core packages:")
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} (NOT INSTALLED!)")
    
    print("\n🔧 Face recognition backends:")
    backend_available = False
    for package, desc in optional_packages:
        try:
            __import__(package)
            print(f"   ✅ {desc}")
            backend_available = True
        except ImportError:
            print(f"   ⚠️  {desc} (not installed)")
    
    if not backend_available:
        print("\n   ❌ NO BACKEND AVAILABLE! Install at least one:")
        print("      pip install deepface")


def check_models():
    """Check model files"""
    print("\n" + "=" * 70)
    print("🤖 MODELS")
    print("=" * 70)
    
    project_root = Path.cwd()
    models_dir = project_root / "models"
    
    if not models_dir.exists():
        print("   ❌ models/ directory not found!")
        return
    
    yolov8_face = models_dir / "yolov8n-face.pt"
    
    if yolov8_face.exists():
        size_mb = yolov8_face.stat().st_size / (1024 * 1024)
        print(f"   ✅ YOLOv8n-face ({size_mb:.2f} MB)")
    else:
        print("   ❌ YOLOv8n-face NOT FOUND!")
        print("      Run: python download_models.py")


def check_dataset():
    """Check dataset structure"""
    print("\n" + "=" * 70)
    print("📁 DATASET")
    print("=" * 70)
    
    project_root = Path.cwd()
    faces_dir = project_root / "data" / "registered_faces"
    
    if not faces_dir.exists():
        print("   ⚠️  data/registered_faces/ directory not found")
        print("      Create with: mkdir data\\registered_faces")
        return
    
    # Count person folders
    person_folders = [d for d in faces_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
    
    if not person_folders:
        print("   ⚠️  No person folders found")
        print("      Structure: registered_faces/nama_orang/nama_orang_001.jpg")
        return
    
    print(f"   📊 Total persons: {len(person_folders)}")
    
    total_images = 0
    for person_folder in person_folders:
        images = list(person_folder.glob("*.jpg")) + list(person_folder.glob("*.jpeg")) + \
                 list(person_folder.glob("*.png"))
        total_images += len(images)
        print(f"   👤 {person_folder.name}: {len(images)} foto")
    
    print(f"\n   📸 Total images: {total_images}")


def check_database():
    """Check database"""
    print("\n" + "=" * 70)
    print("💾 DATABASE")
    print("=" * 70)
    
    project_root = Path.cwd()
    db_file = project_root / "data" / "faces.db"
    
    if db_file.exists():
        size_kb = db_file.stat().st_size / 1024
        print(f"   ✅ Database exists ({size_kb:.2f} KB)")
        
        # Try to count records
        try:
            import sqlite3
            conn = sqlite3.connect(db_file)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM faces")
            count = cursor.fetchone()[0]
            conn.close()
            print(f"   📊 Registered faces: {count}")
        except Exception as e:
            print(f"   ⚠️  Cannot read database: {e}")
    else:
        print("   ⚠️  Database not created yet")
        print("      Will be created on first registration")


def check_scripts():
    """Check utility scripts"""
    print("\n" + "=" * 70)
    print("🛠️  UTILITY SCRIPTS")
    print("=" * 70)
    
    project_root = Path.cwd()
    scripts = {
        "download_models.py": "Download YOLOv8 model",
        "reorganize_faces.py": "Reorganize dataset structure",
        "batch_register_folders.py": "Batch register from folders",
        "run.ps1": "Run server (Windows)",
    }
    
    for script, desc in scripts.items():
        script_path = project_root / script
        status = "✅" if script_path.exists() else "❌"
        print(f"   {status} {script:30s} - {desc}")


def main():
    """Main function"""
    print("=" * 70)
    print("📊 FACE RECOGNITION SYSTEM - STATUS CHECK")
    print("=" * 70)
    
    check_environment()
    check_packages()
    check_models()
    check_dataset()
    check_database()
    check_scripts()
    
    print("\n" + "=" * 70)
    print("💡 NEXT STEPS")
    print("=" * 70)
    print("""
1. ✅ Pastikan semua packages terinstall
2. ✅ Download model: python download_models.py
3. ✅ Setup dataset structure di registered_faces/
4. ✅ Run batch register: python batch_register_folders.py
5. ✅ Start server: uvicorn app.main:app --reload
6. ✅ Test API: http://localhost:8000/docs
    """)
    print("=" * 70)


if __name__ == "__main__":
    main()
