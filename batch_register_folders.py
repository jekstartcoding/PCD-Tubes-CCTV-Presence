"""
Batch Register Faces dari Folder Structure
Membaca foto dari struktur: data/registered_faces/nama_orang/nama_orang_001.jpg
"""
import os
import sys
import requests
from pathlib import Path
from typing import List, Dict
import time


def auto_detect_path():
    """Auto detect registered_faces folder location"""
    possible_paths = [
        Path("data/registered_faces"),
        Path("data") / "registered_faces",
        Path("../data/registered_faces"),
    ]
    
    for path in possible_paths:
        if path.exists() and path.is_dir():
            return path
    
    return None


def get_person_folders(base_dir: Path) -> List[Path]:
    """Get semua folder orang di registered_faces"""
    folders = []
    for item in base_dir.iterdir():
        if item.is_dir() and not item.name.startswith('.'):
            folders.append(item)
    return sorted(folders)


def get_person_images(person_folder: Path) -> List[Path]:
    """Get semua foto untuk satu orang"""
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    images = []
    for file in person_folder.iterdir():
        if file.is_file() and file.suffix.lower() in image_extensions:
            images.append(file)
    return sorted(images)


def register_face(api_url: str, name: str, image_path: Path, metadata: Dict = None) -> Dict:
    """
    Register satu wajah ke API
    
    Args:
        api_url: URL API endpoint
        name: Nama orang
        image_path: Path ke file foto
        metadata: Data tambahan (NIM, kelas, dll)
    
    Returns:
        Response dari API
    """
    try:
        # Prepare request
        with open(image_path, 'rb') as f:
            files = {'file': (image_path.name, f, 'image/jpeg')}
            data = {'name': name}
            
            # Add metadata if provided
            if metadata:
                data.update(metadata)
            
            # Send request
            response = requests.post(api_url, files=files, data=data, timeout=30)
            
            if response.status_code == 200:
                return {"status": "success", "data": response.json()}
            else:
                return {
                    "status": "error",
                    "message": f"HTTP {response.status_code}: {response.text}"
                }
    
    except Exception as e:
        return {"status": "error", "message": str(e)}


def batch_register_from_folders(
    base_dir: Path,
    api_url: str = "http://localhost:8000/api/register",
    delay: float = 0.5
):
    """
    Batch register semua wajah dari folder structure
    
    Args:
        base_dir: Path ke folder registered_faces
        api_url: URL API endpoint
        delay: Delay antar request (seconds)
    """
    print("=" * 80)
    print("📸 BATCH REGISTER FACES FROM FOLDERS")
    print("=" * 80)
    print(f"Source: {base_dir}")
    print(f"API: {api_url}")
    print(f"Delay: {delay}s per request")
    print("=" * 80)
    
    # Get person folders
    person_folders = get_person_folders(base_dir)
    
    if not person_folders:
        print("\n❌ Tidak ada folder orang ditemukan!")
        print(f"   Pastikan struktur: {base_dir}/nama_orang/nama_orang_001.jpg")
        return
    
    print(f"\n📊 Ditemukan {len(person_folders)} orang\n")
    
    # Statistics
    total_images = 0
    success_count = 0
    error_count = 0
    results = []
    
    # Process each person
    for person_folder in person_folders:
        person_name = person_folder.name
        images = get_person_images(person_folder)
        
        if not images:
            print(f"\n⚠️  {person_name}: Tidak ada foto")
            continue
        
        print(f"\n👤 {person_name} ({len(images)} foto)")
        print("-" * 80)
        
        # Register each image
        for idx, image_path in enumerate(images, start=1):
            total_images += 1
            
            print(f"   [{idx}/{len(images)}] {image_path.name}... ", end='')
            
            # Register
            result = register_face(
                api_url=api_url,
                name=person_name,
                image_path=image_path,
                metadata={"source": "batch_register"}
            )
            
            if result["status"] == "success":
                success_count += 1
                print("✅")
            else:
                error_count += 1
                print(f"❌ {result['message']}")
            
            results.append({
                "person": person_name,
                "image": image_path.name,
                "result": result
            })
            
            # Delay to avoid overwhelming the server
            time.sleep(delay)
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 SUMMARY")
    print("=" * 80)
    print(f"Total orang: {len(person_folders)}")
    print(f"Total foto: {total_images}")
    print(f"✅ Berhasil: {success_count}")
    print(f"❌ Gagal: {error_count}")
    print(f"Success rate: {success_count/total_images*100:.1f}%")
    print("=" * 80)
    
    # Show errors if any
    if error_count > 0:
        print("\n❌ ERRORS:")
        print("-" * 80)
        for result in results:
            if result["result"]["status"] == "error":
                print(f"   {result['person']}/{result['image']}")
                print(f"   -> {result['result']['message']}\n")


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Batch register faces dari folder structure"
    )
    parser.add_argument(
        "--path",
        type=str,
        default=None,
        help="Path ke folder registered_faces (default: auto-detect)"
    )
    parser.add_argument(
        "--api",
        type=str,
        default="http://localhost:8000/api/register",
        help="URL API endpoint (default: http://localhost:8000/api/register)"
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Delay antar request dalam detik (default: 0.5)"
    )
    
    args = parser.parse_args()
    
    # Get path
    if args.path:
        base_dir = Path(args.path)
        if not base_dir.is_absolute():
            base_dir = Path.cwd() / base_dir
    else:
        # Auto-detect path
        base_dir = auto_detect_path()
        if base_dir is None:
            print("❌ Folder data/registered_faces tidak ditemukan!")
            print("\nMencoba lokasi:")
            print("  - data/registered_faces")
            print("\n💡 Tips:")
            print("   1. Pastikan folder 'data/registered_faces' ada")
            print("   2. Struktur: data/registered_faces/nama_orang/nama_orang_001.jpg")
            print("   3. Gunakan --path untuk custom location")
            sys.exit(1)
        
        print(f"✅ Auto-detected: {base_dir}\n")
    
    if not base_dir.exists():
        print(f"❌ Folder tidak ditemukan: {base_dir}")
        print("\n💡 Tips:")
        print("   1. Pastikan folder 'data/registered_faces' ada")
        print("   2. Struktur: data/registered_faces/nama_orang/nama_orang_001.jpg")
        print("   3. Gunakan --path untuk custom location")
        sys.exit(1)
    
    # Run batch register
    batch_register_from_folders(
        base_dir=base_dir,
        api_url=args.api,
        delay=args.delay
    )
    
    print("\n💡 TIPS:")
    print("=" * 80)
    print("1. Pastikan API server running: uvicorn app.main:app --reload")
    print("2. Struktur folder: data/registered_faces/nama_orang/nama_orang_001.jpg")
    print("3. Gunakan reorganize_faces.py untuk mengatur ulang struktur")
    print("=" * 80)


if __name__ == "__main__":
    main()
