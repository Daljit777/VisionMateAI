"""
VisionMate AI - PyInstaller Build Script
==========================================
Run:  python build.py
Output: dist/VisionMateAI/VisionMateAI.exe
"""

import subprocess
import sys
import shutil
from pathlib import Path

ROOT = Path(__file__).parent

def build():
    print("=" * 60)
    print("  Building VisionMate AI  —  PyInstaller")
    print("=" * 60)

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "VisionMateAI",
        "--onedir",
        "--windowed",
        "--noconfirm",
        "--clean",
        # Icon (create one if available)
        # "--icon", "assets/icon.ico",
        # Include model files
        "--add-data", f"{ROOT / 'assets'};assets",
        "--add-data", f"{ROOT / 'models'};models",
        "--add-data", f"{ROOT / 'config'};config",
        # Hidden imports for dynamic modules
        "--hidden-import", "ultralytics",
        "--hidden-import", "pyttsx3.drivers",
        "--hidden-import", "pyttsx3.drivers.sapi5",
        "--hidden-import", "speech_recognition",
        "--hidden-import", "cv2",
        "--hidden-import", "torch",
        "--hidden-import", "PySide6.QtCore",
        "--hidden-import", "PySide6.QtWidgets",
        "--hidden-import", "PySide6.QtGui",
        str(ROOT / "main.py"),
    ]

    result = subprocess.run(cmd, cwd=str(ROOT))
    if result.returncode == 0:
        print("\n✅  Build successful!")
        print(f"   Executable: {ROOT / 'dist' / 'VisionMateAI' / 'VisionMateAI.exe'}")
    else:
        print("\n❌  Build failed. Check output above.")
        sys.exit(1)


if __name__ == "__main__":
    build()
