import os
import sys
import sqlite3
import json
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtNetwork import QLocalServer, QLocalSocket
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


def _send_to_running_instance(paths: list[str], server_name: str) -> bool:
    socket = QLocalSocket()
    socket.connectToServer(server_name)
    if not socket.waitForConnected(700):
        return False
    payload = json.dumps(paths, ensure_ascii=False).encode("utf-8") + b"\n"
    socket.write(payload)
    socket.flush()
    delivered = socket.waitForBytesWritten(1000)
    socket.disconnectFromServer()
    return delivered


def main():
    scale = _read_saved_scale()
    if scale != "1.0":
        os.environ["QT_SCALE_FACTOR"] = scale

    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName("KRAI PLAYER")
    app.setOrganizationName("KRAI")

    server_name = "KRAI_PLAYER_SINGLE_INSTANCE_V1"
    new_instance = "--new-instance" in sys.argv[1:]
    initial_files = [arg for arg in sys.argv[1:] if arg != "--new-instance" and os.path.exists(arg)]
    server = None
    if not new_instance:
        if _send_to_running_instance(initial_files, server_name):
            return
        server = QLocalServer(app)
        server.removeServer(server_name)
        if not server.listen(server_name):
            if _send_to_running_instance(initial_files, server_name):
                return

    logo_path = _resolve_logo_path()
    splash = KraiSplashScreen(logo_path)
    splash.show()
    app.processEvents()

    window = KraiMainWindow(logo_path=logo_path, initial_files=initial_files)

    if server is not None and server.isListening():
        def receive_external_request(connection):
            raw = bytes(connection.readAll()).decode("utf-8", errors="replace").strip()
            try:
                paths = json.loads(raw)
            except (TypeError, ValueError):
                paths = []
            valid_paths = [p for p in paths if isinstance(p, str) and os.path.exists(p)] if isinstance(paths, list) else []
            if valid_paths:
                QTimer.singleShot(0, lambda p=valid_paths: window.handle_external_open_request(p))
            connection.disconnectFromServer()

        def accept_connections():
            while server.hasPendingConnections():
                connection = server.nextPendingConnection()
                connection.setParent(app)
                connection.readyRead.connect(lambda s=connection: receive_external_request(s))
                connection.disconnected.connect(connection.deleteLater)

        server.newConnection.connect(accept_connections)

    def finish_startup():
        window.show()
        splash.finish(window)

    QTimer.singleShot(1150, finish_startup)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
