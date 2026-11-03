"""
Create threatscan_claude.zip optimized specifically for Claude.ai uploads.

Features:
- Pure text/codebase package (Python, TypeScript, React, HTML, CSS, JSON, SQL, Markdown)
- Excludes heavy binaries that Claude cannot read inside archives:
  - .pdf, .docx, .png, .jpg, .ico
  - .db, .sqlite, .bak
  - .pt, .bin, .pkl, .onnx
- Excludes sensitive credentials:
  - .env (keeps .env.example)
- Excludes build/cache folders:
  - node_modules, venv, .venv, __pycache__, .git, dist, build, scratch
- Resulting zip is ~400 KB, well within Claude's 30 MB limit and token context limits.
"""

import os
import zipfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ZIP_OUT = os.path.join(PROJECT_ROOT, "threatscan_claude.zip")
DESKTOP_BACKUP = r"C:\Users\yashu\OneDrive\Desktop\threatscan-ai-backup\threatscan_claude.zip"

EXCLUDED_DIRS = {
    "node_modules", "venv", ".venv", "__pycache__", ".git", 
    "dist", "build", "scratch"
}

EXCLUDED_EXTS = {
    ".env", ".db", ".sqlite", ".sqlite3", ".bak",
    ".pdf", ".docx",
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp",
    ".pt", ".bin", ".safetensors", ".pkl", ".onnx",
    ".zip", ".tar", ".gz"
}

def create_claude_zip():
    print(f"Creating Claude-optimized zip archive: {ZIP_OUT}")
    
    count = 0
    total_uncompressed = 0
    
    with zipfile.ZipFile(ZIP_OUT, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, dirs, files in os.walk(PROJECT_ROOT):
            dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS]
            
            rel_dir = os.path.relpath(root, PROJECT_ROOT)
            if rel_dir != ".":
                parts = set(rel_dir.split(os.sep))
                if any(p in EXCLUDED_DIRS for p in parts):
                    continue

            for file in sorted(files):
                fname_lower = file.lower()
                _, ext = os.path.splitext(fname_lower)
                
                # Filter out excluded extensions and env files
                if ext in EXCLUDED_EXTS or fname_lower.startswith(".env") or ".env" in fname_lower:
                    # Keep .env.example
                    if fname_lower != ".env.example":
                        continue
                
                fpath = os.path.join(root, file)
                arcname = os.path.relpath(fpath, PROJECT_ROOT).replace(os.sep, '/')
                
                try:
                    fsize = os.path.getsize(fpath)
                    z.write(fpath, arcname)
                    count += 1
                    total_uncompressed += fsize
                except Exception as e:
                    print(f"Warning: {fpath} - {e}")

    zip_size_kb = os.path.getsize(ZIP_OUT) / 1024
    print("=" * 60)
    print("CLAUDE ZIP CREATED SUCCESSFULLY")
    print(f"Files Added        : {count}")
    print(f"Uncompressed Size  : {total_uncompressed / (1024*1024):.2f} MB")
    print(f"Compressed Size    : {zip_size_kb:.2f} KB ({zip_size_kb/1024:.2f} MB)")
    print(f"Location           : {ZIP_OUT}")
    
    # Copy to desktop backup if available
    try:
        import shutil
        os.makedirs(os.path.dirname(DESKTOP_BACKUP), exist_ok=True)
        shutil.copy2(ZIP_OUT, DESKTOP_BACKUP)
        print(f"Synced to Desktop  : {DESKTOP_BACKUP}")
    except Exception as e:
        print(f"Note: Could not copy to desktop: {e}")
        
    print("=" * 60)

if __name__ == "__main__":
    create_claude_zip()
