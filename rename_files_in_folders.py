"""
Script untuk rename file di dalam folder data/registered_faces
Dari: data/registered_faces/fadilah_akbar/scene00001.jpg
Ke: data/registered_faces/fadilah_akbar/fadilah_akbar_001.jpg

Merapikan nama file agar konsisten dengan nama folder
"""
import os
import shutil
from pathlib import Path
from collections import defaultdict


def rename_files_in_folder(person_folder: Path, dry_run: bool = True):
    """
    Rename semua file dalam folder person menjadi terstruktur
    
    Args:
        person_folder: Path ke folder orang (e.g., registered_faces/fadilah_akbar)
        dry_run: Jika True, hanya preview tanpa eksekusi
    
    Returns:
        List of (old_path, new_path) tuples
    """
    person_name = person_folder.name
    
    # Get all image files
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
    image_files = []
    
    for file in person_folder.iterdir():
        if file.is_file() and file.suffix.lower() in image_extensions:
            image_files.append(file)
    
    if not image_files:
        return []
    
    # Sort files by name untuk konsistensi
    image_files.sort(key=lambda x: x.name)
    
    operations = []
    
    # Rename each file dengan format: nama_orang_001.jpg
    for idx, old_path in enumerate(image_files, start=1):
        # Generate new filename
        new_filename = f"{person_name}_{idx:03d}{old_path.suffix}"
        new_path = person_folder / new_filename
        
        # Skip jika nama sudah benar
        if old_path.name == new_filename:
            continue
        
        operations.append((old_path, new_path))
    
    return operations


def rename_all_folders(base_dir: Path, dry_run: bool = True):
    """
    Rename files di semua folder person
    
    Args:
        base_dir: Path ke registered_faces
        dry_run: Jika True, hanya preview
    """
    if not base_dir.exists():
        print(f"❌ Folder tidak ditemukan: {base_dir}")
        return
    
    print("=" * 80)
    print("🔄 RENAME FILES IN REGISTERED_FACES")
    print("=" * 80)
    print(f"Source: {base_dir}")
    print(f"Mode: {'DRY RUN (Preview)' if dry_run else 'EXECUTE'}")
    print("=" * 80)
    
    # Get all person folders
    person_folders = []
    for item in base_dir.iterdir():
        if item.is_dir() and not item.name.startswith('.'):
            person_folders.append(item)
    
    if not person_folders:
        print("\n⚠️  Tidak ada folder person ditemukan!")
        print("   Struktur: registered_faces/nama_orang/")
        return
    
    print(f"\n📊 Ditemukan {len(person_folders)} folder person\n")
    
    all_operations = []
    
    # Process each person folder
    for person_folder in sorted(person_folders):
        operations = rename_files_in_folder(person_folder, dry_run)
        
        if not operations:
            print(f"✅ {person_folder.name}: Semua file sudah terstruktur")
            continue
        
        all_operations.extend(operations)
        
        print(f"\n👤 {person_folder.name} ({len(operations)} file perlu direname)")
        print("-" * 80)
        
        for old_path, new_path in operations:
            print(f"   {old_path.name} -> {new_path.name}")
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 SUMMARY")
    print("=" * 80)
    print(f"Total folders: {len(person_folders)}")
    print(f"Files to rename: {len(all_operations)}")
    print("=" * 80)
    
    if not all_operations:
        print("\n✅ Semua file sudah terstruktur dengan baik!")
        return
    
    if dry_run:
        print("\n⚠️  DRY RUN MODE - Tidak ada perubahan yang dilakukan")
        print("   Jalankan dengan --execute untuk menerapkan perubahan")
        return
    
    # Konfirmasi
    print(f"\n⚠️  Akan merename {len(all_operations)} file!")
    response = input("Lanjutkan? (yes/no): ").strip().lower()
    
    if response != 'yes':
        print("❌ Dibatalkan")
        return
    
    # Execute rename operations
    print("\n🚀 Memproses rename...")
    success_count = 0
    error_count = 0
    
    for old_path, new_path in all_operations:
        try:
            # Check if target already exists
            if new_path.exists():
                print(f"   ⚠️  Skip: {new_path.name} sudah ada")
                continue
            
            # Rename file
            old_path.rename(new_path)
            success_count += 1
            print(f"   ✅ {old_path.name} -> {new_path.name}")
            
        except Exception as e:
            error_count += 1
            print(f"   ❌ Error: {old_path.name} - {e}")
    
    # Final summary
    print("\n" + "=" * 80)
    print("📊 FINAL SUMMARY")
    print("=" * 80)
    print(f"✅ Berhasil: {success_count}")
    print(f"❌ Gagal: {error_count}")
    print("=" * 80)
    
    if success_count > 0:
        print("\n✅ Rename selesai!")
        print(f"\n📁 Struktur sekarang:")
        print(f"   registered_faces/")
        for person_folder in sorted(person_folders)[:3]:  # Show first 3
            print(f"   ├── {person_folder.name}/")
            print(f"   │   ├── {person_folder.name}_001.jpg")
            print(f"   │   ├── {person_folder.name}_002.jpg")
            print(f"   │   └── ...")
        if len(person_folders) > 3:
            print(f"   └── ... ({len(person_folders) - 3} more folders)")


def show_current_structure(base_dir: Path):
    """Show current folder structure"""
    print("\n" + "=" * 80)
    print("📁 CURRENT STRUCTURE")
    print("=" * 80)
    
    if not base_dir.exists():
        print(f"❌ Folder tidak ditemukan: {base_dir}")
        return
    
    person_folders = [d for d in base_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
    
    if not person_folders:
        print("⚠️  Tidak ada folder person")
        return
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
    
    for person_folder in sorted(person_folders)[:5]:  # Show first 5
        files = [f for f in person_folder.iterdir() 
                if f.is_file() and f.suffix.lower() in image_extensions]
        
        print(f"\n📂 {person_folder.name}/ ({len(files)} files)")
        
        # Show first 3 files
        for file in sorted(files)[:3]:
            print(f"   - {file.name}")
        
        if len(files) > 3:
            print(f"   - ... ({len(files) - 3} more files)")
    
    if len(person_folders) > 5:
        print(f"\n... ({len(person_folders) - 5} more folders)")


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


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Rename files dalam folder registered_faces ke format terstruktur",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Preview perubahan (auto-detect path)
  python rename_files_in_folders.py
  
  # Preview dengan custom path
  python rename_files_in_folders.py --path data/registered_faces
  
  # Eksekusi rename
  python rename_files_in_folders.py --execute
  
  # Show struktur saat ini
  python rename_files_in_folders.py --show

Output format:
  data/registered_faces/fadilah_akbar/fadilah_akbar_001.jpg
  data/registered_faces/fadilah_akbar/fadilah_akbar_002.jpg
  data/registered_faces/john_doe/john_doe_001.jpg
        """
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
        help="Eksekusi rename (default: dry run preview)"
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Tampilkan struktur folder saat ini"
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
            print("\nGunakan --path untuk specify lokasi custom")
            return
        
        print(f"✅ Auto-detected: {base_dir}\n")
    
    # Show current structure if requested
    if args.show:
        show_current_structure(base_dir)
        return
    
    # Run rename
    rename_all_folders(base_dir, dry_run=not args.execute)
    
    print("\n" + "=" * 80)
    print("💡 TIPS")
    print("=" * 80)
    print("1. Preview dulu: python rename_files_in_folders.py")
    print("2. Lihat struktur: python rename_files_in_folders.py --show")
    print("3. Eksekusi: python rename_files_in_folders.py --execute")
    print("4. Custom path: python rename_files_in_folders.py --path data/registered_faces")
    print("=" * 80)
    print("\n⚠️  BACKUP data sebelum eksekusi untuk keamanan!")
    print("=" * 80)


if __name__ == "__main__":
    main()
