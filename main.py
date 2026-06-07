"""
VisionMate AI — Application Entry Point
=========================================
Bootstraps Qt application, applies DPI scaling,
configures logging, and launches the main window.
"""

import sys
import os
import logging
from pathlib import Path

# ── Ensure project root is on sys.path (for running directly)
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# ── Qt High-DPI configuration (must be set BEFORE QApplication)
os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

from config.settings import APP_NAME, APP_VERSION, LOGS_DIR


def configure_logging():
    """Set up rotating file + console logging."""
    log_file = LOGS_DIR / "visionmate.log"
    handlers = [
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(log_file, encoding="utf-8"),
    ]
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  [%(levelname)-8s]  %(name)s — %(message)s",
        datefmt="%H:%M:%S",
        handlers=handlers,
    )
    # Suppress noisy third-party loggers
    for noisy in ("ultralytics", "urllib3", "PIL", "torch"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def main():
    configure_logging()
    logger = logging.getLogger("main")
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("VisionMate")

    # Global font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Late import to avoid import-time Qt issues
    from ui.main_window import MainWindow
    window = MainWindow()
    window.show()

    logger.info("Application window displayed")
    exit_code = app.exec()
    logger.info(f"Application exited with code {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
