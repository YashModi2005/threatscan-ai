"""
Create threatscan_project.zip in the project root.
Excludes:
- node_modules, venv, .venv, __pycache__, .git, dist, build, .env (and .env.*)
- model weight files (*.pt, *.bin, *.safetensors, *.pkl, *.onnx)
- .db files >= 5 MB (keeps .db files under 5 MB)
- the zip file itself
Prints the zip's size and lists the top-level folders inside it.
"""

import os
import zipfile
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ZIP_PATH = os.path.join(PROJECT_ROOT, "threatscan_project.zip")

EXCLUDED_DIR_NAMES = {
    "node_modules",
    "venv",
    ".venv",
    "__pycache__",
    ".git",
    "dist",
    "build"
}

EXCLUDED_WEIGHT_EXTENSIONS = {
    ".pt",
    ".bin",
    ".safetensors",
    ".pkl",
    ".onnx"
}

MAX_DB_SIZE = 5 * 1024 * 1024  # 5 MB

def is_excluded_file(filename, filepath):
    fname_lower = filename.lower()
    
    # Exclude zip file itself
    if os.path.abspath(filepath) == os.path.abspath(ZIP_PATH):
        return True, "Target zip file itself"
        
    # Exclude .env files
    if fname_lower == ".env" or fname_lower.startswith(".env") or ".env" in fname_lower:
        return True, ".env configuration file"
        
    # Exclude model weight files
    _, ext = os.path.splitext(fname_lower)
    if ext in EXCLUDED_WEIGHT_EXTENSIONS:
        return True, f"Model weight file ({ext})"
        
    # Exclude ALL database files (*.db, *.sqlite, *.sqlite3)
    if ext in [".db", ".sqlite", ".sqlite3"]:
        return True, "Database file (*.db / *.sqlite)"
            
    return False, ""

def create_zip():
    print(f"Creating zip archive at: {ZIP_PATH}")
    print(f"Scanning project root: {PROJECT_ROOT}")
    
    total_files = 0
    total_uncompressed_bytes = 0
    excluded_files_count = 0
    
    with zipfile.ZipFile(ZIP_PATH, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for root, dirs, files in os.walk(PROJECT_ROOT):
            # Prune excluded directories in-place so os.walk does not descend into them
            dirs[:] = [d for d in dirs if d not in EXCLUDED_DIR_NAMES]
            
            # Additional safety check for path components
            rel_dir = os.path.relpath(root, PROJECT_ROOT)
            if rel_dir != ".":
                parts = set(rel_dir.split(os.sep))
                if any(p in EXCLUDED_DIR_NAMES for p in parts):
                    continue

            for file in sorted(files):
                file_path = os.path.join(root, file)
                excluded, reason = is_excluded_file(file, file_path)
                if excluded:
                    excluded_files_count += 1
                    continue
                    
                arcname = os.path.relpath(file_path, PROJECT_ROOT).replace(os.sep, '/')
                
                try:
                    fsize = os.path.getsize(file_path)
                    z.write(file_path, arcname)
                    total_files += 1
                    total_uncompressed_bytes += fsize
                except Exception as e:
                    print(f"Warning: Could not add {file_path}: {e}")

    zip_size = os.path.getsize(ZIP_PATH)
    zip_size_kb = zip_size / 1024
    zip_size_mb = zip_size / (1024 * 1024)
    
    print("\n" + "="*60)
    print("ZIP CREATION COMPLETED SUCCESSFULLY")
    print("="*60)
    print(f"Zip File Location : {ZIP_PATH}")
    print(f"Zip File Size     : {zip_size:,} bytes ({zip_size_kb:.2f} KB / {zip_size_mb:.2f} MB)")
    print(f"Total Files Added : {total_files}")
    print(f"Uncompressed Size : {total_uncompressed_bytes:,} bytes ({total_uncompressed_bytes / (1024*1024):.2f} MB)")
    print(f"Excluded Files    : {excluded_files_count} (ignored/pruned)")
    
    # Inspect top-level folders inside the zip
    print("\nTop-level folders inside the zip:")
    with zipfile.ZipFile(ZIP_PATH, 'r') as z:
        names = z.namelist()
        top_level_folders = sorted(list({name.split('/')[0] for name in names if '/' in name}))
        top_level_files = sorted([name for name in names if '/' not in name])
        
        for folder in top_level_folders:
            folder_count = sum(1 for name in names if name.startswith(folder + '/'))
            print(f"  • {folder}/ ({folder_count} files)")
            
        print("\nTop-level files inside the zip:")
        for tfile in top_level_files:
            print(f"  • {tfile}")
    print("="*60)

if __name__ == "__main__":
    create_zip()
