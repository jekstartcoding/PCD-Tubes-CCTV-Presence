"""
Script untuk mengorganisir ulang struktur folder registered_faces
Dari: data/registered_faces/*.jpg
Ke: data/registered_faces/nama_orang/nama_orang_001.jpg

Konvensi penamaan:
- Folder per orang: data/registered_faces/fadilah_akbar/
- File foto: fadilah_akbar_001.jpg, fadilah_akbar_002.jpg, dst.
"""
import os
import shutil
from pathlib import Path
from collections import defaultdict
import re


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


def extract_person_name(filename: str) -> str:
    """
    Extract nama orang dari filename
    Contoh: 
    - "fadilah_akbar_001.jpg" -> "fadilah_akbar"
    - "john_doe.jpg" -> "john_doe"
    - "12345_budi_santoso.jpg" -> "budi_santoso"
    """
    # Remove extension
    name = Path(filename).stem
    
    # Remove trailing numbers (001, 002, etc.)
    name = re.sub(r'_\d+$', '', name)
    
    # Remove leading numbers (NIM, etc.)
    name = re.sub(r'^\d+_', '', name)
    
    return name.lower()


def reorganize_registered_faces(source_dir: Path, dry_run: bool = True):
    """
    Reorganisasi struktur folder registered_faces
    
    Args:
        source_dir: Path ke folder registered_faces
        dry_run: Jika True, hanya preview tanpa eksekusi
    """
    if not source_dir.exists():
        print(f"❌ Folder tidak ditemukan: {source_dir}")
        return
    
    print("=" * 70)
    print("📁 REORGANISASI REGISTERED FACES")
    print("=" * 70)
    print(f"Source: {source_dir}")
    print(f"Mode: {'DRY RUN (Preview)' if dry_run else 'EXECUTE'}")
    print("=" * 70)
    
    # Kelompokkan file berdasarkan nama orang
    person_files = defaultdict(list)
    
    # Scan semua file di root folder
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    for file_path in source_dir.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in image_extensions:
            person_name = extract_person_name(file_path.name)
            person_files[person_name].append(file_path)
    
    if not person_files:
        print("\n✅ Tidak ada file yang perlu direorganisasi di root folder.")
        print("   Semua file sudah dalam struktur folder per orang.")
        return
    
    print(f"\n📊 Ditemukan {len(person_files)} orang dengan total {sum(len(files) for files in person_files.values())} file\n")
    
    # Proses setiap orang
    operations = []
    for person_name, files in sorted(person_files.items()):
        print(f"\n👤 {person_name} ({len(files)} foto)")
        
        # Buat folder untuk orang ini
        person_folder = source_dir / person_name
        
        # Sort files untuk konsistensi
        files.sort(key=lambda x: x.name)
        
        # Rename dan pindahkan setiap file
        for idx, file_path in enumerate(files, start=1):
            new_filename = f"{person_name}_{idx:03d}{file_path.suffix}"
            new_path = person_folder / new_filename
            
            operations.append((file_path, new_path, person_folder))
            
            print(f"   {file_path.name} -> {person_name}/{new_filename}")
    
    # Konfirmasi
    print("\n" + "=" * 70)
    print(f"📝 Total operasi: {len(operations)}")
    print("=" * 70)
    
    if dry_run:
        print("\n⚠️  DRY RUN MODE - Tidak ada perubahan yang dilakukan")
        print("   Jalankan ulang dengan --execute untuk menerapkan perubahan")
        return
    
    # Tanyakan konfirmasi
    print("\n⚠️  Operasi ini akan memindahkan file!")
    response = input("Lanjutkan? (yes/no): ").strip().lower()
    
    if response != 'yes':
        print("❌ Dibatalkan")
        return
    
    # Eksekusi operasi
    print("\n🚀 Memproses...")
    success_count = 0
    error_count = 0
    
    for src, dst, folder in operations:
        try:
            # Buat folder jika belum ada
            folder.mkdir(exist_ok=True)
            
            # Pindahkan file
            shutil.move(str(src), str(dst))
            success_count += 1
            print(f"   ✅ {src.name} -> {dst.relative_to(source_dir)}")
            
        except Exception as e:
            error_count += 1
            print(f"   ❌ Error: {src.name} - {e}")
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 SUMMARY")
    print("=" * 70)
    print(f"✅ Berhasil: {success_count}")
    print(f"❌ Gagal: {error_count}")
    print("=" * 70)
    
    if success_count > 0:
        print("\n✅ Reorganisasi selesai!")
        print(f"\n📁 Struktur baru:")
        print(f"   registered_faces/")
        for person_name in sorted(person_files.keys()):
            print(f"   ├── {person_name}/")
            print(f"   │   ├── {person_name}_001.jpg")
            print(f"   │   ├── {person_name}_002.jpg")
            print(f"   │   └── ...")


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Reorganisasi struktur folder registered_faces"
    )
    parser.add_argument(
        "--path",
        type=str,
        default=None,
        help="Path ke folder registered_faces (default: auto-detect)"
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Eksekusi perubahan (default: dry run)"
    )
    
    args = parser.parse_args()
    
    # Get path
    if args.path:
        source_dir = Path(args.path)
        if not source_dir.is_absolute():
            source_dir = Path.cwd() / source_dir
    else:
        # Auto-detect path
        source_dir = auto_detect_path()
        if source_dir is None:
            print("❌ Folder data/registered_faces tidak ditemukan!")
            print("\nMencoba lokasi:")
            print("  - data/registered_faces")
            print("\nGunakan --path untuk specify lokasi custom")
            return
        
        print(f"✅ Auto-detected: {source_dir}\n")
    
    # Run reorganization
    reorganize_registered_faces(source_dir, dry_run=not args.execute)
    
    print("\n" + "=" * 70)
    print("💡 TIPS:")
    print("=" * 70)
    print("1. Preview dulu dengan: python reorganize_faces.py")
    print("2. Eksekusi dengan: python reorganize_faces.py --execute")
    print("3. Custom path: python reorganize_faces.py --path /path/to/faces --execute")
    print("=" * 70)


if __name__ == "__main__":
    main()
