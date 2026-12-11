import os
from PySide6.QtCore import Qt, Signal, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QPixmap, QFont, QBrush, QPen, QPainterPath, QPolygonF
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGraphicsDropShadowEffect, QSplashScreen
)


def apply_neon_glow(widget: QWidget, color: str = "#C7D2DC", blur: int = 24):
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


class PremiumIconButton(QPushButton):
    """Minimal vector transport glyphs painted over the translucent metallic button."""

    def __init__(self, icon_name: str, parent=None):
        super().__init__("", parent)
        self.icon_name = icon_name
        self.setCursor(Qt.PointingHandCursor)

    def set_icon_name(self, icon_name: str):
        if self.icon_name != icon_name:
            self.icon_name = icon_name
            self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        cx, cy = self.rect().center().x(), self.rect().center().y()
        scale = max(7.0, min(self.width(), self.height()) * 0.255)
        color = QColor("#F3F7FA" if self.isEnabled() else "#7D8994")
        pen = QPen(color, max(1.6, scale * 0.105), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(color)

        def triangle(points):
            painter.setPen(Qt.NoPen)
            painter.setBrush(color)
            painter.drawPolygon(QPolygonF(points))
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)

        if self.icon_name == "play":
            triangle([
                QPointF(cx - scale * 0.48, cy - scale * 0.78),
                QPointF(cx - scale * 0.48, cy + scale * 0.78),
                QPointF(cx + scale * 0.82, cy),
            ])
        elif self.icon_name == "pause":
            bar_w = scale * 0.34
            painter.setPen(Qt.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(QRectF(cx - scale * 0.62, cy - scale * 0.78, bar_w, scale * 1.56), 2.0, 2.0)
            painter.drawRoundedRect(QRectF(cx + scale * 0.27, cy - scale * 0.78, bar_w, scale * 1.56), 2.0, 2.0)
        elif self.icon_name in ("previous", "next"):
            direction = -1 if self.icon_name == "previous" else 1
            base_x = cx + direction * scale * 0.78
            painter.drawLine(QPointF(base_x, cy - scale * 0.82), QPointF(base_x, cy + scale * 0.82))
            if direction < 0:
                triangle([
                    QPointF(cx + scale * 0.40, cy - scale * 0.77),
                    QPointF(cx + scale * 0.40, cy + scale * 0.77),
                    QPointF(cx - scale * 0.68, cy),
                ])
            else:
                triangle([
                    QPointF(cx - scale * 0.40, cy - scale * 0.77),
                    QPointF(cx - scale * 0.40, cy + scale * 0.77),
                    QPointF(cx + scale * 0.68, cy),
                ])
        elif self.icon_name in ("repeat", "repeat-one"):
            arc = QRectF(cx - scale * 0.84, cy - scale * 0.66, scale * 1.68, scale * 1.32)
            painter.drawArc(arc, 28 * 16, 145 * 16)
            painter.drawArc(arc, 208 * 16, 145 * 16)
            triangle([
                QPointF(cx + scale * 0.77, cy - scale * 0.63),
                QPointF(cx + scale * 0.20, cy - scale * 0.71),
                QPointF(cx + scale * 0.61, cy - scale * 0.17),
            ])
            triangle([
                QPointF(cx - scale * 0.77, cy + scale * 0.63),
                QPointF(cx - scale * 0.20, cy + scale * 0.71),
                QPointF(cx - scale * 0.61, cy + scale * 0.17),
            ])
            if self.icon_name == "repeat-one":
                painter.setPen(QPen(QColor("#18212A"), 1))
                painter.setBrush(QColor("#E8EEF3"))
                painter.drawEllipse(QPointF(cx, cy), scale * 0.35, scale * 0.35)
                painter.setPen(QPen(QColor("#25313B"), max(1.0, scale * 0.08)))
                painter.setFont(QFont("Segoe UI", max(7, int(scale * 0.62)), QFont.Bold))
                painter.drawText(QRectF(cx - scale * 0.28, cy - scale * 0.32, scale * 0.56, scale * 0.64), Qt.AlignCenter, "1")
        elif self.icon_name == "shuffle":
            path = QPainterPath()
            path.moveTo(cx - scale, cy - scale * 0.62)
            path.cubicTo(cx - scale * 0.12, cy - scale * 0.62, cx - scale * 0.12, cy + scale * 0.62, cx + scale, cy + scale * 0.62)
            painter.drawPath(path)
            path2 = QPainterPath()
            path2.moveTo(cx - scale, cy + scale * 0.62)
            path2.cubicTo(cx - scale * 0.10, cy + scale * 0.62, cx - scale * 0.08, cy - scale * 0.62, cx + scale, cy - scale * 0.62)
            painter.drawPath(path2)
        elif self.icon_name in ("volume", "muted"):
            triangle([
                QPointF(cx - scale * 0.96, cy - scale * 0.35),
                QPointF(cx - scale * 0.45, cy - scale * 0.35),
                QPointF(cx + scale * 0.10, cy - scale * 0.78),
                QPointF(cx + scale * 0.10, cy + scale * 0.78),
                QPointF(cx - scale * 0.45, cy + scale * 0.35),
                QPointF(cx - scale * 0.96, cy + scale * 0.35),
            ])
            if self.icon_name == "volume":
                painter.drawArc(QRectF(cx - scale * 0.15, cy - scale * 0.68, scale * 1.12, scale * 1.36), -60 * 16, 120 * 16)
                painter.drawArc(QRectF(cx - scale * 0.02, cy - scale * 0.93, scale * 1.58, scale * 1.86), -60 * 16, 120 * 16)
            else:
                painter.drawLine(QPointF(cx + scale * 0.42, cy - scale * 0.43), QPointF(cx + scale, cy + scale * 0.43))
                painter.drawLine(QPointF(cx + scale, cy - scale * 0.43), QPointF(cx + scale * 0.42, cy + scale * 0.43))
        painter.end()


class NeonVisualizerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.bars = [0.015] * 32
        self.peaks = [0.015] * 32
        self._fullscreen_callback = None
        self.setMinimumHeight(116)
        self.setMinimumWidth(260)

    def set_fullscreen_callback(self, callback):
        self._fullscreen_callback = callback

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self._fullscreen_callback:
            self._fullscreen_callback()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def update_bars(self, values: list[float]):
        normalized = [max(0.015, min(1.0, float(v))) for v in values[:32]]
        if len(normalized) < 32:
            normalized.extend([0.015] * (32 - len(normalized)))
        self.bars = normalized
        self.peaks = [max(value, peak * 0.965) for value, peak in zip(self.bars, self.peaks)]
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        painter.setPen(QPen(QColor(208, 222, 233, 62), 1))
        painter.setBrush(QColor(12, 18, 24, 132))
        painter.drawRoundedRect(QRectF(1, 1, max(0, w - 2), max(0, h - 2)), 13, 13)

        left, right, top, bottom = 13.0, 13.0, 24.0, 20.0
        base_y = h - bottom
        plot_h = max(12.0, h - top - bottom)
        for fraction in (0.25, 0.50, 0.75):
            y = top + plot_h * fraction
            painter.setPen(QPen(QColor(190, 207, 220, 22), 1, Qt.DotLine))
            painter.drawLine(QPointF(left, y), QPointF(w - right, y))

        painter.setPen(QColor(174, 191, 204, 148))
        painter.setFont(QFont("Segoe UI", 7, QFont.DemiBold))
        painter.drawText(QRectF(left, 6, 125, 12), Qt.AlignLeft | Qt.AlignVCenter, "LIVE  •  32-BAND FFT")
        painter.drawText(QRectF(left, h - 15, 55, 12), Qt.AlignLeft | Qt.AlignVCenter, "35 Hz")
        painter.drawText(QRectF(w / 2 - 25, h - 15, 60, 12), Qt.AlignCenter | Qt.AlignVCenter, "1 kHz")
        painter.drawText(QRectF(w - right - 60, h - 15, 60, 12), Qt.AlignRight | Qt.AlignVCenter, "17 kHz")

        gap = 3.0
        bar_w = max(2.2, (w - left - right - gap * 31) / 32)
        for index, value in enumerate(self.bars):
            x = left + index * (bar_w + gap)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(135, 153, 167, 24))
            painter.drawRoundedRect(QRectF(x, top, bar_w, plot_h), 2.5, 2.5)

            bar_h = max(2.0, value * plot_h)
            y = base_y - bar_h
            gradient = QLinearGradient(x, base_y, x, y)
            gradient.setColorAt(0.0, QColor(91, 112, 128, 205))
            gradient.setColorAt(0.56, QColor(177, 194, 207, 235))
            gradient.setColorAt(1.0, QColor(247, 251, 254, 250))
            painter.setBrush(QBrush(gradient))
            painter.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 2.5, 2.5)

            peak_y = base_y - self.peaks[index] * plot_h
            painter.setBrush(QColor(240, 246, 250, 210))
            painter.drawRoundedRect(QRectF(x, max(top, peak_y - 1.0), bar_w, 2.0), 1.0, 1.0)
        painter.end()


class MediaPosterCard(QFrame):
    play_requested = Signal(dict)
    add_playlist_requested = Signal(dict)
    change_cover_requested = Signal(dict)

    def __init__(self, item: dict, parent=None):
        super().__init__(parent)
        self.item = item
        self.setFixedSize(215, 295)
        self.setStyleSheet("""
            QFrame {
                background-color: rgba(37, 45, 53, 238);
                border: 1px solid rgba(211, 224, 235, 0.24);
                border-radius: 14px;
            }
            QFrame:hover {
                border: 1px solid #E6EDF2;
            }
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
        title_lbl.setStyleSheet("font-weight: 700; font-size: 13px; color: #F2F5F7; border: none;")
        layout.addWidget(title_lbl)

        sub_text = item.get("resolution") if item.get("media_type") == "video" else item.get("artist", "")
        meta_lbl = QLabel(f"{sub_text or item.get('codec', 'MEDIA')}  •  {format_ms(item.get('duration_ms', 0))}")
        meta_lbl.setStyleSheet("font-size: 11px; color: #AEBBC6; border: none;")
        layout.addWidget(meta_lbl)

        btn_row = QHBoxLayout()
        play_btn = QPushButton("▶ Играть")
        play_btn.setProperty("class", "NeonPrimary")
        play_btn.clicked.connect(lambda: self.play_requested.emit(self.item))
        btn_row.addWidget(play_btn, 1)

        pl_btn = QPushButton("+")
        pl_btn.setProperty("class", "NeonSecondary")
        pl_btn.clicked.connect(lambda: self.add_playlist_requested.emit(self.item))
        btn_row.addWidget(pl_btn)

        cov_btn = QPushButton("🖼")
        cov_btn.setProperty("class", "NeonSecondary")
        cov_btn.clicked.connect(lambda: self.change_cover_requested.emit(self.item))
        btn_row.addWidget(cov_btn)
        layout.addLayout(btn_row)

    def _load_poster(self):
        p = self.item.get("poster_path", "")
        if p and os.path.exists(p):
            pm = QPixmap(p).scaled(193, 185, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            self.cover_lbl.setPixmap(pm)
        else:
            badge = "🎬 ВИДЕО" if self.item.get("media_type") == "video" else "🎵 АУДИО"
            self.cover_lbl.setText(f"KRAI\n{badge}")
            self.cover_lbl.setStyleSheet("""
                border-radius: 10px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #180E30, stop:1 #3B1261);
                color: #DCE4EA; font-size: 18px; font-weight: 800; border: none;
            """)


class NeonToast(QFrame):
    def __init__(self, parent: QWidget, text: str, is_error: bool = False):
        super().__init__(parent)
        border_col = "#F43F5E" if is_error else "#C7D2DC"
        self.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(28, 36, 44, 248);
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
        pm.fill(QColor("#07050E"))
        painter = QPainter(pm)
        painter.setRenderHint(QPainter.Antialiasing)
        grad = QLinearGradient(0, 0, 560, 320)
        grad.setColorAt(0.0, QColor("#111820"))
        grad.setColorAt(0.5, QColor("#29343E"))
        grad.setColorAt(1.0, QColor("#10161C"))
        painter.fillRect(0, 0, 560, 320, grad)
        painter.setPen(QPen(QColor("#C7D2DC"), 2))
        painter.drawRoundedRect(4, 4, 552, 312, 18, 18)
        if os.path.exists(logo_path):
            painter.drawPixmap(222, 36, QPixmap(logo_path).scaled(116, 116, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        painter.setPen(QColor("#F1F5F8"))
        painter.setFont(QFont("Segoe UI", 28, QFont.Black))
        painter.drawText(QRectF(0, 165, 560, 44), Qt.AlignCenter, "KRAI PLAYER")
        painter.setPen(QColor("#C7D2DC"))
        painter.setFont(QFont("Segoe UI", 11, QFont.DemiBold))
        painter.drawText(QRectF(0, 212, 560, 28), Qt.AlignCenter, "PREMIUM SILVER  •  WINDOWS x64")
        painter.end()
        super().__init__(pm)
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
