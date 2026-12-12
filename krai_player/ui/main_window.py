import os
import json
import random
import ctypes
import sys
from PySide6.QtCore import Qt, QSize, QTimer, QAbstractNativeEventFilter, QProcess, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import (
    QCursor, QIcon, QPixmap, QKeySequence, QShortcut, QDragEnterEvent, QDropEvent,
    QPainter, QPainterPath, QColor, QPen, QLinearGradient, QBrush
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QStackedWidget, QLineEdit, QComboBox, QSlider, QFileDialog,
    QScrollArea, QGridLayout, QListWidget, QListWidgetItem, QInputDialog, QCheckBox,
    QMenu, QDialog, QFormLayout, QDialogButtonBox, QKeySequenceEdit, QMessageBox, QSplitter,
    QGraphicsOpacityEffect
)
from ..core.database import MediaDatabase
from ..core.metadata import extract_metadata, classify_file, LibraryScannerWorker
from ..core.engine import KraiPlaybackEngine, EQ_PRESETS
from .theme import BLACK_NEON_QSS, THEME_NAMES, get_theme_stylesheet, get_theme_palette, normalize_theme_name
from .widgets import apply_neon_glow, format_ms, NeonVisualizerWidget, ImmersiveVisualizerWindow, MediaPosterCard, NeonToast


def make_transport_icon(kind: str, size: int = 28) -> QIcon:
    """Draw crisp, font-independent playback glyphs for metallic circular buttons."""
    size = max(16, int(size))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.scale(size / 28.0, size / 28.0)
    metal = QLinearGradient(0, 3, 0, 25)
    metal.setColorAt(0.0, QColor("#FFFFFF"))
    metal.setColorAt(0.48, QColor("#EEF3F8"))
    metal.setColorAt(1.0, QColor("#C1CCD9"))
    painter.setBrush(QBrush(metal))
    painter.setPen(QPen(QColor(255, 255, 255, 150), 0.65))
    if kind == "pause":
        painter.drawRoundedRect(7.0, 4.5, 5.2, 19.0, 1.8, 1.8)
        painter.drawRoundedRect(16.0, 4.5, 5.2, 19.0, 1.8, 1.8)
    elif kind == "previous":
        path = QPainterPath()
        path.moveTo(17.5, 4.5); path.quadTo(19.2, 3.5, 19.2, 6.1)
        path.lineTo(19.2, 21.9); path.quadTo(19.2, 24.5, 17.5, 23.5)
        path.lineTo(5.5, 15.0); path.quadTo(3.9, 14.0, 5.5, 13.0); path.closeSubpath()
        painter.drawPath(path); painter.drawRoundedRect(21.0, 5.0, 3.2, 18.0, 1.3, 1.3)
    elif kind == "next":
        path = QPainterPath()
        path.moveTo(10.5, 4.5); path.quadTo(8.8, 3.5, 8.8, 6.1)
        path.lineTo(8.8, 21.9); path.quadTo(8.8, 24.5, 10.5, 23.5)
        path.lineTo(22.5, 15.0); path.quadTo(24.1, 14.0, 22.5, 13.0); path.closeSubpath()
        painter.drawPath(path); painter.drawRoundedRect(3.8, 5.0, 3.2, 18.0, 1.3, 1.3)
    else:
        path = QPainterPath()
        path.moveTo(8.3, 4.2); path.quadTo(5.8, 2.8, 5.8, 6.0)
        path.lineTo(5.8, 22.0); path.quadTo(5.8, 25.2, 8.3, 23.8)
        path.lineTo(22.4, 15.8); path.quadTo(25.3, 14.0, 22.4, 12.2); path.closeSubpath()
        painter.drawPath(path)
    painter.end()
    return QIcon(pixmap)


class WinampMiniPlayer(QWidget):
    """Compact always-on-top transport window inspired by classic Winamp mini mode."""
    def __init__(self, main_window):
        super().__init__(None, Qt.Window | Qt.WindowStaysOnTopHint | Qt.WindowTitleHint)
        self.main_window = main_window
        self.setWindowTitle("KRAI PLAYER — Mini")
        self.setFixedSize(390, 142)
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 rgba(112,124,139,238), stop:0.14 rgba(52,62,76,238),
                    stop:0.58 rgba(27,35,46,246), stop:1 rgba(13,18,26,250));
                color: #F5F7FA;
                border: 1px solid rgba(235,242,250,0.24);
                border-top: 1px solid rgba(255,255,255,0.42);
                border-radius: 15px;
            }
            QLabel { color: #F5F7FA; border: none; background: transparent; }
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #E8EDF3, stop:0.16 #AAB5C3, stop:0.52 #647184, stop:1 #303B4A);
                color: #FFFFFF; border: 1px solid rgba(255,255,255,0.48);
                border-top: 1px solid rgba(255,255,255,0.82);
                border-radius: 12px; min-width: 38px; min-height: 34px; font-weight: 750;
            }
            QPushButton:hover { border-color: #FFFFFF; background: #8F9CAD; }
            QPushButton:pressed { background: #202936; }
            QSlider::groove:horizontal { height: 7px; background: #293442; border-radius: 4px; }
            QSlider::sub-page:horizontal { background: #DCE4ED; border-radius: 4px; }
            QSlider::handle:horizontal { background: #FFFFFF; border: 2px solid #C7D0DC; width: 14px; margin: -5px 0; border-radius: 8px; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(5)
        top = QHBoxLayout()
        self.title_label = QLabel("KRAI PLAYER")
        self.title_label.setStyleSheet("font-weight: 800; color: #F4F7FB;")
        top.addWidget(self.title_label, 1)
        restore = QPushButton("↗")
        restore.setToolTip("Открыть основное окно")
        restore.clicked.connect(self.restore_main)
        top.addWidget(restore)
        layout.addLayout(top)
        controls = QHBoxLayout()
        prev = QPushButton()
        prev.setIcon(make_transport_icon("previous", 22)); prev.setIconSize(QSize(22, 22))
        prev.setToolTip("Предыдущий"); prev.clicked.connect(main_window.play_previous)
        controls.addWidget(prev)
        self.play_button = QPushButton()
        self.play_button.setIcon(make_transport_icon("play", 22)); self.play_button.setIconSize(QSize(22, 22))
        self.play_button.clicked.connect(main_window.engine.toggle_play_pause)
        controls.addWidget(self.play_button)
        nxt = QPushButton()
        nxt.setIcon(make_transport_icon("next", 22)); nxt.setIconSize(QSize(22, 22))
        nxt.setToolTip("Следующий"); nxt.clicked.connect(main_window.play_next)
        controls.addWidget(nxt)
        self.time_label = QPushButton("00:00 / 00:00")
        self.time_label.setFlat(True)
        self.time_label.setCursor(Qt.PointingHandCursor)
        self.time_label.setToolTip("Нажмите, чтобы переключить прошедшее и оставшееся время")
        self.time_label.clicked.connect(main_window.toggle_time_display)
        controls.addWidget(self.time_label)
        layout.addLayout(controls)
        self.seek = QSlider(Qt.Horizontal)
        self.seek.setRange(0, 1000)
        self._seeking = False
        self.seek.sliderPressed.connect(lambda: setattr(self, "_seeking", True))
        self.seek.sliderReleased.connect(self.seek_to_position)
        layout.addWidget(self.seek)

    def update_track(self, info):
        title = info.get("title", "Без названия")
        artist = info.get("artist", "")
        self.title_label.setText(f"{title} — {artist}" if artist else title)

    def update_state(self, state):
        self.play_button.setIcon(make_transport_icon("pause" if state == "playing" else "play", 22))

    def update_position(self, current_ms, duration_ms):
        if not self._seeking and duration_ms > 0:
            self.seek.setValue(int(current_ms * 1000 / duration_ms))
        self.time_label.setText(self.main_window.format_time_display(current_ms, duration_ms))

    def seek_to_position(self):
        self._seeking = False
        duration = self.main_window.engine.get_duration_ms()
        if duration > 0:
            self.main_window.engine.seek_ms(int(self.seek.value() * duration / 1000))

    def restore_main(self):
        self.hide()
        self.main_window.showNormal()
        self.main_window.raise_()
        self.main_window.activateWindow()

    def closeEvent(self, event):
        event.accept()
        if not getattr(self.main_window, "_closing", False):
            self.main_window.showNormal()


class VideoSurface(QWidget):
    """Нативная видеоповерхность с двойным щелчком и контекстным меню."""
    def __init__(self, on_toggle_fullscreen, on_context_menu, parent=None):
        super().__init__(parent)
        self._on_toggle_fullscreen = on_toggle_fullscreen
        self._on_context_menu = on_context_menu
        self.setAttribute(Qt.WA_NativeWindow, True)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(
            lambda pos: self._on_context_menu(self.mapToGlobal(pos))
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Re-activate LibVLC's drawable after Qt applies the new native size.
        if self.isVisible():
            QTimer.singleShot(0, self._refresh_video_output)

    def _refresh_video_output(self):
        owner = self.window()
        callback = getattr(owner, "_on_video_surface_resized", None)
        if callback:
            callback()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._on_toggle_fullscreen()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)


class FullscreenVideoSurface(QWidget):
    """Отдельная нативная поверхность LibVLC для полноэкранного видео."""
    def __init__(self, on_exit, on_context_menu, on_toggle_fullscreen, parent=None):
        super().__init__(parent, Qt.Window | Qt.FramelessWindowHint)
        self._on_exit = on_exit
        self._on_toggle_fullscreen = on_toggle_fullscreen
        self.setObjectName("FullscreenVideoSurface")
        self.setAttribute(Qt.WA_NativeWindow, True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(
            lambda pos: on_context_menu(self.mapToGlobal(pos))
        )
        self.setStyleSheet("QWidget#FullscreenVideoSurface { background: #000000; border: none; }")
        self._escape_shortcut = QShortcut(QKeySequence(Qt.Key_Escape), self)
        self._escape_shortcut.setContext(Qt.WindowShortcut)
        self._escape_shortcut.activated.connect(self._on_exit)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._on_toggle_fullscreen()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self._on_exit()
            event.accept()
            return
        super().keyPressEvent(event)


class _WindowsVideoInputFilter(QAbstractNativeEventFilter):
    WM_LBUTTONDBLCLK = 0x0203
    WM_RBUTTONUP = 0x0205

    class _Message(ctypes.Structure):
        _fields_ = [("hwnd", ctypes.c_void_p), ("message", ctypes.c_uint), ("wParam", ctypes.c_size_t), ("lParam", ctypes.c_ssize_t), ("time", ctypes.c_uint), ("pt", ctypes.c_long * 2)]

    def __init__(self, owner):
        super().__init__()
        self.owner = owner
        self._user32 = ctypes.windll.user32 if sys.platform.startswith("win") else None

    def _belongs_to_video(self, hwnd):
        if not self._user32:
            return False
        widgets = [getattr(self.owner, "video_surface", None)]
        if getattr(self.owner, "_is_fullscreen", False):
            widgets.append(getattr(self.owner, "_fullscreen_video_window", None))

        # LibVLC may receive mouse input in a native child HWND that is not
        # reported by Qt as a child of the QWidget's HWND. In that case use
        # the global pointer position and the visible video widget geometry.
        cursor_pos = QCursor.pos()
        for widget in widgets:
            if widget is None:
                continue
            try:
                if not widget.isVisible():
                    continue
                local_pos = widget.mapFromGlobal(cursor_pos)
                if widget.rect().contains(local_pos):
                    return True
                if hwnd:
                    host = int(widget.winId())
                    child = int(hwnd)
                    if child == host or self._user32.IsChild(
                        ctypes.c_void_p(host), ctypes.c_void_p(child)
                    ):
                        return True
            except (RuntimeError, TypeError, ValueError, OSError):
                continue
        return False

    def nativeEventFilter(self, event_type, message):
        if not self._user32:
            return False, 0
        try:
            if not bytes(event_type).startswith(b"windows_"):
                return False, 0
            msg = ctypes.cast(int(message), ctypes.POINTER(self._Message)).contents
            if not self._belongs_to_video(msg.hwnd):
                return False, 0
            if msg.message == self.WM_LBUTTONDBLCLK:
                # Consume the native double-click so Qt cannot deliver a second
                # mouseDoubleClickEvent for the same physical gesture.
                QTimer.singleShot(0, self.owner.toggle_fullscreen)
                return True, 0
            if msg.message == self.WM_RBUTTONUP:
                QTimer.singleShot(0, lambda: self.owner.show_video_context_menu(QCursor.pos()))
                return True, 0
        except (ValueError, TypeError, OSError):
            return False, 0
        return False, 0


class FullscreenVideoControls(QFrame):
    """Floating glass transport controls revealed near the bottom edge of fullscreen video."""

    def __init__(self, owner, parent):
        super().__init__(parent)
        self.owner = owner
        self._seeking = False
        self.setObjectName("FullscreenVideoControls")
        self.setMouseTracking(True)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("""
            QFrame#FullscreenVideoControls {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(48, 59, 72, 238),
                    stop:0.10 rgba(25, 34, 45, 246),
                    stop:0.55 rgba(12, 19, 28, 250),
                    stop:1 rgba(5, 10, 17, 252));
                border: 1px solid rgba(224, 235, 246, 145);
                border-top: 1px solid rgba(255,255,255,220);
                border-bottom: 1px solid rgba(0,0,0,230);
                border-radius: 19px;
            }
            QLabel { color: #E8EEF5; background: transparent; border: none; }
            QPushButton {
                color: #F8FAFD;
                min-width: 44px; min-height: 44px;
                max-width: 44px; max-height: 44px;
                padding: 0;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FFFFFF,
                    stop:0.07 #E8EDF2,
                    stop:0.19 #BFC9D3,
                    stop:0.34 #8997A6,
                    stop:0.49 #657383,
                    stop:0.51 #526171,
                    stop:0.76 #303D4C,
                    stop:1 #17212D);
                border: 1px solid rgba(226, 236, 245, 220);
                border-top: 2px solid rgba(255,255,255,245);
                border-left: 1px solid rgba(255,255,255,150);
                border-right: 1px solid rgba(7,13,20,210);
                border-bottom: 2px solid rgba(0,0,0,235);
                border-radius: 22px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FFFFFF, stop:0.16 #F2F6FA,
                    stop:0.42 #C4D0DC, stop:0.68 #8292A3, stop:1 #3A4A5C);
                border: 1px solid #FFFFFF;
                border-top: 2px solid #FFFFFF;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #263342, stop:0.42 #465566, stop:1 #AEBBC8);
                border-top: 2px solid rgba(0,0,0,210);
                border-bottom: 1px solid rgba(255,255,255,160);
                padding-top: 2px;
            }
            QPushButton#FullscreenPlayButton {
                min-width: 56px; min-height: 56px;
                max-width: 56px; max-height: 56px;
                border-radius: 28px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FFFFFF,
                    stop:0.08 #F2F5F8,
                    stop:0.20 #D3DCE5,
                    stop:0.38 #A4B1BE,
                    stop:0.52 #7C8B9A,
                    stop:0.54 #69798A,
                    stop:0.80 #3A4959,
                    stop:1 #1A2532);
                border: 1px solid rgba(245, 249, 253, 245);
                border-top: 2px solid #FFFFFF;
                border-bottom: 2px solid rgba(0,0,0,235);
            }
            QPushButton#FullscreenPlayButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FFFFFF, stop:0.18 #FFFFFF,
                    stop:0.48 #DDE5EC, stop:0.76 #9EADBC, stop:1 #526273);
            }
            QPushButton#FullscreenPlayButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #344354, stop:0.52 #788898, stop:1 #D3DCE5);
            }
            QSlider::groove:horizontal { height: 5px; background: rgba(190,205,222,90); border-radius: 3px; }
            QSlider::sub-page:horizontal { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #8798AA, stop:1 #F4F7FA); border-radius: 3px; }
            QSlider::handle:horizontal { width: 15px; margin: -6px 0; border-radius: 8px; background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #FFFFFF, stop:0.45 #D7E0E8, stop:1 #7F8D9B); border: 1px solid #F8FBFD; }
        """)
        self.setFixedHeight(90)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 10, 18, 10)
        layout.setSpacing(12)

        self.title_label = QLabel("KRAI PLAYER")
        self.title_label.setMinimumWidth(110)
        self.title_label.setMaximumWidth(230)
        self.title_label.setStyleSheet("font-weight: 800;")
        layout.addWidget(self.title_label)

        previous = QPushButton()
        previous.setIcon(make_transport_icon("previous", 21)); previous.setIconSize(QSize(21, 21))
        previous.setToolTip("Предыдущий файл"); previous.clicked.connect(owner.play_previous)
        layout.addWidget(previous)

        self.play_button = QPushButton()
        self.play_button.setObjectName("FullscreenPlayButton")
        self.play_button.setIcon(make_transport_icon("play", 25)); self.play_button.setIconSize(QSize(25, 25))
        self.play_button.setToolTip("Пауза / Продолжить")
        self.play_button.clicked.connect(owner.engine.toggle_play_pause)
        layout.addWidget(self.play_button)

        next_button = QPushButton()
        next_button.setIcon(make_transport_icon("next", 21)); next_button.setIconSize(QSize(21, 21))
        next_button.clicked.connect(owner.play_next)
        layout.addWidget(next_button)

        self.current_label = QLabel("00:00")
        layout.addWidget(self.current_label)

        self.seek_slider = QSlider(Qt.Horizontal)
        self.seek_slider.setRange(0, 1000)
        self.seek_slider.setMinimumWidth(130)
        self.seek_slider.sliderPressed.connect(lambda: setattr(self, "_seeking", True))
        self.seek_slider.sliderReleased.connect(self._seek_to_position)
        layout.addWidget(self.seek_slider, 1)

        self.total_label = QLabel("00:00")
        layout.addWidget(self.total_label)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 125)
        self.volume_slider.setFixedWidth(78)
        self.volume_slider.setValue(owner.engine.get_volume())
        self.volume_slider.valueChanged.connect(owner.engine.set_volume)
        layout.addWidget(self.volume_slider)

        exit_button = QPushButton("⛶")
        exit_button.setToolTip("Выйти из полноэкранного режима")
        exit_button.clicked.connect(owner.exit_fullscreen)
        layout.addWidget(exit_button)

        self._opacity = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._opacity)
        self._opacity.setOpacity(0.0)
        self._fade_target = 0.0
        self._fade = QPropertyAnimation(self._opacity, b"opacity", self)
        self._fade.setDuration(240)
        self._fade.setEasingCurve(QEasingCurve.OutCubic)
        self._fade.finished.connect(self._on_fade_finished)

        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.setInterval(2100)
        self._hide_timer.timeout.connect(self.fade_out)
        self.hide()

    def place_at_bottom(self):
        parent = self.parentWidget()
        if parent is None:
            return
        margin = 32
        width = max(420, parent.width() - margin * 2)
        width = min(width, max(1, parent.width() - 12))
        self.setGeometry(
            max(6, (parent.width() - width) // 2),
            max(6, parent.height() - self.height() - 28),
            width,
            self.height()
        )

    def show_animated(self):
        self.place_at_bottom()
        self._hiding = False
        self._hide_timer.start()
        if self.isVisible() and self._fade_target == 1.0:
            return
        self.show()
        self.raise_()
        self._fade.stop()
        self._fade_target = 1.0
        self._fade.setStartValue(self._opacity.opacity())
        self._fade.setEndValue(1.0)
        self._fade.start()

    def fade_out(self):
        if not self.isVisible():
            return
        if self.underMouse():
            self._hide_timer.start()
            return
        if self._fade_target == 0.0:
            return
        self._hiding = True
        self._fade.stop()
        self._fade_target = 0.0
        self._fade.setStartValue(self._opacity.opacity())
        self._fade.setEndValue(0.0)
        self._fade.start()

    def _on_fade_finished(self):
        if getattr(self, "_hiding", False) and self._opacity.opacity() <= 0.01:
            self.hide()

    def mouseMoveEvent(self, event):
        self._hide_timer.start()
        super().mouseMoveEvent(event)

    def enterEvent(self, event):
        self._hide_timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hide_timer.start()
        super().leaveEvent(event)

    def _seek_to_position(self):
        self._seeking = False
        duration = self.owner.engine.get_duration_ms()
        if duration > 0:
            self.owner.engine.seek_ms(int(self.seek_slider.value() * duration / 1000))

    def update_position(self, current_ms, duration_ms):
        if duration_ms <= 0:
            return
        if not self._seeking:
            self.seek_slider.setValue(max(0, min(1000, int(current_ms * 1000 / duration_ms))))
        self.current_label.setText(format_ms(current_ms))
        self.total_label.setText(format_ms(duration_ms))

    def update_state(self, state):
        icon_size = 25 if self.play_button.objectName() == "FullscreenPlayButton" else 21
        self.play_button.setIcon(make_transport_icon("pause" if state == "playing" else "play", icon_size))

    def update_track(self, info):
        title = info.get("title", "KRAI PLAYER")
        artist = info.get("artist", "")
        self.title_label.setText(f"{title} — {artist}" if artist else title)


class KraiMainWindow(QMainWindow):
    def __init__(self, logo_path: str, initial_files: list[str] | None = None):
        super().__init__()
        self.logo_path = logo_path
        self.db = MediaDatabase()
        self.engine = KraiPlaybackEngine(self)
        self.scanner: LibraryScannerWorker | None = None
        self.play_queue: list[dict] = []
        self.queue_index: int = -1
        self.shuffle_enabled = self.db.get_setting("shuffle", "0") == "1"
        self.repeat_mode = self.db.get_setting("repeat_mode", "off")
        self._is_seeking = False
        self._is_fullscreen = False
        self._fullscreen_cursor_timer = QTimer(self)
        self._fullscreen_cursor_timer.setInterval(60)
        self._fullscreen_cursor_timer.timeout.connect(self._poll_fullscreen_cursor)
        self._last_saved_pos = 0
        self._music_transition_pending = False
        self._music_fade_in_pending = False
        self._music_fade_elapsed = 0
        self._music_fade_duration = 0
        self._music_fade_from = 0
        self._music_fade_to = 0
        self._music_fade_callback = None
        self._music_fade_timer = QTimer(self)
        self._music_fade_timer.setInterval(40)
        self._music_fade_timer.timeout.connect(self._step_music_fade)
        self._mini_player: WinampMiniPlayer | None = None
        self._show_remaining_time = False
        self._closing = False
        self._progress_save_timer = QTimer(self)
        self._progress_save_timer.setInterval(5000)
        self._progress_save_timer.timeout.connect(self._save_playback_progress)
        self._progress_save_timer.start()

        self._base_window_width = 1380
        self._base_window_height = 860
        self._window_auto_scale = 1.0
        self._resize_scale_pending = False

        self.setWindowTitle("KRAI PLAYER — Premium Glass Edition")
        self.resize(self._base_window_width, self._base_window_height)
        if os.path.exists(logo_path):
            self.setWindowIcon(QIcon(logo_path))
        self.setAcceptDrops(True)
        saved_theme = normalize_theme_name(self.db.get_setting("theme", "silver_glass"))
        self.db.set_setting("theme", saved_theme)
        self.setStyleSheet(get_theme_stylesheet(saved_theme))

        self._build_ui()
        self._fullscreen_controls = FullscreenVideoControls(self, self.video_surface)
        self._capture_interface_metrics()
        self._apply_interface_scale(self.scale_slider.value() / 100.0)
        # A separate native top-level surface is used for fullscreen video.
        # This lets LibVLC render across the entire monitor without leaving the
        # embedded video widget visible in the main window.
        self._fullscreen_video_window = FullscreenVideoSurface(
            self.exit_fullscreen, self.show_video_context_menu, self.toggle_fullscreen
        )
        self._native_video_input_filter = _WindowsVideoInputFilter(self) if sys.platform.startswith("win") else None
        if self._native_video_input_filter is not None:
            app = QApplication.instance()
            if app is not None:
                app.installNativeEventFilter(self._native_video_input_filter)
        self.visualizer.set_accent_color(get_theme_palette(saved_theme)["accent"])
        self._connect_signals()
        self._setup_shortcuts()
        self._restore_saved_settings()
        self.refresh_all_views()

        if self.db.get_setting("auto_scan_on_start", "1") == "1" and self.db.get_watched_folders():
            QTimer.singleShot(700, lambda: self.start_folder_scan(self.db.get_watched_folders()))
        if initial_files:
            QTimer.singleShot(300, lambda: self.open_external_paths(initial_files))
        elif (
            self.db.get_setting("resume_video", self.db.get_setting("resume_playback", "1")) == "1"
            or self.db.get_setting("resume_audio", self.db.get_setting("resume_playback", "1")) == "1"
        ):
            # Restore only if the most recent media type has resume enabled.
            QTimer.singleShot(1200, self.resume_last_session)

    def resizeEvent(self, event):
        """Adapt the interface scale when the user resizes the main window."""
        super().resizeEvent(event)
        if self._is_fullscreen and hasattr(self, "_fullscreen_controls"):
            QTimer.singleShot(0, self._fullscreen_controls.place_at_bottom)
            return
        if (
            not hasattr(self, "_interface_widget_metrics")
            or self._is_fullscreen
            or self.isMinimized()
        ):
            return
        if self._resize_scale_pending:
            return
        self._resize_scale_pending = True
        QTimer.singleShot(0, self._apply_window_resize_scale)

    def _apply_window_resize_scale(self):
        """Combine the user's zoom preference with a bounded window-size scale."""
        self._resize_scale_pending = False
        if self._is_fullscreen or not hasattr(self, "scale_slider"):
            return
        width_ratio = self.width() / max(1, self._base_window_width)
        height_ratio = self.height() / max(1, self._base_window_height)
        # Use the tighter dimension so controls never overflow a short or narrow window.
        self._window_auto_scale = max(0.75, min(1.15, min(width_ratio, height_ratio)))
        user_scale = self.scale_slider.value() / 100.0
        combined_scale = max(0.10, min(1.30, user_scale * self._window_auto_scale))
        self._apply_interface_scale(combined_scale)

    @staticmethod
    def _create_home_navigation_icon() -> QIcon:
        """Create a small dimensional brushed-silver home glyph for navigation."""
        pixmap = QPixmap(72, 72)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing, True)

        roof = QPainterPath()
        roof.moveTo(9, 34)
        roof.lineTo(34, 10)
        roof.quadTo(36, 8, 39, 11)
        roof.lineTo(63, 34)
        roof.quadTo(66, 39, 61, 41)
        roof.lineTo(57, 41)
        roof.lineTo(36, 22)
        roof.lineTo(15, 41)
        roof.lineTo(11, 41)
        roof.quadTo(6, 39, 9, 34)
        roof.closeSubpath()
        roof_gradient = QLinearGradient(0, 10, 0, 42)
        roof_gradient.setColorAt(0.0, QColor("#FFFFFF"))
        roof_gradient.setColorAt(0.24, QColor("#E8EEF5"))
        roof_gradient.setColorAt(0.58, QColor("#8795A7"))
        roof_gradient.setColorAt(1.0, QColor("#465466"))
        painter.setPen(QPen(QColor(255, 255, 255, 205), 1.5))
        painter.setBrush(roof_gradient)
        painter.drawPath(roof)

        body = QPainterPath()
        body.moveTo(17, 36)
        body.lineTo(36, 20)
        body.lineTo(55, 36)
        body.lineTo(55, 60)
        body.quadTo(55, 63, 52, 63)
        body.lineTo(20, 63)
        body.quadTo(17, 63, 17, 60)
        body.closeSubpath()
        body_gradient = QLinearGradient(0, 24, 0, 64)
        body_gradient.setColorAt(0.0, QColor("#F7FAFD"))
        body_gradient.setColorAt(0.2, QColor("#C6D0DC"))
        body_gradient.setColorAt(0.62, QColor("#77869A"))
        body_gradient.setColorAt(1.0, QColor("#3D4A5C"))
        painter.setPen(QPen(QColor(255, 255, 255, 190), 1.4))
        painter.setBrush(body_gradient)
        painter.drawPath(body)

        door = QPainterPath()
        door.addRoundedRect(30, 43, 12, 20, 3, 3)
        door_gradient = QLinearGradient(0, 43, 0, 63)
        door_gradient.setColorAt(0.0, QColor("#526174"))
        door_gradient.setColorAt(1.0, QColor("#202B3A"))
        painter.setPen(QPen(QColor(255, 255, 255, 100), 0.8))
        painter.setBrush(door_gradient)
        painter.drawPath(door)

        painter.setPen(QPen(QColor(255, 255, 255, 155), 1.2))
        painter.drawLine(20, 39, 36, 25)
        painter.end()
        return QIcon(pixmap)

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("CentralRoot")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(245)
        side_lay = QVBoxLayout(self.sidebar)
        side_lay.setContentsMargins(16, 20, 16, 16)
        side_lay.setSpacing(8)

        brand = QHBoxLayout()
        if os.path.exists(self.logo_path):
            lbl = QLabel()
            lbl.setPixmap(QPixmap(self.logo_path).scaled(42, 42, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            brand.addWidget(lbl)
        krai_lbl = QLabel("KRAI PLAYER")
        krai_lbl.setStyleSheet("font-size: 18px; font-weight: 900; color: #FFFFFF;")
        apply_neon_glow(krai_lbl, "#C7D0DC", 16)
        brand.addWidget(krai_lbl)
        side_lay.addLayout(brand)
        side_lay.addSpacing(12)

        self.nav_buttons = {}
        for key, text in [
            ("video", "🎬   Видео"),
            ("music", "🎵   Музыка"),
            ("playlists", "≣   Плейлисты"),
            ("settings", "⚙   Настройки"),
        ]:
            btn = QPushButton(text)
            btn.setProperty("class", "NavBtn")
            btn.clicked.connect(lambda checked=False, k=key: self.switch_page(k))
            side_lay.addWidget(btn)
            self.nav_buttons[key] = btn

        side_lay.addStretch()
        open_f = QPushButton("+ Открыть файл")
        open_f.setProperty("class", "NeonPrimary")
        open_f.clicked.connect(self.dialog_open_files)
        side_lay.addWidget(open_f)

        add_d = QPushButton("+ Добавить папку")
        add_d.setProperty("class", "NeonSecondary")
        add_d.clicked.connect(self.dialog_add_folder)
        side_lay.addWidget(add_d)
        body.addWidget(self.sidebar)

        right_col = QVBoxLayout()
        right_col.setContentsMargins(20, 16, 20, 12)
        right_col.setSpacing(14)
        self._right_col_layout = right_col
        self._right_col_margins = right_col.contentsMargins()
        self._right_col_spacing = right_col.spacing()

        self.top_bar_widget = QWidget()
        top_bar = QHBoxLayout(self.top_bar_widget)
        self.page_header_lbl = QLabel("Видео")
        self.page_header_lbl.setStyleSheet("font-size: 24px; font-weight: 800; color: #FFFFFF;")
        top_bar.addWidget(self.page_header_lbl)
        top_bar.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Поиск фильмов, треков, исполнителей...")
        self.search_input.setFixedWidth(340)
        self.search_input.textChanged.connect(self.refresh_all_views)
        top_bar.addWidget(self.search_input)

        self.sort_combo = QComboBox()
        for label, val in [
            ("Дата добавления — новые сначала", "added_at_desc"),
            ("Дата добавления — старые сначала", "added_at_asc"),
            ("Исполнитель — А-Я", "artist_asc"),
            ("Исполнитель — Я-А", "artist_desc"),
            ("Название — А-Я", "title_asc"),
            ("Название — Я-А", "title_desc"),
            ("По длительности", "duration_desc"),
            ("Недавно открытые", "recent_desc"),
        ]:
            self.sort_combo.addItem(label, val)
        self.sort_combo.currentIndexChanged.connect(self.refresh_all_views)
        top_bar.addWidget(self.sort_combo)
        self.chk_favorites_only = QCheckBox("★ Избранное")
        self.chk_favorites_only.setToolTip("Показывать только избранные аудио и видео")
        self.chk_favorites_only.toggled.connect(self.refresh_all_views)
        top_bar.addWidget(self.chk_favorites_only)
        right_col.addWidget(self.top_bar_widget)

        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_video_page())
        self.pages.addWidget(self._build_music_page())
        self.pages.addWidget(self._build_playlists_page())
        self.pages.addWidget(self._build_settings_page())
        right_col.addWidget(self.pages, 1)

        body.addLayout(right_col, 1)
        root.addLayout(body, 1)
        self._build_transport_bar(root)
        self.switch_page("video")

    def _build_video_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(8, 8, 8, 8)
        self.video_splitter = QSplitter(Qt.Vertical, page)
        self.video_splitter.setObjectName("VideoWorkspaceSplitter")
        self.video_splitter.setChildrenCollapsible(False)
        self.video_splitter.setHandleWidth(10)
        self.video_splitter.setStyleSheet("""
            QSplitter#VideoWorkspaceSplitter::handle:vertical {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 rgba(105,119,137,0.22),
                    stop:0.5 rgba(220,229,239,0.72),
                    stop:1 rgba(105,119,137,0.22));
                border-top: 1px solid rgba(255,255,255,0.24);
                border-bottom: 1px solid rgba(10,16,24,0.5);
            }
            QSplitter#VideoWorkspaceSplitter::handle:vertical:hover {
                background: rgba(215,225,238,0.82);
            }
        """)
        self.video_surface = VideoSurface(
            self.toggle_fullscreen, self.show_video_context_menu
        )
        self.video_surface.setMinimumHeight(220)
        self._video_surface_normal_style = "background-color: #05080D; border: 1px solid rgba(199,208,220,0.42); border-radius: 12px;"
        self.video_surface.setStyleSheet(self._video_surface_normal_style)
        self._video_page_layout = lay
        self._video_page_margins = lay.contentsMargins()
        self._video_page_spacing = lay.spacing()
        self.video_splitter.addWidget(self.video_surface)

        self._video_controls_container = QWidget()
        controls_layout = QVBoxLayout(self._video_controls_container)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(8)
        tools = QFrame()
        tools.setProperty("class", "GlassPanel")
        tl = QHBoxLayout(tools)
        self.video_meta_lbl = QLabel("Видео не выбрано")
        tl.addWidget(self.video_meta_lbl, 1)
        self.audio_track_combo = QComboBox()
        self.audio_track_combo.currentIndexChanged.connect(
            lambda: self.engine.set_audio_track(
                int(self.audio_track_combo.currentData())
                if self.audio_track_combo.currentData() is not None else -1
            )
        )
        tl.addWidget(QLabel("Аудио:"))
        tl.addWidget(self.audio_track_combo)

        self.sub_track_combo = QComboBox()
        self.sub_track_combo.currentIndexChanged.connect(
            lambda: self.engine.set_subtitle_track(
                int(self.sub_track_combo.currentData())
                if self.sub_track_combo.currentData() is not None else -1
            )
        )
        tl.addWidget(QLabel("Субтитры:"))
        tl.addWidget(self.sub_track_combo)

        sub_btn = QPushButton("Файл SRT/ASS")
        sub_btn.setProperty("class", "NeonSecondary")
        sub_btn.clicked.connect(self.dialog_load_subtitle)
        tl.addWidget(sub_btn)

        self.rate_combo = QComboBox()
        for r in ("0.5x", "0.75x", "1.0x", "1.25x", "1.5x", "2.0x"):
            self.rate_combo.addItem(r, float(r.rstrip("x")))
        self.rate_combo.setCurrentText("1.0x")
        self.rate_combo.currentIndexChanged.connect(lambda: self.engine.set_rate(float(self.rate_combo.currentData() or 1.0)))
        tl.addWidget(QLabel("Скорость:"))
        tl.addWidget(self.rate_combo)

        fs_btn = QPushButton("⛶ Полный экран")
        fs_btn.setProperty("class", "NeonPrimary")
        fs_btn.clicked.connect(self.toggle_fullscreen)
        tl.addWidget(fs_btn)
        self._video_tools_panel = tools
        controls_layout.addWidget(tools)

        picture = QFrame()
        picture.setProperty("class", "GlassPanel")
        picture_row = QHBoxLayout(picture)
        picture_row.setContentsMargins(10, 6, 10, 6)

        picture_row.addWidget(QLabel("Фрагмент A–B:"))
        mark_a_btn = QPushButton("A · Начало")
        mark_a_btn.setProperty("class", "NeonSecondary")
        mark_a_btn.clicked.connect(self.mark_ab_loop_start)
        picture_row.addWidget(mark_a_btn)
        mark_b_btn = QPushButton("B · Конец")
        mark_b_btn.setProperty("class", "NeonSecondary")
        mark_b_btn.clicked.connect(self.mark_ab_loop_end)
        picture_row.addWidget(mark_b_btn)
        clear_ab_btn = QPushButton("Сброс A–B")
        clear_ab_btn.setProperty("class", "NeonSecondary")
        clear_ab_btn.clicked.connect(self.clear_ab_loop)
        picture_row.addWidget(clear_ab_btn)

        picture_row.addSpacing(8)
        picture_row.addWidget(QLabel("Кадр:"))
        frame_btn = QPushButton("Следующий кадр")
        frame_btn.setProperty("class", "NeonSecondary")
        frame_btn.clicked.connect(self.engine.step_frame)
        picture_row.addWidget(frame_btn)

        snapshot_btn = QPushButton("Снимок")
        snapshot_btn.setProperty("class", "NeonSecondary")
        snapshot_btn.clicked.connect(self.save_video_snapshot)
        picture_row.addWidget(snapshot_btn)

        picture_row.addSpacing(8)
        picture_row.addWidget(QLabel("Соотношение:"))
        self.aspect_combo = QComboBox()
        for label, value in [("Авто", ""), ("16:9", "16:9"), ("4:3", "4:3"), ("1:1", "1:1"), ("2.35:1", "2.35:1")]:
            self.aspect_combo.addItem(label, value)
        self.aspect_combo.currentIndexChanged.connect(lambda: self.engine.set_video_aspect_ratio(self.aspect_combo.currentData() or None))
        picture_row.addWidget(self.aspect_combo)

        picture_row.addWidget(QLabel("Масштаб:"))
        self.zoom_combo = QComboBox()
        for label, value in [("Авто", 0.0), ("50%", 0.5), ("100%", 1.0), ("150%", 1.5), ("200%", 2.0)]:
            self.zoom_combo.addItem(label, value)
        self.zoom_combo.currentIndexChanged.connect(lambda: self.engine.set_video_scale(float(self.zoom_combo.currentData() or 0.0)))
        picture_row.addWidget(self.zoom_combo)
        picture_row.addStretch()
        self._video_picture_panel = picture
        controls_layout.addWidget(picture)

        adjustments = QFrame()
        adjustments.setProperty("class", "GlassPanel")
        adj_row = QHBoxLayout(adjustments)
        adj_row.setContentsMargins(10, 4, 10, 4)
        self.video_adjustment_sliders = {}
        for key, label in [("brightness", "Яркость"), ("contrast", "Контраст"), ("saturation", "Насыщенность")]:
            adj_row.addWidget(QLabel(label))
            slider = QSlider(Qt.Horizontal)
            slider.setRange(50, 150)
            slider.setValue(100)
            slider.setFixedWidth(105)
            slider.valueChanged.connect(lambda value, name=key: self.engine.set_video_adjustment(name, value / 100.0))
            adj_row.addWidget(slider)
            self.video_adjustment_sliders[key] = slider
        reset_picture_btn = QPushButton("Сбросить")
        reset_picture_btn.setProperty("class", "NeonSecondary")
        reset_picture_btn.clicked.connect(self.reset_video_picture)
        adj_row.addWidget(reset_picture_btn)
        self._video_adjustments_panel = adjustments
        controls_layout.addWidget(adjustments)

        self.video_scroll = QScrollArea()
        self.video_scroll.setWidgetResizable(True)
        # Keep mouse-wheel scrolling for long libraries, but remove the distracting
        # permanent scrollbar from the video workspace.
        self.video_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.video_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.video_scroll.setStyleSheet("border: none; background: transparent;")
        vhost = QWidget()
        self.video_grid = QGridLayout(vhost)
        self.video_grid.setSpacing(14)
        self.video_scroll.setWidget(vhost)
        controls_layout.addWidget(self.video_scroll, 1)
        self.video_splitter.addWidget(self._video_controls_container)
        self.video_splitter.setStretchFactor(0, 4)
        self.video_splitter.setStretchFactor(1, 1)
        self.video_splitter.setSizes([560, 260])
        self.video_splitter.handle(1).setToolTip("Перетащите разделитель вверх или вниз, чтобы изменить размер видео")
        lay.addWidget(self.video_splitter, 1)
        return page

    def _build_music_page(self) -> QWidget:
        page = QWidget()
        lay = QHBoxLayout(page)
        left = QFrame()
        left.setProperty("class", "GlassPanel")
        left.setFixedWidth(430)
        ll = QVBoxLayout(left)

        self.music_title_lbl = QLabel("Выберите трек")
        self.music_title_lbl.setStyleSheet("font-size: 17px; font-weight: 800;")
        self.music_artist_lbl = QLabel("KRAI PLAYER")
        self.music_artist_lbl.setStyleSheet("color: #C7D0DC;")
        ll.addWidget(self.music_title_lbl)
        ll.addWidget(self.music_artist_lbl)

        visualizer_row = QHBoxLayout()
        visualizer_row.addWidget(QLabel("Визуализация:"))
        self.visualizer_mode_combo = QComboBox()
        self.visualizer_mode_combo.addItem("Spectrum", "spectrum")
        self.visualizer_mode_combo.addItem("Mirror Spectrum", "mirror")
        self.visualizer_mode_combo.addItem("Circular Orbit", "circular")
        self.visualizer_mode_combo.addItem("Bass Pulse", "bass")
        self.visualizer_mode_combo.addItem("Liquid Waves", "liquid")
        self.visualizer_mode_combo.addItem("Fire Pulse · Огонь", "fire")
        self.visualizer_mode_combo.addItem("Subwoofer · Динамик", "speaker")
        saved_visualizer = self.db.get_setting("visualizer_mode", "spectrum")
        mode_index = self.visualizer_mode_combo.findData(saved_visualizer)
        self.visualizer_mode_combo.setCurrentIndex(mode_index if mode_index >= 0 else 0)
        self.visualizer_mode_combo.currentIndexChanged.connect(self.on_visualizer_mode_changed)
        visualizer_row.addWidget(self.visualizer_mode_combo)
        immersive_btn = QPushButton("⛶ IMMERSIVE")
        immersive_btn.setProperty("class", "NeonPrimary")
        immersive_btn.setToolTip("Открыть полноэкранную музыкальную визуализацию")
        immersive_btn.clicked.connect(self.open_immersive_visualizer)
        visualizer_row.addWidget(immersive_btn)

        self.visualizer_size_btn = QPushButton("↕ Размер")
        self.visualizer_size_btn.setToolTip("Показать или скрыть настройку высоты визуализатора")
        self.visualizer_size_btn.setCheckable(True)
        self.visualizer_size_btn.toggled.connect(self.toggle_visualizer_size_control)
        visualizer_row.addWidget(self.visualizer_size_btn)
        visualizer_row.addStretch()
        ll.addLayout(visualizer_row)

        self.visualizer_size_slider = QSlider(Qt.Horizontal)
        self.visualizer_size_slider.setRange(80, 300)
        self.visualizer_size_slider.setFixedWidth(150)
        saved_visualizer_height = int(self.db.get_setting("visualizer_height", "150"))
        saved_visualizer_height = max(80, min(300, saved_visualizer_height))
        self.visualizer_size_slider.setValue(saved_visualizer_height)
        self.visualizer_size_slider.setToolTip("Высота визуализатора: 80–300 пикселей")
        self.visualizer_size_slider.valueChanged.connect(self.on_visualizer_size_changed)
        self.visualizer_size_slider.hide()
        ll.addWidget(self.visualizer_size_slider, 0, Qt.AlignRight)

        self.visualizer = NeonVisualizerWidget()
        self.visualizer.set_mode(self.visualizer_mode_combo.currentData())
        self.visualizer.setFixedHeight(saved_visualizer_height)
        ll.addWidget(self.visualizer)

        eq_top = QHBoxLayout()
        eq_top.addWidget(QLabel("Эквалайзер · 10 полос"))
        eq_top.addWidget(QLabel("Preamp"))
        self.eq_preamp_slider = QSlider(Qt.Horizontal)
        self.eq_preamp_slider.setRange(-120, 120)
        self.eq_preamp_slider.setValue(int(float(self.db.get_setting("eq_preamp", "0.0")) * 10))
        self.eq_preamp_slider.setFixedWidth(112)
        self.eq_preamp_slider.valueChanged.connect(self.on_eq_preamp_moved)
        eq_top.addWidget(self.eq_preamp_slider)
        eq_top.addStretch()
        self.eq_preset_combo = QComboBox()
        for name in list(EQ_PRESETS.keys()) + ["Custom"]:
            self.eq_preset_combo.addItem(name)
        custom_presets = self._get_custom_eq_presets()
        for custom_name in custom_presets:
            if self.eq_preset_combo.findText(custom_name) < 0:
                self.eq_preset_combo.addItem(custom_name)
        self.eq_preset_combo.currentTextChanged.connect(self.on_eq_preset_changed)
        eq_top.addWidget(self.eq_preset_combo)
        save_eq_btn = QPushButton("＋ Сохранить пресет")
        save_eq_btn.setProperty("class", "NeonSecondary")
        save_eq_btn.clicked.connect(self.save_eq_preset)
        eq_top.addWidget(save_eq_btn)
        ll.addLayout(eq_top)

        bands_row = QHBoxLayout()
        self.eq_sliders = []
        for i, fl in enumerate(["60", "170", "310", "600", "1K", "3K", "6K", "12K", "14K", "16K"]):
            col = QVBoxLayout()
            sl = QSlider(Qt.Vertical)
            sl.setRange(-150, 150)
            sl.setMinimumHeight(130)
            sl.valueChanged.connect(lambda val, idx=i: self.on_eq_slider_moved(idx, val / 10.0))
            col.addWidget(sl, 1, Qt.AlignHCenter)
            col.addWidget(QLabel(fl), 0, Qt.AlignHCenter)
            bands_row.addLayout(col)
            self.eq_sliders.append(sl)
        ll.addLayout(bands_row)
        lay.addWidget(left)

        right = QFrame()
        right.setProperty("class", "GlassPanel")
        rl = QVBoxLayout(right)
        music_actions = QHBoxLayout()
        music_actions.addStretch()
        play_all = QPushButton("▶ Играть всё")
        play_all.setProperty("class", "NeonPrimary")
        play_all.clicked.connect(self.play_all_music)
        music_actions.addWidget(play_all)
        clear_queue_btn = QPushButton("Очистить очередь")
        clear_queue_btn.setProperty("class", "NeonSecondary")
        clear_queue_btn.setToolTip("Очистить очередь воспроизведения, не удаляя музыку из медиатеки")
        clear_queue_btn.clicked.connect(self.clear_play_queue)
        music_actions.addWidget(clear_queue_btn)
        rl.addLayout(music_actions)
        self.music_list = QListWidget()
        self.music_list.setIconSize(QSize(44, 44))
        self.music_list.setSpacing(4)
        self.music_list.setDragDropMode(QListWidget.InternalMove)
        self.music_list.setDefaultDropAction(Qt.MoveAction)
        self.music_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.music_list.customContextMenuRequested.connect(self.show_music_queue_menu)
        self.music_list.itemDoubleClicked.connect(self.on_music_item_double_clicked)
        rl.addWidget(self.music_list, 1)
        queue_hint = QLabel("Перетаскивайте треки, чтобы менять порядок очереди")
        queue_hint.setStyleSheet("color: #C5CEDA; font-size: 11px;")
        rl.addWidget(queue_hint)
        lay.addWidget(right, 1)
        return page

    def _build_playlists_page(self) -> QWidget:
        page = QWidget()
        lay = QHBoxLayout(page)
        left = QFrame()
        left.setProperty("class", "GlassPanel")
        left.setFixedWidth(290)
        ll = QVBoxLayout(left)
        b_new = QPushButton("+ Создать плейлист")
        b_new.setProperty("class", "NeonPrimary")
        b_new.clicked.connect(self.dialog_create_playlist)
        ll.addWidget(b_new)
        self.playlists_list = QListWidget()
        self.playlists_list.currentItemChanged.connect(self.on_playlist_selected)
        ll.addWidget(self.playlists_list, 1)
        b_del = QPushButton("Удалить плейлист")
        b_del.setProperty("class", "NeonSecondary")
        b_del.clicked.connect(self.delete_selected_playlist)
        ll.addWidget(b_del)
        lay.addWidget(left)

        right = QFrame()
        right.setProperty("class", "GlassPanel")
        rl = QVBoxLayout(right)
        self.pl_title_lbl = QLabel("Выберите плейлист")
        rl.addWidget(self.pl_title_lbl)
        self.playlist_tracks_list = QListWidget()
        self.playlist_tracks_list.setIconSize(QSize(52, 52))
        self.playlist_tracks_list.setSpacing(5)
        self.playlist_tracks_list.itemDoubleClicked.connect(self.on_playlist_track_double_clicked)
        rl.addWidget(self.playlist_tracks_list, 1)
        lay.addWidget(right, 1)
        return page

    def _set_resume_preference(self, media_type: str, enabled: bool):
        key = "resume_video" if media_type == "video" else "resume_audio"
        self.db.set_setting(key, "1" if enabled else "0")
        if not enabled:
            self.db.clear_playback_positions(media_type)
        NeonToast(self, ("Продолжение фильмов включено" if media_type == "video" else "Продолжение музыки включено")
                  if enabled else
                  ("Продолжение фильмов отключено" if media_type == "video" else "Продолжение музыки отключено"))

    def _build_settings_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        panel = QFrame()
        panel.setProperty("class", "GlassPanel")
        pl = QVBoxLayout(panel)
        pl.setSpacing(14)

        resume_group = QFrame()
        resume_layout = QVBoxLayout(resume_group)
        resume_layout.setContentsMargins(0, 0, 0, 0)
        resume_layout.setSpacing(8)
        resume_title = QLabel("Продолжение воспроизведения")
        resume_title.setStyleSheet("font-weight: 800; color: #FFFFFF;")
        resume_layout.addWidget(resume_title)

        legacy_resume = self.db.get_setting("resume_playback", "1")
        self.chk_resume_video = QCheckBox("Фильмы — продолжать с места остановки")
        self.chk_resume_video.setChecked(self.db.get_setting("resume_video", legacy_resume) == "1")
        self.chk_resume_video.toggled.connect(lambda enabled: self._set_resume_preference("video", enabled))
        resume_layout.addWidget(self.chk_resume_video)

        self.chk_resume_audio = QCheckBox("Музыка — продолжать с места остановки")
        self.chk_resume_audio.setChecked(self.db.get_setting("resume_audio", legacy_resume) == "1")
        self.chk_resume_audio.toggled.connect(lambda enabled: self._set_resume_preference("audio", enabled))
        resume_layout.addWidget(self.chk_resume_audio)
        pl.addWidget(resume_group)

        self.chk_autoscan = QCheckBox("Автоматически сканировать отслеживаемые папки при запуске")
        self.chk_autoscan.setChecked(self.db.get_setting("auto_scan_on_start", "1") == "1")
        self.chk_autoscan.toggled.connect(lambda v: self.db.set_setting("auto_scan_on_start", "1" if v else "0"))
        pl.addWidget(self.chk_autoscan)

        theme_row = QHBoxLayout()
        theme_row.addWidget(QLabel("Оформление:"))
        self.theme_combo = QComboBox()
        for theme_name, theme_label in THEME_NAMES.items():
            self.theme_combo.addItem(theme_label, theme_name)
        current_theme = normalize_theme_name(self.db.get_setting("theme", "silver_glass"))
        theme_index = self.theme_combo.findData(current_theme)
        self.theme_combo.setCurrentIndex(theme_index if theme_index >= 0 else 0)
        self.theme_combo.currentIndexChanged.connect(self.on_theme_changed)
        theme_row.addWidget(self.theme_combo)
        theme_hint = QLabel("5 цветовых тем · Silver по умолчанию · контрастный текст")
        theme_hint.setStyleSheet("color: #C5CEDA;")
        theme_row.addWidget(theme_hint)
        theme_row.addStretch()
        pl.addLayout(theme_row)

        sc_row = QHBoxLayout()
        sc_row.addWidget(QLabel("Масштаб интерфейса:"))
        self.scale_slider = QSlider(Qt.Horizontal)
        self.scale_slider.setRange(10, 130)
        self.scale_slider.setSingleStep(1)
        self.scale_slider.setPageStep(5)
        self.scale_slider.setFixedWidth(260)
        saved_scale = self.db.get_setting("ui_scale", "100")
        try:
            saved_scale_value = int(round(float(saved_scale) * 100)) if float(saved_scale) <= 2 else int(float(saved_scale))
        except (TypeError, ValueError):
            saved_scale_value = 100
        self.scale_slider.setValue(max(10, min(130, saved_scale_value)))
        self.scale_value_label = QLabel(f"{self.scale_slider.value()}%")
        self.scale_slider.valueChanged.connect(self.on_interface_scale_changed)
        sc_row.addWidget(self.scale_slider)
        sc_row.addWidget(self.scale_value_label)
        sc_row.addStretch()
        pl.addLayout(sc_row)

        shortcut_row = QHBoxLayout()
        shortcut_row.addWidget(QLabel("Управление клавиатурой:"))
        shortcut_btn = QPushButton("Настроить горячие клавиши")
        shortcut_btn.setProperty("class", "NeonSecondary")
        shortcut_btn.clicked.connect(self.open_shortcuts_dialog)
        shortcut_row.addWidget(shortcut_btn)
        shortcut_row.addStretch()
        pl.addLayout(shortcut_row)

        self.folders_list = QListWidget()
        pl.addWidget(self.folders_list, 1)
        lay.addWidget(panel)
        return page

    def _build_transport_bar(self, parent_layout: QVBoxLayout):
        self.transport_bar = QFrame()
        self.transport_bar.setObjectName("TransportBar")
        self.transport_bar.setFixedHeight(92)
        tl = QHBoxLayout(self.transport_bar)
        tl.setContentsMargins(20, 10, 20, 10)

        info = QVBoxLayout()
        self.now_title_lbl = QLabel("KRAI PLAYER готов")
        self.now_title_lbl.setStyleSheet("font-weight: 800; color: #FFFFFF;")
        self.now_title_lbl.setFixedWidth(250)
        self.now_sub_lbl = QLabel("Выберите файл")
        self.now_sub_lbl.setStyleSheet("color: #C5CEDA;")
        self.now_sub_lbl.setFixedWidth(250)
        info.addWidget(self.now_title_lbl)
        info.addWidget(self.now_sub_lbl)
        tl.addLayout(info)

        mid = QVBoxLayout()
        btns = QHBoxLayout()
        btns.addStretch()
        self.shuffle_btn = QPushButton("⤨")
        self.shuffle_btn.setProperty("class", "TransportBtn")
        self.shuffle_btn.clicked.connect(self.toggle_shuffle)
        btns.addWidget(self.shuffle_btn)

        prev_btn = QPushButton()
        prev_btn.setProperty("class", "TransportBtn")
        prev_btn.setIcon(make_transport_icon("previous", 23)); prev_btn.setIconSize(QSize(23, 23))
        prev_btn.setToolTip("Предыдущий трек / фильм")
        prev_btn.clicked.connect(self.play_previous)
        btns.addWidget(prev_btn)

        self.play_pause_btn = QPushButton()
        self.play_pause_btn.setProperty("class", "PlayHeroBtn")
        self.play_pause_btn.setIcon(make_transport_icon("play", 28)); self.play_pause_btn.setIconSize(QSize(28, 28))
        self.play_pause_btn.setToolTip("Пауза / Продолжить")
        self.play_pause_btn.clicked.connect(self.engine.toggle_play_pause)
        btns.addWidget(self.play_pause_btn)

        next_btn = QPushButton()
        next_btn.setProperty("class", "TransportBtn")
        next_btn.setIcon(make_transport_icon("next", 23)); next_btn.setIconSize(QSize(23, 23))
        next_btn.setToolTip("Следующий трек / фильм")
        next_btn.clicked.connect(self.play_next)
        btns.addWidget(next_btn)

        self.repeat_btn = QPushButton("↻")
        self.repeat_btn.setProperty("class", "TransportBtn")
        self.repeat_btn.setObjectName("RepeatModeButton")
        self.repeat_btn.setCheckable(True)
        self.repeat_btn.setCursor(Qt.PointingHandCursor)
        self.repeat_btn.setToolTip("Повтор выключен")
        self.repeat_btn.clicked.connect(self.cycle_repeat_mode)
        self._update_repeat_button()
        btns.addWidget(self.repeat_btn)
        btns.addStretch()
        mid.addLayout(btns)

        seek = QHBoxLayout()
        self.cur_time_lbl = QPushButton("00:00")
        self.cur_time_lbl.setProperty("class", "TimeCodeBtn")
        self.cur_time_lbl.setFlat(True)
        self.cur_time_lbl.setCursor(Qt.PointingHandCursor)
        self.cur_time_lbl.setToolTip("Нажмите, чтобы показать оставшееся время")
        self.cur_time_lbl.clicked.connect(self.toggle_time_display)
        self.seek_slider = QSlider(Qt.Horizontal)
        self.seek_slider.setObjectName("SeekSlider")
        self.seek_slider.setRange(0, 1000)
        self.seek_slider.sliderPressed.connect(lambda: setattr(self, "_is_seeking", True))
        self.seek_slider.sliderReleased.connect(self.on_seek_released)
        self.tot_time_lbl = QLabel("00:00")
        seek.addWidget(self.cur_time_lbl)
        seek.addWidget(self.seek_slider, 1)
        seek.addWidget(self.tot_time_lbl)
        mid.addLayout(seek)
        tl.addLayout(mid, 1)

        vol = QHBoxLayout()
        self.mute_btn = QPushButton("◖))")
        self.mute_btn.setProperty("class", "TransportBtn")
        self.mute_btn.clicked.connect(self.toggle_mute)
        vol.addWidget(self.mute_btn)

        self.vol_slider = QSlider(Qt.Horizontal)
        self.vol_slider.setObjectName("VolumeSlider")
        self.vol_slider.setRange(0, 125)
        self.vol_slider.setFixedWidth(110)
        self.vol_slider.valueChanged.connect(self.on_volume_changed)
        vol.addWidget(self.vol_slider)

        self.vol_lbl = QLabel("80%")
        vol.addWidget(self.vol_lbl)
        tl.addLayout(vol)
        self.mini_player_btn = QPushButton("▣ Mini")
        self.mini_player_btn.setProperty("class", "NeonSecondary")
        self.mini_player_btn.setToolTip("Компактный мини-плеер поверх окон")
        self.mini_player_btn.clicked.connect(self.toggle_mini_player)
        tl.addWidget(self.mini_player_btn)
        parent_layout.addWidget(self.transport_bar)

    def _connect_signals(self):
        self.engine.state_changed.connect(self.on_engine_state_changed)
        self.engine.position_changed.connect(self.on_engine_position_changed)
        self.engine.media_loaded.connect(self.on_engine_media_loaded)
        self.engine.tracks_updated.connect(self.on_tracks_updated)
        self.engine.error_occurred.connect(lambda msg: NeonToast(self, msg, is_error=True))
        self.engine.spectrum_updated.connect(self.visualizer.update_bars)
        self.engine.state_changed.connect(self._sync_mini_player_state)
        self.engine.position_changed.connect(self._sync_mini_player_position)
        self.engine.media_loaded.connect(self._sync_mini_player_track)
        self.engine.state_changed.connect(self._fullscreen_controls.update_state)
        self.engine.position_changed.connect(self._fullscreen_controls.update_position)
        self.engine.media_loaded.connect(self._fullscreen_controls.update_track)

    def _shortcut_definitions(self):
        return {
            "play_pause": ("Пауза / Продолжить", "Space", self.engine.toggle_play_pause),
            "seek_forward": ("Перемотка вперёд на 10 секунд", "Right", lambda: self.engine.seek_relative_ms(10000)),
            "seek_back": ("Перемотка назад на 10 секунд", "Left", lambda: self.engine.seek_relative_ms(-10000)),
            "volume_up": ("Увеличить громкость", "Up", lambda: self.vol_slider.setValue(min(125, self.vol_slider.value() + 5))),
            "volume_down": ("Уменьшить громкость", "Down", lambda: self.vol_slider.setValue(max(0, self.vol_slider.value() - 5))),
            "mute": ("Выключить / включить звук", "M", self.toggle_mute),
            "next": ("Следующий трек", "N", self.play_next),
            "previous": ("Предыдущий трек", "P", self.play_previous),
            "mini_player": ("Мини-плеер", "Ctrl+M", self.toggle_mini_player),
            "open_file": ("Открыть файл", "Ctrl+O", self.dialog_open_files),
            "fullscreen": ("Полный экран", "F", self.toggle_fullscreen),
            "seek_forward_60": ("Перемотка вперёд на 60 секунд", "Ctrl+Right", lambda: self.engine.seek_relative_ms(60000)),
            "seek_back_60": ("Перемотка назад на 60 секунд", "Ctrl+Left", lambda: self.engine.seek_relative_ms(-60000)),
            "frame_step": ("Следующий кадр", "Alt+Right", self.engine.step_frame),
            "snapshot": ("Снимок кадра", "Ctrl+Shift+S", self.save_video_snapshot),
            "subtitle_delay_back": ("Задержка субтитров −50 мс", "[", lambda: self.engine.adjust_subtitle_delay(-50000)),
            "subtitle_delay_forward": ("Задержка субтитров +50 мс", "]", lambda: self.engine.adjust_subtitle_delay(50000)),
            "audio_delay_back": ("Задержка аудио −50 мс", "Ctrl+[", lambda: self.engine.adjust_audio_delay(-50000)),
            "audio_delay_forward": ("Задержка аудио +50 мс", "Ctrl+]", lambda: self.engine.adjust_audio_delay(50000)),
            "exit_fullscreen": ("Выход из полного экрана", "Esc", self.exit_fullscreen),
        }

    def _setup_shortcuts(self):
        saved = {}
        try:
            saved = json.loads(self.db.get_setting("hotkeys", "{}"))
            if not isinstance(saved, dict):
                saved = {}
        except (TypeError, ValueError):
            saved = {}

        self._shortcut_objects = []
        for key, (_label, default_sequence, callback) in self._shortcut_definitions().items():
            sequence = str(saved.get(key, default_sequence)).strip() or default_sequence
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.activated.connect(callback)
            self._shortcut_objects.append(shortcut)
            if key in {
                "seek_forward_60", "seek_back_60", "frame_step", "snapshot",
                "subtitle_delay_back", "subtitle_delay_forward",
                "audio_delay_back", "audio_delay_forward"
            }:
                shortcut.setContext(Qt.ApplicationShortcut)

    def open_shortcuts_dialog(self):
        definitions = self._shortcut_definitions()
        try:
            saved = json.loads(self.db.get_setting("hotkeys", "{}"))
            if not isinstance(saved, dict):
                saved = {}
        except (TypeError, ValueError):
            saved = {}

        dialog = QDialog(self)
        dialog.setWindowTitle("Горячие клавиши KRAI PLAYER")
        dialog.setMinimumWidth(520)
        layout = QVBoxLayout(dialog)
        form = QFormLayout()
        editors = {}
        for key, (label, default_sequence, _callback) in definitions.items():
            editor = QKeySequenceEdit(QKeySequence(str(saved.get(key, default_sequence))))
            editors[key] = editor
            form.addRow(label, editor)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QDialog.Accepted:
            return

        updated = {key: editor.keySequence().toString() for key, editor in editors.items()}
        assigned = [value for value in updated.values() if value]
        if len(assigned) != len(set(assigned)):
            NeonToast(self, "Одна комбинация назначена нескольким действиям", is_error=True)
            return

        self.db.set_setting("hotkeys", json.dumps(updated, ensure_ascii=False))
        for shortcut in self._shortcut_objects:
            shortcut.setEnabled(False)
            shortcut.deleteLater()
        self._setup_shortcuts()
        NeonToast(self, "Горячие клавиши сохранены")

    def _restore_saved_settings(self):
        vol = int(self.db.get_setting("volume", "80"))
        self.vol_slider.setValue(vol)
        self.engine.set_volume(vol)
        try:
            bands = json.loads(self.db.get_setting("eq_bands", "[0,0,0,0,0,0,0,0,0,0]"))
            if not isinstance(bands, list):
                raise ValueError("EQ bands must be a list")
        except (TypeError, ValueError):
            bands = [0.0] * 10
        bands = (bands + [0.0] * 10)[:10]
        preamp = float(self.db.get_setting("eq_preamp", "0.0"))
        for i, band in enumerate(bands):
            self.eq_sliders[i].blockSignals(True)
            self.eq_sliders[i].setValue(int(max(-15.0, min(15.0, float(band))) * 10))
            self.eq_sliders[i].blockSignals(False)
        self.engine.set_equalizer(preamp, bands)
        self.eq_preamp_slider.blockSignals(True)
        self.eq_preamp_slider.setValue(int(preamp * 10))
        self.eq_preamp_slider.blockSignals(False)
        saved_preset = self.db.get_setting("eq_preset", "Flat")
        if self.eq_preset_combo.findText(saved_preset) >= 0:
            self.eq_preset_combo.setCurrentText(saved_preset)

    def _sync_mini_player_state(self, state):
        if self._mini_player:
            self._mini_player.update_state(state)

    def _sync_mini_player_position(self, current_ms, duration_ms):
        if self._mini_player:
            self._mini_player.update_position(current_ms, duration_ms)

    def _sync_mini_player_track(self, info):
        if self._mini_player:
            self._mini_player.update_track(info)

    def toggle_mini_player(self):
        if self._mini_player and self._mini_player.isVisible():
            self._mini_player.restore_main()
            return
        if self._mini_player is None:
            self._mini_player = WinampMiniPlayer(self)
        self._mini_player.update_track(self.engine.current_media_info or {})
        self._mini_player.update_state("playing" if self.engine.player and self.engine.player.is_playing() else "paused")
        self._mini_player.show()
        self._mini_player.raise_()
        self.hide()

    def open_immersive_visualizer(self):
        existing = getattr(self, "_immersive_visualizer", None)
        if existing is not None:
            existing.close()
        accent = get_theme_palette(self.db.get_setting("theme", "silver_glass"))["accent"]
        mode = self.visualizer_mode_combo.currentData() or "spectrum"
        window = ImmersiveVisualizerWindow(accent, mode, self)
        self._immersive_visualizer = window
        self.engine.spectrum_updated.connect(window.update_bars)
        window.closed.connect(self._disconnect_immersive_visualizer)
        window.showFullScreen()
        window.setFocus()

    def _disconnect_immersive_visualizer(self, window):
        try:
            self.engine.spectrum_updated.disconnect(window.update_bars)
        except (RuntimeError, TypeError):
            pass
        if getattr(self, "_immersive_visualizer", None) is window:
            self._immersive_visualizer = None

    def toggle_visualizer_size_control(self, visible: bool):
        self.visualizer_size_slider.setVisible(visible)

    def on_visualizer_size_changed(self, height: int):
        height = max(80, min(300, int(height)))
        if hasattr(self, "visualizer"):
            self.visualizer.setFixedHeight(height)
        self.db.set_setting("visualizer_height", str(height))

    def on_visualizer_mode_changed(self, _index: int = -1):
        mode = self.visualizer_mode_combo.currentData() or "spectrum"
        self.visualizer.set_mode(mode)
        self.db.set_setting("visualizer_mode", mode)
        if getattr(self, "_immersive_visualizer", None):
            self._immersive_visualizer.set_mode(mode)

    def show_music_queue_menu(self, position):
        item = self.music_list.itemAt(position)
        if not item:
            return
        menu = QMenu(self)
        play_action = menu.addAction("Играть сейчас")
        add_action = menu.addAction("Добавить в плейлист…")
        chosen = menu.exec(self.music_list.mapToGlobal(position))
        track = item.data(Qt.UserRole)
        if chosen == play_action:
            ordered = [self.music_list.item(i).data(Qt.UserRole) for i in range(self.music_list.count())]
            self.play_media_item(track, queue=ordered)
        elif chosen == add_action:
            self.dialog_add_item_to_playlist(track)

    def _capture_interface_metrics(self):
        """Keep pristine widget/layout metrics so zoom never compounds rounding."""
        self._interface_widget_metrics = []
        self._interface_layout_metrics = []
        root = self.centralWidget()
        if root is None:
            return

        def visit_layout(layout):
            margins = layout.contentsMargins()
            self._interface_layout_metrics.append((
                layout, margins.left(), margins.top(), margins.right(),
                margins.bottom(), layout.spacing()
            ))
            for index in range(layout.count()):
                nested = layout.itemAt(index).layout()
                if nested is not None:
                    visit_layout(nested)

        def visit_widget(widget):
            font = widget.font()
            self._interface_widget_metrics.append((
                widget, font, widget.minimumWidth(), widget.minimumHeight(),
                widget.maximumWidth(), widget.maximumHeight()
            ))
            child_layout = widget.layout()
            if child_layout is not None:
                visit_layout(child_layout)
            for child in widget.findChildren(QWidget, options=Qt.FindDirectChildrenOnly):
                visit_widget(child)

        visit_widget(root)

    def _apply_interface_scale(self, factor: float):
        """Scale fonts, fixed widget dimensions and layout spacing immediately."""
        factor = max(0.10, min(1.30, float(factor)))
        for widget, base_font, min_w, min_h, max_w, max_h in getattr(self, "_interface_widget_metrics", []):
            if not widget:
                continue
            font = base_font
            if font.pointSizeF() > 0:
                font.setPointSizeF(max(1.0, base_font.pointSizeF() * factor))
            elif font.pixelSize() > 0:
                font.setPixelSize(max(1, round(base_font.pixelSize() * factor)))
            widget.setFont(font)
            scaled_min_w = max(0, round(min_w * factor)) if min_w > 0 else 0
            scaled_min_h = max(0, round(min_h * factor)) if min_h > 0 else 0
            scaled_max_w = min(16777215, round(max_w * factor)) if max_w < 16777215 else 16777215
            scaled_max_h = min(16777215, round(max_h * factor)) if max_h < 16777215 else 16777215
            widget.setMinimumSize(scaled_min_w, scaled_min_h)
            widget.setMaximumSize(max(scaled_min_w, scaled_max_w), max(scaled_min_h, scaled_max_h))

        for layout, left, top, right, bottom, spacing in getattr(self, "_interface_layout_metrics", []):
            if not layout:
                continue
            layout.setContentsMargins(
                round(left * factor), round(top * factor),
                round(right * factor), round(bottom * factor)
            )
            if spacing >= 0:
                layout.setSpacing(round(spacing * factor))

        self.centralWidget().updateGeometry()
        self.centralWidget().update()

    def on_interface_scale_changed(self, value: int):
        value = max(10, min(130, int(value)))
        self.scale_value_label.setText(f"{value}%")
        self.db.set_setting("ui_scale", str(value))
        self._apply_interface_scale((value / 100.0) * getattr(self, "_window_auto_scale", 1.0))

    def on_theme_changed(self, _index: int = -1):
        theme_name = normalize_theme_name(self.theme_combo.currentData())
        self.setStyleSheet(get_theme_stylesheet(theme_name))
        if hasattr(self, "visualizer"):
            self.visualizer.set_accent_color(get_theme_palette(theme_name)["accent"])
        self.db.set_setting("theme", theme_name)

    def switch_page(self, key: str):
        mapping = {"video": 0, "music": 1, "playlists": 2, "settings": 3}
        titles = {"video": "Видео", "music": "Музыка", "playlists": "Плейлисты", "settings": "Настройки"}
        self.pages.setCurrentIndex(mapping.get(key, 0))
        self.page_header_lbl.setText(titles.get(key, "KRAI PLAYER"))
        for k, btn in self.nav_buttons.items():
            btn.setProperty("active", "true" if k == key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def refresh_all_views(self):
        search = self.search_input.text()
        sort_by = self.sort_combo.currentData() or "added_at_desc"
        favorites_only = self.chk_favorites_only.isChecked()
        self._populate_grid(self.video_grid, self.db.get_all_media("video", search, sort_by, favorites_only))

        self.music_list.clear()
        for track in self.db.get_all_media("audio", search, sort_by, favorites_only):
            it = QListWidgetItem(f"{track['title']}  —  {track['artist']}    {format_ms(track['duration_ms'])}")
            cover = track.get("poster_path", "")
            if cover and os.path.isfile(cover):
                it.setIcon(QIcon(QPixmap(cover).scaled(44, 44, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)))
            it.setSizeHint(QSize(0, 58))
            it.setData(Qt.UserRole, track)
            self.music_list.addItem(it)
        self._highlight_playing_audio_items()

        self.playlists_list.clear()
        for pl in self.db.get_playlists():
            it = QListWidgetItem(f"≣  {pl['name']} ({pl['track_count']})")
            it.setData(Qt.UserRole, pl)
            self.playlists_list.addItem(it)

        self.folders_list.clear()
        for f in self.db.get_watched_folders():
            self.folders_list.addItem(f)

    def _populate_grid(self, grid: QGridLayout, items: list[dict]):
        while grid.count():
            child = grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        for idx, item in enumerate(items):
            card = MediaPosterCard(item)
            card.play_requested.connect(self.play_media_item)
            card.add_playlist_requested.connect(self.dialog_add_item_to_playlist)
            card.change_cover_requested.connect(self.dialog_change_item_cover)
            card.favorite_requested.connect(self.toggle_favorite_item)
            grid.addWidget(card, idx // 4, idx % 4)

    def toggle_favorite_item(self, item: dict, is_favorite: bool):
        self.db.set_favorite(item["file_path"], is_favorite)
        if getattr(self, "chk_favorites_only", None) and self.chk_favorites_only.isChecked() and not is_favorite:
            self.refresh_all_views()
        NeonToast(self, "Добавлено в избранное" if is_favorite else "Убрано из избранного")

    def _launch_media_in_new_instance(self, file_path: str) -> bool:
        """Launch a separate KRAI PLAYER process only when the user explicitly chooses it."""
        if getattr(sys, "frozen", False):
            program = sys.executable
            arguments = ["--new-instance", file_path]
        else:
            program = sys.executable
            script = os.path.abspath(sys.argv[0])
            arguments = [script, "--new-instance", file_path]
        result = QProcess.startDetached(program, arguments)
        started = bool(result[0]) if isinstance(result, tuple) else bool(result)
        if not started:
            NeonToast(self, "Не удалось открыть отдельное окно KRAI PLAYER.", is_error=True)
        return started

    def _confirm_media_switch(self, item: dict, force_prompt: bool = False) -> str:
        """Return replace/new/cancel before changing the current playback session."""
        current_path = self.engine.current_path
        target_path = item.get("file_path", "")
        if not current_path or not target_path:
            return "replace"
        if os.path.normcase(os.path.abspath(current_path)) == os.path.normcase(os.path.abspath(target_path)):
            return "replace"

        current_info = getattr(self.engine, "current_media_info", {}) or {}
        current_type = current_info.get("media_type") or classify_file(current_path)
        target_type = item.get("media_type") or classify_file(target_path)
        is_cross_type = bool(current_type and target_type and current_type != target_type)
        if not force_prompt and not is_cross_type:
            return "replace"

        current_title = current_info.get("title") or os.path.basename(current_path)
        target_title = item.get("title") or os.path.basename(target_path)
        if current_type == "audio" and target_type == "video":
            replace_text = "Остановить музыку и открыть фильм"
            description = f"Сейчас играет музыка «{current_title}».\nОстановить её и открыть фильм «{target_title}»?"
        elif current_type == "video" and target_type == "audio":
            replace_text = "Закрыть фильм и включить музыку"
            description = f"Сейчас открыт фильм «{current_title}».\nЗакрыть его и включить «{target_title}»?"
        else:
            replace_text = "Заменить текущий файл"
            description = f"Сейчас воспроизводится «{current_title}».\nОткрыть «{target_title}» вместо него?"

        box = QMessageBox(self)
        box.setWindowTitle("Переключение воспроизведения")
        box.setText(description)
        replace_button = box.addButton(replace_text, QMessageBox.AcceptRole)
        new_button = box.addButton("Открыть в новом окне", QMessageBox.ActionRole)
        box.addButton("Отмена", QMessageBox.RejectRole)
        box.setDefaultButton(replace_button)
        box.exec()

        clicked = box.clickedButton()
        if clicked == replace_button:
            return "replace"
        if clicked == new_button:
            self._launch_media_in_new_instance(target_path)
            return "new"
        return "cancel"

    def play_media_item(
        self,
        item: dict,
        queue: list[dict] | None = None,
        ask_resume: bool = True,
        force_switch_prompt: bool = False,
    ):
        db_item = self.db.get_media_by_path(item["file_path"]) or item
        switch_choice = self._confirm_media_switch(db_item, force_prompt=force_switch_prompt)
        if switch_choice != "replace":
            return

        # Do not alter the current queue or save/stop anything until the user accepts.
        if self.engine.current_path:
            self._save_playback_progress()

        if queue is not None:
            self.play_queue = list(queue)
        else:
            # A standalone selection starts a fresh queue for its media type.
            # Never inherit an unrelated/stale queue from a previous playback session.
            self.play_queue = self.db.get_all_media(db_item.get("media_type"))
        self.queue_index = next(
            (i for i, queued in enumerate(self.play_queue)
             if queued.get("file_path") == db_item["file_path"]),
            -1
        )

        resume_key = "resume_video" if db_item.get("media_type") == "video" else "resume_audio"
        resume_default = self.db.get_setting("resume_playback", "1")
        resume_enabled = self.db.get_setting(resume_key, resume_default) == "1"
        resume_ms = max(0, int(db_item.get("last_position_ms", 0))) if resume_enabled else 0
        if resume_ms >= 5000 and ask_resume:
            resume_box = QMessageBox(self)
            resume_box.setWindowTitle("Продолжить воспроизведение")
            resume_box.setText(
                f"Продолжить «{db_item.get('title', os.path.basename(db_item['file_path']))}» "
                f"с места остановки ({format_ms(resume_ms)})?"
            )
            continue_button = resume_box.addButton("Продолжить", QMessageBox.AcceptRole)
            resume_box.addButton("С начала", QMessageBox.DestructiveRole)
            resume_box.setDefaultButton(continue_button)
            resume_box.exec()
            if resume_box.clickedButton() != continue_button:
                resume_ms = 0
                self.db.update_playback_progress(
                    db_item["file_path"], 0, int(db_item.get("duration_ms", 0))
                )

        target_is_video = db_item.get("media_type") == "video"
        if self._is_fullscreen and not target_is_video:
            self.exit_fullscreen()

        # Explicitly stop the old audio/video before loading the new source.
        if self.engine.current_path:
            self.engine.stop()

        self._last_saved_pos = 0
        if target_is_video:
            self.switch_page("video")
            self.engine.set_video_output(int(self.video_surface.winId()))
        else:
            self.switch_page("music")

        self.engine.load_and_play(db_item["file_path"], db_item, resume_ms=resume_ms)
        self.db.mark_played(db_item["file_path"])

    def resume_last_session(self):
        """Automatically continue the last interrupted item after app restart."""
        recent = self.db.get_recent_media(1)
        if not recent:
            return
        item = recent[0]
        if not os.path.isfile(item.get("file_path", "")):
            return
        resume_key = "resume_video" if item.get("media_type") == "video" else "resume_audio"
        resume_default = self.db.get_setting("resume_playback", "1")
        if self.db.get_setting(resume_key, resume_default) != "1":
            return
        if int(item.get("last_position_ms", 0)) < 5000:
            return
        self.play_media_item(item, ask_resume=True)

    def play_most_recent(self):
        rec = self.db.get_recent_media(1)
        if rec:
            self.play_media_item(rec[0])

    def play_all_music(self):
        tracks = [self.music_list.item(i).data(Qt.UserRole) for i in range(self.music_list.count())]
        if tracks:
            self.play_media_item(tracks[0], queue=tracks)

    def clear_play_queue(self):
        """Clear upcoming playback items without deleting library files or stopping the current track."""
        self.play_queue = []
        self.queue_index = -1
        NeonToast(self, "Очередь очищена. Текущий трек продолжает играть.")

    def _begin_music_fade(self, target_volume: int, duration_ms: int, callback=None):
        self._music_fade_timer.stop()
        self._music_fade_elapsed = 0
        self._music_fade_duration = max(40, int(duration_ms))
        self._music_fade_from = self.engine.get_volume()
        self._music_fade_to = max(0, min(150, int(target_volume)))
        self._music_fade_callback = callback
        self._music_fade_timer.start()

    def _step_music_fade(self):
        self._music_fade_elapsed += self._music_fade_timer.interval()
        progress = min(1.0, self._music_fade_elapsed / max(1, self._music_fade_duration))
        # Smoothstep avoids an abrupt, linear-sounding volume ramp.
        eased = progress * progress * (3.0 - 2.0 * progress)
        volume = round(self._music_fade_from + (self._music_fade_to - self._music_fade_from) * eased)
        self.engine.set_volume(volume)
        if progress >= 1.0:
            self._music_fade_timer.stop()
            callback = self._music_fade_callback
            self._music_fade_callback = None
            if callback:
                callback()

    def _transition_to_music_item(self, item: dict):
        self._music_transition_pending = True
        def switch_track():
            self._music_transition_pending = False
            self._music_fade_in_pending = True
            self.play_media_item(item, queue=self.play_queue)

        self._begin_music_fade(0, 700, switch_track)

    def play_next(self):
        if not self.play_queue or self._music_transition_pending:
            return
        if len(self.play_queue) == 1 and self.repeat_mode != "all":
            return
        if self.shuffle_enabled and len(self.play_queue) > 1:
            candidates = [i for i in range(len(self.play_queue)) if i != self.queue_index]
            next_index = random.choice(candidates)
        else:
            if self.queue_index + 1 >= len(self.play_queue) and self.repeat_mode != "all":
                return
            next_index = (self.queue_index + 1) % len(self.play_queue)
        item = self.play_queue[next_index]
        current_info = getattr(self.engine, "current_media_info", {}) or {}
        if current_info.get("media_type") == "audio" and item.get("media_type") == "audio":
            self.queue_index = next_index
            self._transition_to_music_item(item)
            return
        self.queue_index = next_index
        self.play_media_item(item, queue=self.play_queue)

    def play_previous(self):
        if not self.play_queue or self._music_transition_pending:
            return
        if len(self.play_queue) == 1 and self.repeat_mode != "all":
            return
        previous_index = (self.queue_index - 1) % len(self.play_queue)
        item = self.play_queue[previous_index]
        current_info = getattr(self.engine, "current_media_info", {}) or {}
        if current_info.get("media_type") == "audio" and item.get("media_type") == "audio":
            self.queue_index = previous_index
            self._transition_to_music_item(item)
            return
        self.queue_index = previous_index
        self.play_media_item(item, queue=self.play_queue)

    def on_engine_state_changed(self, state: str):
        self.play_pause_btn.setIcon(make_transport_icon("pause" if state == "playing" else "play", 28))
        if state == "ended":
            if self._music_transition_pending:
                return
            if self.repeat_mode == "one" and self.engine.current_path:
                self.engine.load_and_play(self.engine.current_path, self.engine.current_media_info, 0)
            elif self.repeat_mode == "all" or self.queue_index + 1 < len(self.play_queue):
                self.play_next()

    def format_time_display(self, cur_ms: int, dur_ms: int) -> str:
        if self._show_remaining_time and dur_ms > 0:
            return "-" + format_ms(max(0, dur_ms - cur_ms))
        return format_ms(cur_ms)

    def toggle_time_display(self):
        self._show_remaining_time = not self._show_remaining_time
        current = self.engine.get_position_ms()
        duration = self.engine.get_duration_ms()
        self.cur_time_lbl.setText(self.format_time_display(current, duration))
        if self._mini_player:
            self._mini_player.update_position(current, duration)

    def on_engine_position_changed(self, cur_ms: int, dur_ms: int):
        if not self._is_seeking and dur_ms > 0:
            self.seek_slider.setValue(int((cur_ms / dur_ms) * 1000))
        self.cur_time_lbl.setText(self.format_time_display(cur_ms, dur_ms))
        self.tot_time_lbl.setText(format_ms(dur_ms))
        if abs(cur_ms - self._last_saved_pos) >= 5000 and self.engine.current_path:
            self._save_playback_progress(cur_ms, dur_ms)
        info = getattr(self.engine, "current_media_info", {}) or {}
        if (
            info.get("media_type") == "audio"
            and dur_ms > 0
            and dur_ms - cur_ms <= 850
            and self.play_queue
            and not self._music_transition_pending
            and self.repeat_mode != "one"
            and (
                self.repeat_mode == "all"
                or (self.shuffle_enabled and len(self.play_queue) > 1)
                or self.queue_index + 1 < len(self.play_queue)
            )
        ):
            self.play_next()

    def _save_playback_progress(self, position_ms: int | None = None, duration_ms: int | None = None):
        """Persist the current audio/video position for crash recovery and normal exit."""
        if not getattr(self, "engine", None) or not self.engine.current_path:
            return
        if position_ms is None:
            position_ms = self.engine.get_position_ms()
        if duration_ms is None:
            duration_ms = self.engine.get_duration_ms()
        if duration_ms <= 0:
            return
        media_type = (getattr(self.engine, "current_media_info", {}) or {}).get("media_type")
        resume_key = "resume_video" if media_type == "video" else "resume_audio"
        resume_default = self.db.get_setting("resume_playback", "1")
        if self.db.get_setting(resume_key, resume_default) != "1":
            return
        position_ms = max(0, int(position_ms))
        self.db.update_playback_progress(self.engine.current_path, position_ms, int(duration_ms))
        self._last_saved_pos = position_ms

    def _highlight_playing_audio_items(self):
        current_path = os.path.normcase(os.path.normpath(getattr(self.engine, "current_path", "") or ""))
        current_info = getattr(self.engine, "current_media_info", {}) or {}
        is_audio = current_info.get("media_type") == "audio" and bool(current_path)

        for widget in (getattr(self, "music_list", None), getattr(self, "playlist_tracks_list", None)):
            if widget is None:
                continue
            for index in range(widget.count()):
                row = widget.item(index)
                track = row.data(Qt.UserRole) or {}
                track_path = os.path.normcase(os.path.normpath(track.get("file_path", "") or ""))
                active = is_audio and track_path == current_path
                if active:
                    row.setBackground(QColor("#465568"))
                    row.setForeground(QColor("#FFFFFF"))
                    font = row.font()
                    font.setBold(True)
                    row.setFont(font)
                else:
                    row.setBackground(QColor(0, 0, 0, 0))
                    row.setForeground(QColor("#D7DEE8"))
                    font = row.font()
                    font.setBold(False)
                    row.setFont(font)

    def on_engine_media_loaded(self, info: dict):
        self._highlight_playing_audio_items()
        self.now_title_lbl.setText(info.get("title", "Без названия"))
        self.now_sub_lbl.setText(info.get("artist", ""))
        self.video_meta_lbl.setText(f"🎬 {info.get('title', '')} {info.get('resolution', '')}")
        self.music_title_lbl.setText(info.get("title", ""))
        self.music_artist_lbl.setText(info.get("artist", ""))
        if info.get("media_type") == "audio" and self._music_fade_in_pending:
            self._music_fade_in_pending = False
            self.engine.set_volume(0)
            self._begin_music_fade(self.vol_slider.value(), 900)

    def on_seek_released(self):
        self._is_seeking = False
        dur = self.engine.get_duration_ms()
        if dur > 0:
            self.engine.seek_ms(int((self.seek_slider.value() / 1000.0) * dur))

    def on_volume_changed(self, val: int):
        self.engine.set_volume(val)
        self.vol_lbl.setText(f"{val}%")
        self.db.set_setting("volume", str(val))

    def toggle_mute(self):
        m = not self.engine.is_muted()
        self.engine.set_mute(m)
        self.mute_btn.setText("◖×" if m else "◖))")

    def toggle_shuffle(self):
        self.shuffle_enabled = not self.shuffle_enabled
        self.db.set_setting("shuffle", "1" if self.shuffle_enabled else "0")

    def _update_repeat_button(self):
        """Keep repeat control compact; communicate its mode through a premium state."""
        labels = {
            "off": ("↻", "Повтор выключен"),
            "all": ("↻", "Повтор всего плейлиста"),
            "one": ("↻¹", "Повтор текущего трека"),
        }
        glyph, tooltip = labels.get(self.repeat_mode, labels["off"])
        self.repeat_btn.setText(glyph)
        self.repeat_btn.setToolTip(tooltip)
        self.repeat_btn.setChecked(self.repeat_mode != "off")
        self.repeat_btn.setProperty("repeatMode", self.repeat_mode)
        style = self.repeat_btn.style()
        style.unpolish(self.repeat_btn)
        style.polish(self.repeat_btn)
        self.repeat_btn.update()

    def cycle_repeat_mode(self):
        order = ["off", "all", "one"]
        current = self.repeat_mode if self.repeat_mode in order else "off"
        self.repeat_mode = order[(order.index(current) + 1) % 3]
        self.db.set_setting("repeat_mode", self.repeat_mode)
        self._update_repeat_button()

    def on_tracks_updated(self, audio_tracks: list, sub_tracks: list):
        # VLC track lists can refresh more than once after opening a file.
        # Keep the actual active track selected and never send transient combo
        # changes back to VLC while rebuilding the controls.
        current_audio = self.engine.get_current_audio_track()
        current_subtitle = self.engine.get_current_subtitle_track()

        self.audio_track_combo.blockSignals(True)
        self.audio_track_combo.clear()
        for tid, name in audio_tracks:
            self.audio_track_combo.addItem(name, tid)
        audio_index = self.audio_track_combo.findData(current_audio)
        if audio_index >= 0:
            self.audio_track_combo.setCurrentIndex(audio_index)
        self.audio_track_combo.blockSignals(False)

        self.sub_track_combo.blockSignals(True)
        self.sub_track_combo.clear()
        for tid, name in sub_tracks:
            self.sub_track_combo.addItem(name, tid)
        subtitle_index = self.sub_track_combo.findData(current_subtitle)
        if subtitle_index >= 0:
            self.sub_track_combo.setCurrentIndex(subtitle_index)
        self.sub_track_combo.blockSignals(False)

    def dialog_load_subtitle(self):
        path, _ = QFileDialog.getOpenFileName(self, "Субтитры", "", "Субтитры (*.srt *.ass *.ssa *.sub *.vtt)")
        if path and self.engine.add_subtitle_file(path):
            NeonToast(self, f"Субтитры подключены: {os.path.basename(path)}")

    def mark_ab_loop_start(self):
        start_ms = self.engine.set_ab_loop_start()
        NeonToast(self, f"Начало фрагмента A: {format_ms(start_ms)}")

    def mark_ab_loop_end(self):
        if self.engine.set_ab_loop_end():
            NeonToast(self, f"Повтор фрагмента A–B включён · {format_ms(self.engine._ab_loop_start_ms)} — {format_ms(self.engine._ab_loop_end_ms)}")
        else:
            NeonToast(self, "Сначала отметьте A, затем B правее по времени", is_error=True)

    def clear_ab_loop(self):
        self.engine.clear_ab_loop()
        NeonToast(self, "Повтор фрагмента A–B отключён")

    def save_video_snapshot(self):
        if not self.engine.current_path:
            NeonToast(self, "Сначала откройте видео", is_error=True)
            return
        default_name = os.path.splitext(os.path.basename(self.engine.current_path))[0] + "_snapshot.png"
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить кадр", default_name, "PNG (*.png);;JPEG (*.jpg *.jpeg)")
        if path:
            if self.engine.take_snapshot(path):
                NeonToast(self, f"Кадр сохранён: {os.path.basename(path)}")
            else:
                NeonToast(self, "Не удалось сделать снимок кадра", is_error=True)

    def reset_video_picture(self):
        self.engine.reset_video_adjustments()
        for slider in self.video_adjustment_sliders.values():
            slider.blockSignals(True)
            slider.setValue(100)
            slider.blockSignals(False)
        self.aspect_combo.setCurrentIndex(0)
        self.zoom_combo.setCurrentIndex(0)

    def show_video_context_menu(self, global_position):
        """Единое контекстное меню для оконного и полноэкранного видео."""
        menu_parent = self._fullscreen_video_window if self._is_fullscreen else self
        menu = QMenu(menu_parent)
        play_action = menu.addAction("Пауза / Продолжить")
        menu.addSeparator()

        audio_menu = menu.addMenu("Аудиодорожка")
        audio_menu.setEnabled(self.audio_track_combo.count() > 0)
        for index in range(self.audio_track_combo.count()):
            action = audio_menu.addAction(self.audio_track_combo.itemText(index))
            action.setCheckable(True)
            action.setChecked(index == self.audio_track_combo.currentIndex())
            action.setData(self.audio_track_combo.itemData(index))

        subtitle_menu = menu.addMenu("Субтитры")
        subtitle_menu.setEnabled(True)
        for index in range(self.sub_track_combo.count()):
            action = subtitle_menu.addAction(self.sub_track_combo.itemText(index))
            action.setCheckable(True)
            action.setChecked(index == self.sub_track_combo.currentIndex())
            action.setData(self.sub_track_combo.itemData(index))
        subtitle_menu.addSeparator()
        subtitle_off_action = subtitle_menu.addAction("Отключить субтитры")
        subtitle_off_action.setCheckable(True)
        subtitle_off_action.setChecked(self.engine.get_current_subtitle_track() == -1)
        load_subtitle_action = menu.addAction("Загрузить внешний файл SRT/ASS…")

        aspect_menu = menu.addMenu("Соотношение сторон")
        aspect_actions = []
        for index in range(self.aspect_combo.count()):
            action = aspect_menu.addAction(self.aspect_combo.itemText(index))
            action.setCheckable(True)
            action.setChecked(index == self.aspect_combo.currentIndex())
            aspect_actions.append(action)

        scale_menu = menu.addMenu("Масштаб видео")
        scale_actions = []
        for index in range(self.zoom_combo.count()):
            action = scale_menu.addAction(self.zoom_combo.itemText(index))
            action.setCheckable(True)
            action.setChecked(index == self.zoom_combo.currentIndex())
            scale_actions.append(action)

        speed_menu = menu.addMenu("Скорость воспроизведения")
        speed_actions = []
        for index in range(self.rate_combo.count()):
            action = speed_menu.addAction(self.rate_combo.itemText(index))
            action.setCheckable(True)
            action.setChecked(index == self.rate_combo.currentIndex())
            speed_actions.append(action)

        menu.addSeparator()
        forward_action = menu.addAction("Перемотать вперёд 10 секунд")
        back_action = menu.addAction("Перемотать назад 10 секунд")
        frame_action = menu.addAction("Следующий кадр")
        menu.addSeparator()
        snapshot_action = menu.addAction("Сохранить снимок кадра…")
        reset_picture_action = menu.addAction("Сбросить настройки изображения")
        menu.addSeparator()
        ab_start_action = menu.addAction("Повтор A–B: отметить начало")
        ab_end_action = menu.addAction("Повтор A–B: отметить конец")
        ab_clear_action = menu.addAction("Повтор A–B: отключить")
        menu.addSeparator()
        subtitle_plus = menu.addAction("Субтитры: задержка +50 мс")
        subtitle_minus = menu.addAction("Субтитры: задержка −50 мс")
        audio_plus = menu.addAction("Аудио: задержка +50 мс")
        audio_minus = menu.addAction("Аудио: задержка −50 мс")
        menu.addSeparator()
        fullscreen_action = menu.addAction("Выйти из полного экрана" if self._is_fullscreen else "Полный экран")
        chosen = menu.exec(global_position)

        if chosen == play_action:
            self.engine.toggle_play_pause()
        elif chosen in audio_menu.actions():
            self.audio_track_combo.setCurrentIndex(audio_menu.actions().index(chosen))
        elif chosen == subtitle_off_action:
            self.engine.set_subtitle_track(-1)
            subtitle_index = self.sub_track_combo.findData(-1)
            if subtitle_index >= 0:
                self.sub_track_combo.setCurrentIndex(subtitle_index)
        elif chosen in subtitle_menu.actions():
            self.sub_track_combo.setCurrentIndex(subtitle_menu.actions().index(chosen))
        elif chosen == load_subtitle_action:
            self.dialog_load_subtitle()
        elif chosen in aspect_actions:
            self.aspect_combo.setCurrentIndex(aspect_actions.index(chosen))
        elif chosen in scale_actions:
            self.zoom_combo.setCurrentIndex(scale_actions.index(chosen))
        elif chosen in speed_actions:
            self.rate_combo.setCurrentIndex(speed_actions.index(chosen))
        elif chosen == forward_action:
            self.engine.seek_relative_ms(10000)
        elif chosen == back_action:
            self.engine.seek_relative_ms(-10000)
        elif chosen == frame_action:
            self.engine.step_frame()
        elif chosen == snapshot_action:
            self.save_video_snapshot()
        elif chosen == reset_picture_action:
            self.reset_video_picture()
        elif chosen == ab_start_action:
            self.mark_ab_loop_start()
        elif chosen == ab_end_action:
            self.mark_ab_loop_end()
        elif chosen == ab_clear_action:
            self.clear_ab_loop()
        elif chosen == subtitle_plus:
            self.engine.adjust_subtitle_delay(50000)
        elif chosen == subtitle_minus:
            self.engine.adjust_subtitle_delay(-50000)
        elif chosen == audio_plus:
            self.engine.adjust_audio_delay(50000)
        elif chosen == audio_minus:
            self.engine.adjust_audio_delay(-50000)
        elif chosen == fullscreen_action:
            self.toggle_fullscreen()

    def _has_loaded_video(self) -> bool:
        """True only while the engine holds an existing video item, not audio or an empty surface."""
        if not self.engine or not self.engine.player:
            return False
        media_info = self.engine.current_media_info or {}
        if str(media_info.get("media_type", "")).lower() != "video":
            return False
        media_path = self.engine.current_path
        return bool(media_path and os.path.isfile(media_path))

    def toggle_fullscreen(self):
        """Expand the existing LibVLC surface without changing its native HWND.

        Reusing the same native video window avoids the fragile detach/reattach
        sequence that can leave LibVLC rendering into a hidden or stale HWND.
        """
        if self._is_fullscreen:
            self.exit_fullscreen()
            return
        if not self._has_loaded_video():
            return

        self.switch_page("video")
        self._fullscreen_was_maximized = self.isMaximized()
        self._fullscreen_was_visible = self.isVisible()
        self._fullscreen_saved_splitter_sizes = self.video_splitter.sizes()
        self._fullscreen_saved_surface_style = self.video_surface.styleSheet()
        self._fullscreen_saved_right_margins = self._right_col_layout.contentsMargins()
        self._fullscreen_saved_right_spacing = self._right_col_layout.spacing()
        self._fullscreen_saved_video_margins = self._video_page_layout.contentsMargins()
        self._fullscreen_saved_video_spacing = self._video_page_layout.spacing()
        self._is_fullscreen = True

        # Keep the original VideoSurface and its HWND alive. Only remove the
        # surrounding application chrome and let the existing surface fill the
        # monitor, so LibVLC never has to switch drawable windows.
        self.sidebar.hide()
        self.top_bar_widget.hide()
        self.transport_bar.hide()
        self._video_controls_container.hide()
        self._right_col_layout.setContentsMargins(0, 0, 0, 0)
        self._right_col_layout.setSpacing(0)
        self._video_page_layout.setContentsMargins(0, 0, 0, 0)
        self._video_page_layout.setSpacing(0)
        self.video_splitter.setCollapsible(1, True)
        self.video_surface.setStyleSheet("background-color: #000000; border: none; border-radius: 0;")

        self._fullscreen_controls._hide_timer.stop()
        self._fullscreen_controls._fade.stop()
        self._fullscreen_controls._fade_target = 0.0
        self._fullscreen_controls._opacity.setOpacity(0.0)
        self._fullscreen_controls.hide()
        self._fullscreen_cursor_timer.start()
        self.showFullScreen()
        self.raise_()
        self.activateWindow()
        QTimer.singleShot(0, self._apply_video_fullscreen_layout)
        QTimer.singleShot(120, self._apply_video_fullscreen_layout)
        self.video_surface.setFocus(Qt.OtherFocusReason)

    def _poll_fullscreen_cursor(self):
        """Reveal the floating control strip when the cursor approaches the lower video edge."""
        if not self._is_fullscreen or not self.video_surface.isVisible():
            return
        local = self.video_surface.mapFromGlobal(QCursor.pos())
        if not self.video_surface.rect().contains(local):
            return
        reveal_band = max(125, self._fullscreen_controls.height + 35)
        if local.y() >= self.video_surface.height() - reveal_band:
            self._fullscreen_controls.show_animated()

    def _apply_video_fullscreen_layout(self):
        if not self._is_fullscreen:
            return
        self._right_col_layout.activate()
        self.pages.updateGeometry()
        self._video_page_layout.activate()
        self.video_splitter.setSizes([max(1, self.video_splitter.height()), 0])
        self.video_surface.updateGeometry()
        self.video_surface.ensurePolished()
        self._fullscreen_controls.place_at_bottom()

    def _on_video_surface_resized(self):
        """Refresh LibVLC's drawable after the existing native surface resizes."""
        if not hasattr(self, "video_surface") or not self.video_surface.isVisible():
            return
        if not self.engine or not self.engine.player or not self.engine.current_path:
            return
        win_id = int(self.video_surface.winId())
        if win_id and self.video_surface.width() > 0 and self.video_surface.height() > 0:
            self.engine.set_video_output(win_id)

    def exit_fullscreen(self):
        if not self._is_fullscreen:
            return
        self._is_fullscreen = False
        self._fullscreen_cursor_timer.stop()
        self._fullscreen_controls._hide_timer.stop()
        self._fullscreen_controls._fade.stop()
        self._fullscreen_controls._fade_target = 0.0
        self._fullscreen_controls._opacity.setOpacity(0.0)
        self._fullscreen_controls.hide()

        if getattr(self, "_fullscreen_was_visible", True):
            if getattr(self, "_fullscreen_was_maximized", False):
                self.showMaximized()
            else:
                self.showNormal()
            self.raise_()
            self.activateWindow()
            self.switch_page("video")

        self.sidebar.show()
        self.top_bar_widget.show()
        self.transport_bar.show()
        self._video_controls_container.show()
        self._right_col_layout.setContentsMargins(self._fullscreen_saved_right_margins)
        self._right_col_layout.setSpacing(self._fullscreen_saved_right_spacing)
        self._video_page_layout.setContentsMargins(self._fullscreen_saved_video_margins)
        self._video_page_layout.setSpacing(self._fullscreen_saved_video_spacing)
        self.video_surface.setStyleSheet(self._fullscreen_saved_surface_style)
        self.video_splitter.setCollapsible(1, False)
        QTimer.singleShot(0, self._restore_video_layout)
        QTimer.singleShot(120, self._restore_video_layout)
        self.video_surface.setFocus(Qt.OtherFocusReason)

    def _restore_video_layout(self):
        if self._is_fullscreen:
            return
        self._video_page_layout.activate()
        sizes = getattr(self, "_fullscreen_saved_splitter_sizes", None)
        if sizes and len(sizes) == 2:
            self.video_splitter.setSizes(sizes)
        self.video_surface.updateGeometry()

    def _get_custom_eq_presets(self):
        try:
            presets = json.loads(self.db.get_setting("eq_custom_presets", "{}"))
            return presets if isinstance(presets, dict) else {}
        except (TypeError, ValueError):
            return {}

    def save_eq_preset(self):
        name, accepted = QInputDialog.getText(self, "Сохранить эквалайзер", "Название пресета:")
        name = name.strip()
        if not accepted or not name:
            return
        if name in EQ_PRESETS:
            NeonToast(self, "Это название зарезервировано для встроенного пресета", is_error=True)
            return
        presets = self._get_custom_eq_presets()
        presets[name] = {
            "preamp": float(self.db.get_setting("eq_preamp", "0.0")),
            "bands": [slider.value() / 10.0 for slider in self.eq_sliders],
        }
        self.db.set_setting("eq_custom_presets", json.dumps(presets, ensure_ascii=False))
        if self.eq_preset_combo.findText(name) < 0:
            self.eq_preset_combo.addItem(name)
        self.eq_preset_combo.setCurrentText(name)
        NeonToast(self, f"Пресет «{name}» сохранён")

    def on_eq_preset_changed(self, preset_name: str):
        custom = self._get_custom_eq_presets()
        if preset_name in EQ_PRESETS:
            preamp, bands = EQ_PRESETS[preset_name]
        elif preset_name in custom:
            preset = custom[preset_name]
            preamp = float(preset.get("preamp", 0.0))
            bands = preset.get("bands", [0.0] * 10)
        else:
            return
        bands = (list(bands) + [0.0] * 10)[:10]
        for i, val in enumerate(bands):
            self.eq_sliders[i].blockSignals(True)
            self.eq_sliders[i].setValue(int(max(-15.0, min(15.0, float(val))) * 10))
            self.eq_sliders[i].blockSignals(False)
        self.engine.set_equalizer(preamp, bands)
        self.eq_preamp_slider.blockSignals(True)
        self.eq_preamp_slider.setValue(int(preamp * 10))
        self.eq_preamp_slider.blockSignals(False)
        self.db.set_setting("eq_preset", preset_name)
        self.db.set_setting("eq_preamp", str(preamp))
        self.db.set_setting("eq_bands", json.dumps(bands))

    def on_eq_preamp_moved(self, value: int):
        preamp = value / 10.0
        bands = [sl.value() / 10.0 for sl in self.eq_sliders]
        self.engine.set_equalizer(preamp, bands)
        self.db.set_setting("eq_preamp", str(preamp))
        self.db.set_setting("eq_preset", "Custom")
        self.db.set_setting("eq_bands", json.dumps(bands))

    def on_eq_slider_moved(self, band_idx: int, db_val: float):
        bands = [sl.value() / 10.0 for sl in self.eq_sliders]
        preamp = self.eq_preamp_slider.value() / 10.0
        self.engine.set_equalizer(preamp, bands)
        self.db.set_setting("eq_preset", "Custom")
        self.db.set_setting("eq_preamp", str(preamp))
        self.db.set_setting("eq_bands", json.dumps(bands))

    def dialog_open_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Открыть медиафайлы", "", "Медиафайлы (*.*)")
        if files:
            self.open_external_paths(files)

    def handle_external_open_request(self, paths: list[str]):
        """Route files opened from Explorer to the existing player instead of spawning a duplicate."""
        valid_paths = [os.path.abspath(p) for p in paths if os.path.isfile(p) and classify_file(p)]
        if not valid_paths:
            return

        # Keep a true fullscreen video fullscreen; otherwise bring the existing player forward.
        if not self._is_fullscreen:
            self.showNormal()
        self.raise_()
        self.activateWindow()
        self.open_external_paths(valid_paths, force_switch_prompt=True)

    def open_external_paths(self, paths: list[str], force_switch_prompt: bool = False):
        added = []
        for p in paths:
            if os.path.isfile(p) and classify_file(p):
                meta = extract_metadata(p)
                self.db.upsert_media(meta)
                added.append(self.db.get_media_by_path(p) or meta)
            elif os.path.isdir(p):
                self.db.add_watched_folder(p)
                self.start_folder_scan([p])
        self.refresh_all_views()
        if added:
            self.play_media_item(
                added[0], queue=added, force_switch_prompt=force_switch_prompt
            )

    def dialog_add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Выберите папку медиатеки")
        if folder:
            self.db.add_watched_folder(folder)
            self.start_folder_scan([folder])

    def rescan_all_folders(self):
        self.db.prune_missing_files()
        folders = self.db.get_watched_folders()
        if folders:
            self.start_folder_scan(folders)

    def start_folder_scan(self, folders: list[str]):
        if self.scanner and self.scanner.isRunning():
            return
        self.scanner = LibraryScannerWorker(folders, self)
        self.scanner.item_scanned.connect(self.db.upsert_media)
        self.scanner.finished_scan.connect(
            lambda cnt: (self.refresh_all_views(), NeonToast(self, f"Сканирование завершено: {cnt} файлов"))
        )
        self.scanner.start()

    def dialog_create_playlist(self):
        name, ok = QInputDialog.getText(self, "Новый плейлист", "Название:")
        if ok and name.strip():
            self.db.create_playlist(name.strip())
            self.refresh_all_views()

    def delete_selected_playlist(self):
        cur = self.playlists_list.currentItem()
        if cur:
            self.db.delete_playlist(cur.data(Qt.UserRole)["id"])
            self.playlist_tracks_list.clear()
            self.refresh_all_views()

    def on_playlist_selected(self, current: QListWidgetItem | None):
        if not current:
            return
        pl = current.data(Qt.UserRole)
        self.pl_title_lbl.setText(f"Плейлист: {pl['name']}")
        self.playlist_tracks_list.clear()
        for item in self.db.get_playlist_items(pl["id"]):
            li = QListWidgetItem(f"{item['title']}  —  {item['artist']}")
            cover = item.get("poster_path", "")
            if cover and os.path.isfile(cover):
                li.setIcon(QIcon(QPixmap(cover).scaled(52, 52, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)))
            li.setSizeHint(QSize(0, 66))
            li.setData(Qt.UserRole, item)
            self.playlist_tracks_list.addItem(li)
        self._highlight_playing_audio_items()

    def on_playlist_track_double_clicked(self, item: QListWidgetItem):
        if item.data(Qt.UserRole):
            self.play_media_item(item.data(Qt.UserRole))

    def on_music_item_double_clicked(self, item: QListWidgetItem):
        if item.data(Qt.UserRole):
            tracks = [self.music_list.item(i).data(Qt.UserRole) for i in range(self.music_list.count())]
            self.play_media_item(item.data(Qt.UserRole), queue=tracks)

    def dialog_add_item_to_playlist(self, item: dict):
        pls = self.db.get_playlists()
        if not pls:
            name, ok = QInputDialog.getText(self, "Создать плейлист", "Введите название:")
            if not ok or not name.strip():
                return
            pl_id = self.db.create_playlist(name.strip())
        else:
            chosen, ok = QInputDialog.getItem(self, "Плейлист", "Выберите плейлист:", [p["name"] for p in pls], 0, False)
            if not ok:
                return
            pl_id = next(p["id"] for p in pls if p["name"] == chosen)
        self.db.add_to_playlist(pl_id, item["id"])
        self.refresh_all_views()
        NeonToast(self, f"Добавлено в плейлист: {item['title']}")

    def dialog_change_item_cover(self, item: dict):
        img, _ = QFileDialog.getOpenFileName(self, "Обложка", "", "Изображения (*.png *.jpg *.jpeg *.webp)")
        if img:
            self.db.update_poster(item["id"], img)
            self.refresh_all_views()
            NeonToast(self, "Обложка обновлена")

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        paths = [u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()]
        if paths:
            self.open_external_paths(paths)

    def closeEvent(self, event):
        self._closing = True
        if getattr(self, "_fullscreen_video_window", None) is not None:
            self._fullscreen_video_window.hide()
            self._fullscreen_video_window.close()
        self._progress_save_timer.stop()
        self._save_playback_progress()
        if self._mini_player:
            self._mini_player.close()
        self.engine.release()
        super().closeEvent(event)
