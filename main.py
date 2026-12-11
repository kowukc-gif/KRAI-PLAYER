import os
import sys
import sqlite3
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication
from krai_player.core.database import get_app_data_dir
from krai_player.ui.widgets import KraiSplashScreen
from krai_player.ui.main_window import KraiMainWindow


def _read_saved_scale() -> str:
    try:
        db_path = get_app_data_dir() / "krai_library.db"
        if db_path.exists():
            conn = sqlite3.connect(str(db_path))
            row = conn.execute("SELECT value FROM settings WHERE key = 'ui_scale'").fetchone()
            conn.close()
            if row:
                return str(row[0])
    except Exception:
        pass
    return "1.0"


def _resolve_logo_path() -> str:
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        p = base / "assets" / "krai_logo.png"
        if p.exists():
            return str(p)
    return str(Path(__file__).resolve().parent / "assets" / "krai_logo.png")


def main():
    scale = _read_saved_scale()
    if scale != "1.0":
        os.environ["QT_SCALE_FACTOR"] = scale

    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName("KRAI PLAYER")
    app.setOrganizationName("KRAI")

    logo_path = _resolve_logo_path()
    splash = KraiSplashScreen(logo_path)
    splash.show()
    app.processEvents()

    initial_files = [arg for arg in sys.argv[1:] if os.path.exists(arg)]
    window = KraiMainWindow(logo_path=logo_path, initial_files=initial_files)

    def finish_startup():
        window.show()
        splash.finish(window)

    QTimer.singleShot(1150, finish_startup)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
