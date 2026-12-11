import os
import math
from PySide6.QtCore import Qt, Signal, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QRadialGradient, QPixmap, QFont, QBrush, QPen, QPainterPath, QPolygonF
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


class ClickablePosterLabel(QLabel):
    """Poster surface that starts its media item when clicked."""

    activated = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.activated.emit()
            event.accept()
            return
        super().mousePressEvent(event)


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
        elif self.icon_name in ("repeat", "repeat-one", "repeat-all"):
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
            elif self.icon_name == "repeat-all":
                badge = QRectF(cx - scale * 0.91, cy + scale * 0.52, scale * 1.82, scale * 0.70)
                painter.setPen(QPen(QColor("#DCE7EF"), 0.8))
                painter.setBrush(QColor("#263440"))
                painter.drawRoundedRect(badge, 3.0, 3.0)
                painter.setPen(QColor("#FFFFFF"))
                painter.setFont(QFont("Segoe UI", max(5, int(scale * 0.48)), QFont.Black))
                painter.drawText(badge, Qt.AlignCenter, "ВСЁ")
        elif self.icon_name == "shuffle":
            path = QPainterPath()
            path.moveTo(cx - scale, cy - scale * 0.62)
            path.cubicTo(cx - scale * 0.12, cy - scale * 0.62, cx - scale * 0.12, cy + scale * 0.62, cx + scale, cy + scale * 0.62)
            painter.drawPath(path)
            path2 = QPainterPath()
            path2.moveTo(cx - scale, cy + scale * 0.62)
            path2.cubicTo(cx - scale * 0.10, cy + scale * 0.62, cx - scale * 0.08, cy - scale * 0.62, cx + scale, cy - scale * 0.62)
            painter.drawPath(path2)
        elif self.icon_name == "crossfade":
            painter.drawLine(
                QPointF(cx - scale * 0.92, cy - scale * 0.62),
                QPointF(cx + scale * 0.72, cy + scale * 0.62),
            )
            painter.drawLine(
                QPointF(cx - scale * 0.92, cy + scale * 0.62),
                QPointF(cx + scale * 0.72, cy - scale * 0.62),
            )
            for direction, y in ((1, 1), (1, -1)):
                tip = QPointF(cx + scale * 0.92, cy + scale * 0.62 * y)
                painter.drawLine(tip, QPointF(tip.x() - scale * 0.38, tip.y()))
                painter.drawLine(tip, QPointF(tip.x(), tip.y() - scale * 0.38 * y))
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
        elif self.icon_name == "more":
            dot_radius = max(1.7, scale * 0.15)
            for offset in (-scale * 0.48, 0, scale * 0.48):
                painter.setPen(Qt.NoPen)
                painter.setBrush(color)
                painter.drawEllipse(QPointF(cx + offset, cy), dot_radius, dot_radius)
        elif self.icon_name == "fullscreen-exit":
            # A compact, font-independent collapse glyph for the fullscreen host.
            painter.drawLine(
                QPointF(cx - scale * 0.78, cy - scale * 0.30),
                QPointF(cx - scale * 0.30, cy - scale * 0.30),
            )
            painter.drawLine(
                QPointF(cx - scale * 0.30, cy - scale * 0.30),
                QPointF(cx - scale * 0.30, cy - scale * 0.78),
            )
            painter.drawLine(
                QPointF(cx + scale * 0.78, cy + scale * 0.30),
                QPointF(cx + scale * 0.30, cy + scale * 0.30),
            )
            painter.drawLine(
                QPointF(cx + scale * 0.30, cy + scale * 0.30),
                QPointF(cx + scale * 0.30, cy + scale * 0.78),
            )
            painter.drawLine(
                QPointF(cx + scale * 0.78, cy - scale * 0.30),
                QPointF(cx + scale * 0.30, cy - scale * 0.30),
            )
            painter.drawLine(
                QPointF(cx + scale * 0.30, cy - scale * 0.30),
                QPointF(cx + scale * 0.30, cy - scale * 0.78),
            )
            painter.drawLine(
                QPointF(cx - scale * 0.78, cy + scale * 0.30),
                QPointF(cx - scale * 0.30, cy + scale * 0.30),
            )
            painter.drawLine(
                QPointF(cx - scale * 0.30, cy + scale * 0.30),
                QPointF(cx - scale * 0.30, cy + scale * 0.78),
            )
        painter.end()


class NeonVisualizerWidget(QWidget):
    """Multi-style, live 32-band FFT visualizer with a smooth 60 FPS render loop."""

    STYLE_LABELS = {
        "metal": "PREMIUM SPECTRUM",
        "waves": "LIQUID WAVES",
        "pulse": "BASS PULSE",
        "neon": "NEON WAVE",
        "glass": "GLASS SPECTRUM",
        "classic": "CLASSIC EQ",
        "circular": "CIRCULAR",
        "particles": "PARTICLES",
        "minimal": "MINIMAL",
    }

    style_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.bars = [0.015] * 32
        self._target_bars = [0.015] * 32
        self.peaks = [0.015] * 32
        self._bass_energy = 0.015
        self._phase = 0.0
        self._style = "metal"
        self._fullscreen_callback = None
        self.setMinimumHeight(116)
        self.setMinimumWidth(260)
        self.setAttribute(Qt.WA_OpaquePaintEvent, False)

        self._animation_timer = QTimer(self)
        self._animation_timer.setTimerType(Qt.PreciseTimer)
        self._animation_timer.setInterval(16)
        self._animation_timer.timeout.connect(self._advance_animation)
        self._animation_timer.start()

    @property
    def style_name(self):
        return self._style

    def set_style(self, style_name: str):
        style_name = str(style_name).lower().strip()
        if style_name not in self.STYLE_LABELS:
            style_name = "metal"
        if self._style == style_name:
            return
        self._style = style_name
        self.style_changed.emit(style_name)
        self.update()

    def set_fullscreen_callback(self, callback):
        self._fullscreen_callback = callback

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self._fullscreen_callback:
            self._fullscreen_callback()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def update_bars(self, values: list[float]):
        normalized = []
        for value in list(values or [])[:32]:
            try:
                number = float(value)
                if not math.isfinite(number):
                    number = 0.015
            except (TypeError, ValueError):
                number = 0.015
            normalized.append(max(0.015, min(1.0, number)))
        normalized.extend([0.015] * (32 - len(normalized)))
        self._target_bars = normalized

    def _advance_animation(self):
        changed = False
        for index, target in enumerate(self._target_bars):
            current = self.bars[index]
            delta = target - current
            factor = 0.34 if delta > 0 else 0.15
            updated = current + delta * factor
            if abs(updated - current) > 0.0007:
                changed = True
            self.bars[index] = updated

            peak = self.peaks[index]
            if updated >= peak:
                next_peak = updated
            else:
                next_peak = max(updated, peak - 0.012)
            if abs(next_peak - peak) > 0.0007:
                changed = True
            self.peaks[index] = next_peak

        bass_target = sum(self.bars[:6]) / 6.0
        self._bass_energy += (bass_target - self._bass_energy) * (
            0.22 if bass_target > self._bass_energy else 0.10
        )
        self._phase = (self._phase + 0.022 + self._bass_energy * 0.018) % (math.pi * 200)
        # Keep the liquid and bass styles flowing between FFT packets too.
        # The widget is only repainted while visible, so hidden pages stay inexpensive.
        if self.isVisible():
            self.update()

    def _draw_glass_background(self, painter, w, h):
        background = QLinearGradient(0, 0, w, h)
        background.setColorAt(0.0, QColor(35, 44, 53, 242))
        background.setColorAt(0.48, QColor(13, 19, 25, 246))
        background.setColorAt(1.0, QColor(5, 9, 14, 250))
        painter.setPen(QPen(QColor(210, 224, 235, 78), 1.0))
        painter.setBrush(QBrush(background))
        painter.drawRoundedRect(QRectF(1, 1, max(0, w - 2), max(0, h - 2)), 17, 17)

        highlight = QLinearGradient(0, 1, 0, min(54, h))
        highlight.setColorAt(0.0, QColor(255, 255, 255, 24))
        highlight.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(highlight))
        painter.drawRoundedRect(QRectF(2, 2, max(0, w - 4), min(52, h - 4)), 15, 15)

    def _draw_header(self, painter, w):
        painter.setPen(QColor(213, 224, 233, 190))
        painter.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
        painter.drawText(
            QRectF(18, 8, max(130, w - 36), 15),
            Qt.AlignLeft | Qt.AlignVCenter,
            "KRAI  /  " + self.STYLE_LABELS[self._style],
        )
        painter.setPen(QColor(174, 191, 204, 120))
        painter.setFont(QFont("Segoe UI", 7, QFont.Medium))
        painter.drawText(
            QRectF(w - 118, 8, 100, 15),
            Qt.AlignRight | Qt.AlignVCenter,
            "LIVE  •  32-BAND FFT",
        )

    def _draw_metal_spectrum(self, painter, w, h):
        left, right, top, bottom = 18.0, 18.0, 30.0, 23.0
        plot_w = max(1.0, w - left - right)
        plot_h = max(12.0, h - top - bottom)
        base_y = top + plot_h
        for fraction in (0.25, 0.50, 0.75):
            y = top + plot_h * fraction
            painter.setPen(QPen(QColor(190, 207, 220, 22), 1, Qt.DotLine))
            painter.drawLine(QPointF(left, y), QPointF(w - right, y))

        gap = max(2.0, min(4.0, plot_w * 0.004))
        bar_w = max(2.0, (plot_w - gap * 31) / 32.0)
        for index, value in enumerate(self.bars):
            x = left + index * (bar_w + gap)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(135, 153, 167, 28))
            painter.drawRoundedRect(QRectF(x, top, bar_w, plot_h), 2.5, 2.5)

            bar_h = max(2.0, value * plot_h)
            y = base_y - bar_h
            gradient = QLinearGradient(x, base_y, x + bar_w, y)
            gradient.setColorAt(0.0, QColor(86, 105, 121, 218))
            gradient.setColorAt(0.52, QColor(174, 191, 205, 244))
            gradient.setColorAt(1.0, QColor(250, 253, 255, 255))
            painter.setBrush(QBrush(gradient))
            painter.drawRoundedRect(QRectF(x, y, bar_w, bar_h), 2.5, 2.5)

            peak_y = base_y - self.peaks[index] * plot_h
            painter.setBrush(QColor(248, 251, 253, 224))
            painter.drawRoundedRect(
                QRectF(x, max(top, peak_y - 1.1), bar_w, 2.2), 1.0, 1.0
            )

        if h > 180:
            painter.setPen(QColor(174, 191, 204, 135))
            painter.setFont(QFont("Segoe UI", 8, QFont.Medium))
            painter.drawText(QRectF(left, h - 18, 60, 12), Qt.AlignLeft, "35 Hz")
            painter.drawText(QRectF(w / 2 - 30, h - 18, 60, 12), Qt.AlignCenter, "1 kHz")
            painter.drawText(QRectF(w - right - 60, h - 18, 60, 12), Qt.AlignRight, "17 kHz")

        sweep_x = left + ((self._phase * 34.0) % max(1.0, plot_w))
        sweep = QLinearGradient(sweep_x - 20, 0, sweep_x + 20, 0)
        sweep.setColorAt(0.0, QColor(255, 255, 255, 0))
        sweep.setColorAt(0.5, QColor(238, 246, 252, 22))
        sweep.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(sweep))
        painter.drawRect(QRectF(left, top, plot_w, plot_h))

    def _draw_liquid_waves(self, painter, w, h):
        left, right, top, bottom = 22.0, 22.0, 34.0, 24.0
        plot_w = max(1.0, w - left - right)
        plot_h = max(20.0, h - top - bottom)
        base_y = top + plot_h * 0.58

        for fraction in (0.25, 0.50, 0.75):
            y = top + plot_h * fraction
            painter.setPen(QPen(QColor(191, 208, 221, 22), 1, Qt.DotLine))
            painter.drawLine(QPointF(left, y), QPointF(w - right, y))

        samples = max(90, min(220, int(plot_w / 4)))
        layer_specs = [
            (0.00, 0.60, 0.23, QColor(106, 128, 145, 54)),
            (1.45, 0.82, 0.16, QColor(180, 198, 211, 52)),
            (2.70, 1.02, 0.10, QColor(235, 243, 249, 40)),
        ]
        for layer, (phase_offset, amplitude_scale, base_scale, fill_color) in enumerate(layer_specs):
            path = QPainterPath()
            path.moveTo(left, base_y)
            points = []
            for sample in range(samples + 1):
                fraction = sample / samples
                band_pos = fraction * 31.0
                low = int(band_pos)
                high = min(31, low + 1)
                blend = band_pos - low
                energy = self.bars[low] * (1.0 - blend) + self.bars[high] * blend
                wave = (
                    math.sin(fraction * math.pi * (2.25 + layer * 0.28) + self._phase * 1.35 + phase_offset)
                    + 0.34 * math.sin(fraction * math.pi * 5.2 - self._phase * 0.72 + phase_offset * 0.6)
                )
                envelope = base_scale + energy * amplitude_scale
                y = base_y - wave * plot_h * envelope * 0.43
                points.append(QPointF(left + fraction * plot_w, y))
            for point in points:
                path.lineTo(point)
            path.lineTo(w - right, base_y)
            path.closeSubpath()

            fill = QLinearGradient(0, top, 0, top + plot_h)
            fill.setColorAt(0.0, QColor(fill_color.red(), fill_color.green(), fill_color.blue(), fill_color.alpha()))
            fill.setColorAt(1.0, QColor(52, 68, 81, 8))
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(fill))
            painter.drawPath(path)

            outline = QPainterPath()
            if points:
                outline.moveTo(points[0])
                for point in points[1:]:
                    outline.lineTo(point)
            line_color = QColor(213, 226, 236, 178 if layer == 1 else 112)
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(line_color, 1.7 if layer == 1 else 1.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPath(outline)

        painter.setPen(QColor(204, 218, 229, 135))
        painter.setFont(QFont("Segoe UI", 8, QFont.Medium))
        painter.drawText(QRectF(left, h - 18, plot_w, 12), Qt.AlignCenter, "LOW FREQUENCY  —  HIGH FREQUENCY")

    def _draw_bass_pulse(self, painter, w, h):
        cx, cy = w / 2.0, h / 2.0 + 8.0
        outer = max(28.0, min(w, h) * 0.245)
        bass = self._bass_energy
        pulse = 1.0 + bass * 0.12 * (0.5 + 0.5 * math.sin(self._phase * 2.0))
        ring = outer * pulse

        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(197, 213, 225, 28), 1.0))
        painter.drawEllipse(QPointF(cx, cy), ring * 1.52, ring * 1.52)
        painter.setPen(QPen(QColor(214, 228, 238, 64), 1.0))
        painter.drawEllipse(QPointF(cx, cy), ring * 1.34, ring * 1.34)

        for index in range(64):
            angle = (math.tau * index / 64.0) - self._phase * 0.10
            energy = self.bars[index % 32]
            inner_r = ring * 1.12
            outer_r = inner_r + 5.0 + energy * min(w, h) * 0.19
            start = QPointF(cx + math.cos(angle) * inner_r, cy + math.sin(angle) * inner_r)
            finish = QPointF(cx + math.cos(angle) * outer_r, cy + math.sin(angle) * outer_r)
            alpha = int(125 + energy * 120)
            painter.setPen(QPen(QColor(203, 218, 229, alpha), 2.0 + energy * 1.25, Qt.SolidLine, Qt.RoundCap))
            painter.drawLine(start, finish)

        core_radius = ring * 0.82
        glow = QRadialGradient(QPointF(cx - core_radius * 0.24, cy - core_radius * 0.30), core_radius * 1.85)
        glow.setColorAt(0.0, QColor(244, 249, 253, 245))
        glow.setColorAt(0.22, QColor(169, 188, 203, 238))
        glow.setColorAt(0.62, QColor(65, 81, 96, 235))
        glow.setColorAt(1.0, QColor(12, 19, 26, 245))
        painter.setPen(QPen(QColor(237, 245, 251, 190), 1.6))
        painter.setBrush(QBrush(glow))
        painter.drawEllipse(QPointF(cx, cy), core_radius, core_radius)

        inner_ring = core_radius * (1.18 + bass * 0.10)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(239, 246, 251, 120), 1.2))
        painter.drawEllipse(QPointF(cx, cy), inner_ring, inner_ring)

        painter.setPen(QColor(18, 27, 35, 238))
        painter.setFont(QFont("Segoe UI", max(11, int(core_radius * 0.34)), QFont.Black))
        painter.drawText(QRectF(cx - core_radius * 0.75, cy - 13, core_radius * 1.5, 27), Qt.AlignCenter, "KRAI")
        if h > 180:
            painter.setPen(QColor(235, 243, 249, 210))
            painter.setFont(QFont("Segoe UI", 8, QFont.DemiBold))
            painter.drawText(QRectF(cx - 65, cy + core_radius + 12, 130, 15), Qt.AlignCenter, "BASS  /  LIVE")

    def _draw_neon_wave(self, painter, w, h):
        left, right, top, bottom = 18.0, 18.0, 34.0, 22.0
        plot_w, plot_h = max(1.0, w-left-right), max(1.0, h-top-bottom)
        base_y = top + plot_h * 0.55
        colors = [(48, 225, 255), (126, 112, 255), (238, 92, 220)]
        for layer, color in enumerate(colors):
            path = QPainterPath()
            points = []
            count = max(90, min(220, int(plot_w / 3)))
            for i in range(count + 1):
                f = i / count
                pos = f * 31
                lo = int(pos)
                hi = min(31, lo + 1)
                energy = self.bars[lo] * (1 - (pos-lo)) + self.bars[hi] * (pos-lo)
                wave = math.sin(f * math.pi * (2.0 + layer) + self._phase * (1.0 + layer*.12) + layer*1.7)
                y = base_y - wave * plot_h * (.10 + energy * (.25 + layer*.025))
                points.append(QPointF(left + f*plot_w, y))
            path.moveTo(points[0])
            for point in points[1:]:
                path.lineTo(point)
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(QColor(*color, 65), 7.0 if layer == 0 else 4.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPath(path)
            painter.setPen(QPen(QColor(*color, 235), 1.8 if layer == 0 else 1.25, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPath(path)

    def _draw_glass_spectrum(self, painter, w, h):
        left, right, top, bottom = 18.0, 18.0, 32.0, 20.0
        plot_w, plot_h = max(1.0, w-left-right), max(1.0, h-top-bottom)
        gap = max(3.0, min(7.0, plot_w*.008))
        bar_w = max(3.0, (plot_w-gap*31)/32)
        for i, value in enumerate(self.bars):
            x = left + i*(bar_w+gap)
            bh = max(3.0, value*plot_h)
            y = top+plot_h-bh
            rect = QRectF(x, y, bar_w, bh)
            grad = QLinearGradient(x, y, x+bar_w, y+bh)
            grad.setColorAt(0, QColor(238, 248, 255, 205))
            grad.setColorAt(.45, QColor(139, 190, 218, 125))
            grad.setColorAt(1, QColor(65, 103, 128, 75))
            painter.setPen(QPen(QColor(225, 244, 255, 110), 1))
            painter.setBrush(QBrush(grad))
            painter.drawRoundedRect(rect, bar_w*.42, bar_w*.42)
            painter.setPen(QPen(QColor(255,255,255,100), 1))
            painter.drawLine(QPointF(x+bar_w*.25, y+3), QPointF(x+bar_w*.25, top+plot_h-3))

    def _draw_classic_eq(self, painter, w, h):
        left, right, top, bottom = 20.0, 20.0, 34.0, 22.0
        plot_w, plot_h = max(1.0,w-left-right), max(1.0,h-top-bottom)
        columns = 16
        gap = max(5.0, plot_w*.012)
        bar_w = max(4.0,(plot_w-gap*(columns-1))/columns)
        for i in range(columns):
            energy = self.bars[min(31, i*2)]*.55 + self.bars[min(31, i*2+1)]*.45
            segments = 12
            seg_gap = 2.0
            seg_h = max(2.0,(plot_h-seg_gap*(segments-1))/segments)
            lit = int(energy*segments+.5)
            x = left+i*(bar_w+gap)
            for j in range(segments):
                y = top+plot_h-(j+1)*seg_h-j*seg_gap
                active = j < lit
                if active:
                    color = QColor(224, 239, 249, 235) if j > 8 else QColor(135, 174, 199, 225)
                else:
                    color = QColor(125, 145, 160, 30)
                painter.setPen(Qt.NoPen)
                painter.setBrush(color)
                painter.drawRoundedRect(QRectF(x,y,bar_w,seg_h),2,2)

    def _draw_circular(self, painter, w, h):
        cx, cy = w/2.0, h/2.0+5.0
        radius = max(24.0, min(w,h)*.25)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(190,211,226,40),1.0))
        painter.drawEllipse(QPointF(cx,cy),radius,radius)
        count = 96
        for i in range(count):
            angle = math.tau*i/count-self._phase*.12
            energy = self.bars[int(i*32/count)]
            inner = radius+5
            outer = inner+4+energy*min(w,h)*.20
            a = QPointF(cx+math.cos(angle)*inner,cy+math.sin(angle)*inner)
            b = QPointF(cx+math.cos(angle)*outer,cy+math.sin(angle)*outer)
            alpha = int(100+energy*150)
            painter.setPen(QPen(QColor(183,211,230,alpha),1.5+energy*2.0,Qt.SolidLine,Qt.RoundCap))
            painter.drawLine(a,b)
        core = QRadialGradient(QPointF(cx-radius*.25,cy-radius*.3),radius*1.5)
        core.setColorAt(0,QColor(232,242,250,225))
        core.setColorAt(.55,QColor(86,111,130,180))
        core.setColorAt(1,QColor(12,19,26,220))
        painter.setPen(QPen(QColor(235,245,251,150),1.2))
        painter.setBrush(QBrush(core))
        painter.drawEllipse(QPointF(cx,cy),radius*.72,radius*.72)
        painter.setPen(QColor(20,29,37,240))
        painter.setFont(QFont("Segoe UI",max(10,int(radius*.24)),QFont.Black))
        painter.drawText(QRectF(cx-radius*.6,cy-12,radius*1.2,24),Qt.AlignCenter,"KRAI")

    def _draw_particles(self, painter, w, h):
        left, right, top, bottom = 18.0, 18.0, 32.0, 18.0
        plot_w, plot_h = max(1.0,w-left-right), max(1.0,h-top-bottom)
        for i in range(32):
            energy = self.bars[i]
            x = left+(i+.5)*plot_w/32
            for j in range(5):
                threshold = (j+1)/5
                if energy < threshold*.78:
                    continue
                drift = math.sin(self._phase*1.7+i*.83+j*1.9)*3.0
                y = top+plot_h-(j+1)*plot_h/5-drift
                size = 1.8+energy*3.4
                alpha = int(75+energy*160)
                painter.setPen(Qt.NoPen)
                painter.setBrush(QColor(192,220,239,alpha))
                painter.drawEllipse(QPointF(x+drift,y),size,size)

    def _draw_minimal(self, painter, w, h):
        left, right, top, bottom = 18.0, 18.0, 38.0, 26.0
        plot_w, plot_h = max(1.0,w-left-right), max(1.0,h-top-bottom)
        base = top+plot_h*.68
        path = QPainterPath()
        for i,value in enumerate(self.bars):
            x=left+i*plot_w/31
            y=base-value*plot_h*.62
            if i==0: path.moveTo(x,y)
            else: path.lineTo(x,y)
        painter.setPen(QPen(QColor(218,232,242,35),7,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)
        painter.setPen(QPen(QColor(224,237,246,225),1.7,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        painter.drawPath(path)
        painter.setPen(QPen(QColor(193,211,225,85),1,Qt.DotLine))
        painter.drawLine(QPointF(left,base),QPointF(w-right,base))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.TextAntialiasing)
        w, h = self.width(), self.height()
        self._draw_glass_background(painter, w, h)
        self._draw_header(painter, w)

        content = painter.save()
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(7, 25, max(0, w - 14), max(0, h - 32)), 12, 12)
        painter.setClipPath(clip)
        renderers = {
            "metal": self._draw_metal_spectrum,
            "waves": self._draw_liquid_waves,
            "pulse": self._draw_bass_pulse,
            "neon": self._draw_neon_wave,
            "glass": self._draw_glass_spectrum,
            "classic": self._draw_classic_eq,
            "circular": self._draw_circular,
            "particles": self._draw_particles,
            "minimal": self._draw_minimal,
        }
        renderers.get(self._style, self._draw_metal_spectrum)(painter, w, h)
        painter.restore()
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
