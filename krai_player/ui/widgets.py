import os
from PySide6.QtCore import Qt, Signal, QTimer, QRectF
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QPixmap, QFont, QBrush, QPen, QPainterPath
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGraphicsDropShadowEffect, QSplashScreen
)


def apply_neon_glow(widget: QWidget, color: str = "#C7D0DC", blur: int = 24):
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setColor(QColor(color))
    effect.setOffset(0, 0)
    widget.setGraphicsEffect(effect)


def format_ms(ms: int) -> str:
    if ms <= 0:
        return "00:00"
    total_sec = ms // 1000
    h = total_sec // 3600
    m = (total_sec % 3600) // 60
    s = total_sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"


class NeonVisualizerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.bars = [0.06] * 32
        self.mode = "bars"
        self.accent_color = "#C7D0DC"
        self.setMinimumHeight(90)

    def set_accent_color(self, color: str):
        self.accent_color = color or "#C7D0DC"
        self.update()

    def set_mode(self, mode: str):
        self.mode = mode if mode in ("bars", "mirror", "wave") else "bars"
        self.update()

    def update_bars(self, values: list[float]):
        self.bars = values
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        n = len(self.bars)
        if n == 0:
            return
        if self.mode == "wave":
            path = QPainterPath()
            for i, value in enumerate(self.bars):
                x = 8 + (w - 16) * i / max(1, n - 1)
                y = h / 2 - (value - 0.5) * h * 0.78
                if i == 0:
                    path.moveTo(x, y)
                else:
                    path.lineTo(x, y)
            glow = QColor(self.accent_color)
            glow.setAlpha(70)
            painter.setPen(QPen(glow, 7))
            painter.drawPath(path)
            painter.setPen(QPen(QColor(self.accent_color), 2.4))
            painter.drawPath(path)
            return
        gap = 4
        bar_w = max(3.0, (w - gap * (n + 1)) / n)
        for i, val in enumerate(self.bars):
            bh = max(4.0, val * (h / 2 - 7 if self.mode == "mirror" else h - 12))
            x = gap + i * (bar_w + gap)
            grad = QLinearGradient(x, h, x, 0)
            accent = QColor(self.accent_color)
            deep = accent.darker(155)
            bright = accent.lighter(145)
            grad.setColorAt(0.0, deep)
            grad.setColorAt(0.58, accent)
            grad.setColorAt(1.0, bright)
            painter.setBrush(QBrush(grad))
            painter.setPen(Qt.NoPen)
            if self.mode == "mirror":
                center = h / 2
                painter.drawRoundedRect(QRectF(x, center - bh, bar_w, bh - 1), 2, 2)
                painter.drawRoundedRect(QRectF(x, center + 1, bar_w, bh - 1), 2, 2)
            else:
                painter.drawRoundedRect(QRectF(x, h - bh - 4, bar_w, bh), 3, 3)


class MediaPosterCard(QFrame):
    play_requested = Signal(dict)
    add_playlist_requested = Signal(dict)
    change_cover_requested = Signal(dict)
    favorite_requested = Signal(dict, bool)

    def __init__(self, item: dict, parent=None):
        super().__init__(parent)
        self.item = item
        self.setFixedSize(215, 295)
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 rgba(48,60,76,248), stop:0.55 rgba(29,40,54,250), stop:1 rgba(19,28,40,250));
                border: 1px solid rgba(221,232,245,0.20);
                border-top: 1px solid rgba(255,255,255,0.30);
                border-radius: 17px;
            }
            QFrame:hover { border: 1px solid rgba(220,232,246,0.68); }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        self.cover_lbl = QLabel()
        self.cover_lbl.setFixedSize(193, 185)
        self.cover_lbl.setAlignment(Qt.AlignCenter)
        self._load_poster()
        layout.addWidget(self.cover_lbl)

        title_lbl = QLabel(item.get("title", "Без названия"))
        title_lbl.setStyleSheet("font-weight: 700; font-size: 13px; color: #FFFFFF; border: none;")
        layout.addWidget(title_lbl)

        sub_text = item.get("resolution") if item.get("media_type") == "video" else item.get("artist", "")
        meta_lbl = QLabel(f"{sub_text or item.get('codec', 'MEDIA')}  •  {format_ms(item.get('duration_ms', 0))}")
        meta_lbl.setStyleSheet("font-size: 11px; color: #C5CEDA; border: none;")
        layout.addWidget(meta_lbl)

        btn_row = QHBoxLayout()
        play_btn = QPushButton("▶ Играть")
        play_btn.setProperty("class", "NeonPrimary")
        play_btn.clicked.connect(lambda: self.play_requested.emit(self.item))
        btn_row.addWidget(play_btn, 1)

        pl_btn = QPushButton("+")
        pl_btn.setProperty("class", "NeonSecondary")
        pl_btn.setToolTip("Добавить в плейлист")
        pl_btn.clicked.connect(lambda: self.add_playlist_requested.emit(self.item))
        btn_row.addWidget(pl_btn)

        self.favorite_button = QPushButton("★" if item.get("is_favorite", 0) else "☆")
        self.favorite_button.setProperty("class", "NeonSecondary")
        self.favorite_button.setToolTip("Убрать из избранного" if item.get("is_favorite", 0) else "Добавить в избранное")
        self.favorite_button.clicked.connect(self.toggle_favorite)
        btn_row.addWidget(self.favorite_button)

        cov_btn = QPushButton("🖼")
        cov_btn.setProperty("class", "NeonSecondary")
        cov_btn.clicked.connect(lambda: self.change_cover_requested.emit(self.item))
        btn_row.addWidget(cov_btn)
        layout.addLayout(btn_row)

    def toggle_favorite(self):
        is_favorite = not bool(self.item.get("is_favorite", 0))
        self.item["is_favorite"] = 1 if is_favorite else 0
        self.favorite_button.setText("★" if is_favorite else "☆")
        self.favorite_button.setToolTip("Убрать из избранного" if is_favorite else "Добавить в избранное")
        self.favorite_requested.emit(self.item, is_favorite)

    def _load_poster(self):
        p = self.item.get("poster_path", "")
        if p and os.path.exists(p):
            pm = QPixmap(p).scaled(193, 185, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            self.cover_lbl.setPixmap(pm)
        else:
            badge = "🎬 ВИДЕО" if self.item.get("media_type") == "video" else "🎵 АУДИО"
            self.cover_lbl.setText(f"KRAI\\n{badge}")
            self.cover_lbl.setStyleSheet("""
                border-radius: 10px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #263547, stop:1 #111C2A);
                color: #E5EDF6; font-size: 18px; font-weight: 800; border: none;
            """)


class NeonToast(QFrame):
    def __init__(self, parent: QWidget, text: str, is_error: bool = False):
        super().__init__(parent)
        border_col = "#E16B78" if is_error else "#C7D0DC"
        self.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(35, 30, 45, 248);
                border: 1px solid {border_col};
                border-radius: 12px;
                padding: 10px 16px;
            }}
            QLabel {{ color: #FFFFFF; font-weight: 600; font-size: 13px; border: none; }}
        """)
        lay = QHBoxLayout(self)
        lay.addWidget(QLabel(f"{'⚠' if is_error else '✦'}  {text}"))
        self.adjustSize()
        self.move(max(20, parent.width() - self.width() - 28), max(20, parent.height() - self.height() - 110))
        self.show()
        QTimer.singleShot(3600, self.deleteLater)


class KraiSplashScreen(QSplashScreen):
    def __init__(self, logo_path: str):
        pm = QPixmap(560, 320)
        pm.fill(QColor("#090D14"))
        painter = QPainter(pm)
        painter.setRenderHint(QPainter.Antialiasing)
        grad = QLinearGradient(0, 0, 560, 320)
        grad.setColorAt(0.0, QColor("#101A27"))
        grad.setColorAt(0.5, QColor("#263547"))
        grad.setColorAt(1.0, QColor("#090D14"))
        painter.fillRect(0, 0, 560, 320, grad)
        painter.setPen(QPen(QColor("#C7D0DC"), 2))
        painter.drawRoundedRect(4, 4, 552, 312, 18, 18)
        if os.path.exists(logo_path):
            painter.drawPixmap(222, 36, QPixmap(logo_path).scaled(116, 116, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        painter.setPen(QColor("#F4F7FB"))
        painter.setFont(QFont("Segoe UI", 28, QFont.Black))
        painter.drawText(QRectF(0, 165, 560, 44), Qt.AlignCenter, "KRAI PLAYER")
        painter.setPen(QColor("#C7D0DC"))
        painter.setFont(QFont("Segoe UI", 11, QFont.DemiBold))
        painter.drawText(QRectF(0, 212, 560, 28), Qt.AlignCenter, "PREMIUM GLASS EDITION  •  WINDOWS x64")
        painter.end()
        super().__init__(pm)
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
