import math
import os
from PySide6.QtCore import Qt, Signal, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QPixmap, QFont, QBrush, QPen, QPainterPath, QRadialGradient, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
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
    """Premium audio visualizer with Spectrum, Bass Pulse and Liquid Waves."""
    double_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.bars=[0.06]*32
        self.mode="spectrum"
        self.accent_color="#C7D0DC"
        self._phase=0.0
        self.setMinimumHeight(150)

    def set_accent_color(self,color):
        self.accent_color=color or "#C7D0DC"
        self.update()

    def set_mode(self,mode):
        self.mode=mode if mode in ("spectrum","mirror","circular","bass","liquid","fire","speaker") else "spectrum"
        self.update()

    def update_bars(self,values):
        if values:
            self.bars=[max(0.02,min(1.0,float(v))) for v in values[:64]]
            self._phase += 0.19
            self.update()

    def paintEvent(self,event):
        painter=QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w,h=self.width(),self.height()
        if w<2 or h<2:return
        accent=QColor(self.accent_color)
        ambient=QLinearGradient(0,0,w,h)
        ambient.setColorAt(0.0,QColor(255,255,255,13))
        ambient.setColorAt(0.5,QColor(accent.red(),accent.green(),accent.blue(),9))
        ambient.setColorAt(1.0,QColor(0,0,0,0))
        painter.fillRect(self.rect(),ambient)
        if self.mode=="mirror": self._paint_mirror(painter,w,h,accent)
        elif self.mode=="circular": self._paint_circular(painter,w,h,accent)
        elif self.mode=="bass": self._paint_bass(painter,w,h,accent)
        elif self.mode=="liquid": self._paint_liquid(painter,w,h,accent)
        elif self.mode=="fire": self._paint_fire(painter,w,h)
        elif self.mode=="speaker": self._paint_speaker(painter,w,h,accent)
        else: self._paint_spectrum(painter,w,h,accent)

    def _paint_spectrum(self,painter,w,h,accent):
        n=len(self.bars); gap=max(3.0,w/190.0)
        bar_w=max(2.0,(w-gap*(n+1))/n); baseline=h-12
        for i,value in enumerate(self.bars):
            # Bar height is driven only by the captured audio spectrum.
            bh=max(1.0,value*h*0.82); x=gap+i*(bar_w+gap)
            rect=QRectF(x,baseline-bh,bar_w,bh)
            grad=QLinearGradient(x,baseline,x+bar_w,baseline-bh)
            grad.setColorAt(0.0,accent.darker(205))
            grad.setColorAt(0.45,accent)
            grad.setColorAt(1.0,accent.lighter(175))
            painter.setBrush(QBrush(grad))
            painter.setPen(QPen(QColor(255,255,255,95),0.8))
            painter.drawRoundedRect(rect,min(4.0,bar_w/2),min(4.0,bar_w/2))
            painter.setPen(QPen(QColor(255,255,255,105),1.0))
            painter.drawLine(int(x+2),int(baseline-bh+2),int(x+bar_w-2),int(baseline-bh+2))


    def _paint_mirror(self,painter,w,h,accent):
        n=len(self.bars); gap=max(2.0,w/210.0)
        bar_w=max(2.0,(w-gap*(n+1))/n); center=h/2.0
        for i,value in enumerate(self.bars):
            bh=max(2.0,value*h*0.43); x=gap+i*(bar_w+gap)
            grad=QLinearGradient(x,center-bh,x+bar_w,center+bh)
            grad.setColorAt(0.0,accent.lighter(175)); grad.setColorAt(0.5,accent); grad.setColorAt(1.0,accent.darker(210))
            painter.setBrush(QBrush(grad)); painter.setPen(QPen(QColor(255,255,255,85),0.7))
            painter.drawRoundedRect(QRectF(x,center-bh,bar_w,bh),3,3)
            painter.drawRoundedRect(QRectF(x,center+2,bar_w,bh),3,3)
        painter.setPen(QPen(QColor(255,255,255,65),1)); painter.drawLine(0,int(center),w,int(center))

    def _paint_circular(self,painter,w,h,accent):
        center=QPointF(w/2.0,h/2.0); radius=min(w,h)*0.22; count=len(self.bars)
        painter.setBrush(Qt.NoBrush); painter.setPen(QPen(QColor(accent.red(),accent.green(),accent.blue(),75),1.2))
        painter.drawEllipse(center,radius,radius)
        for i,value in enumerate(self.bars):
            angle=(2.0*math.pi*i/count)-math.pi/2.0
            inner=radius+5.0; outer=inner+5.0+value*min(w,h)*0.24
            x1=center.x()+math.cos(angle)*inner; y1=center.y()+math.sin(angle)*inner
            x2=center.x()+math.cos(angle)*outer; y2=center.y()+math.sin(angle)*outer
            painter.setPen(QPen(accent.lighter(120+int(value*55)),1.8+value*2.2,Qt.SolidLine,Qt.RoundCap))
            painter.drawLine(int(x1),int(y1),int(x2),int(y2))
        glow=QRadialGradient(center,radius*0.9)
        glow.setColorAt(0.0,QColor(255,255,255,165))
        glow.setColorAt(0.3,QColor(accent.red(),accent.green(),accent.blue(),105))
        glow.setColorAt(1.0,QColor(accent.red(),accent.green(),accent.blue(),0))
        painter.setPen(Qt.NoPen); painter.setBrush(QBrush(glow)); painter.drawEllipse(center,radius*0.85,radius*0.85)

    def _paint_bass(self,painter,w,h,accent):
        bass=sum(self.bars[:7])/max(1,min(7,len(self.bars)))
        center=QPointF(w/2,h/2)
        pulse=0.18+bass*0.82
        radius_max=min(w,h)*0.47
        for ring in range(5,0,-1):
            radius=radius_max*(ring/5.0)*pulse
            color=QColor(accent); color.setAlpha(int(18+(6-ring)*7+int(bass*20)))
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(color,1.2+(6-ring)*0.45))
            painter.drawEllipse(center,radius,radius*0.48)
        core=max(8.0,radius_max*0.16*pulse)
        glow=QRadialGradient(center,core*3.2)
        glow.setColorAt(0.0,QColor(255,255,255,215))
        glow.setColorAt(0.22,QColor(accent.red(),accent.green(),accent.blue(),155))
        glow.setColorAt(1.0,QColor(accent.red(),accent.green(),accent.blue(),0))
        painter.setPen(Qt.NoPen); painter.setBrush(QBrush(glow))
        painter.drawEllipse(center,core*3.2,core*3.2)
        painter.setBrush(QBrush(accent.lighter(155)))
        painter.drawEllipse(center,core*0.42,core*0.42)

    def _paint_liquid(self,painter,w,h,accent):
        n=len(self.bars)
        for layer in range(4):
            path=QPainterPath(); points=[]
            for i in range(97):
                x=w*i/96.0; idx=min(n-1,int(i*n/96.0)); energy=self.bars[idx]
                y=h*(0.34+layer*0.115)
                y+=(energy-0.18)*(h*0.30)*(1.0-layer*0.13)
                y+=math.sin(i*0.105+layer*0.8)*(3+energy*5)
                points.append(QPointF(x,y))
            path.moveTo(points[0])
            for point in points[1:]:path.lineTo(point)
            color=QColor(accent.lighter(115+layer*13)); color.setAlpha(125-layer*20)
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(color,4.8-layer*0.7,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
            painter.drawPath(path)
            painter.setPen(QPen(QColor(255,255,255,42-layer*7),1.0))
            painter.drawPath(path)

    def _paint_fire(self,painter,w,h):
        """Audio-reactive flame with bass-driven tongues and treble sparks."""
        bass=sum(self.bars[:7])/max(1,min(7,len(self.bars)))
        mid=sum(self.bars[7:18])/max(1,len(self.bars[7:18]))
        treble=sum(self.bars[18:])/max(1,len(self.bars[18:]))
        baseline=h-9
        glow=QRadialGradient(QPointF(w/2,baseline),w*0.58)
        glow.setColorAt(0.0,QColor(255,76,12,int(28+70*bass)))
        glow.setColorAt(0.55,QColor(180,22,5,int(12+28*bass)))
        glow.setColorAt(1.0,QColor(30,5,4,0))
        painter.setPen(Qt.NoPen); painter.setBrush(QBrush(glow)); painter.drawRect(self.rect())
        count=42
        for layer in range(3):
            path=QPainterPath(); path.moveTo(0,baseline)
            for i in range(count+1):
                x=w*i/count
                idx=min(len(self.bars)-1,int(i*len(self.bars)/count))
                energy=self.bars[idx]
                wave=math.sin(i*0.72+self._phase*(1.15+layer*0.24))
                flicker=0.5+0.5*math.sin(i*1.91-self._phase*1.7+layer)
                height=h*(0.12+0.20*energy+0.13*bass+0.08*mid)*flicker*(0.72+0.28*wave)*(1.0-layer*0.22)
                path.lineTo(x,baseline-max(3.0,height))
            path.lineTo(w,baseline); path.closeSubpath()
            grad=QLinearGradient(0,baseline,0,baseline-h*0.68)
            colors=(
                ((0.0,QColor(255,35,5,225)),(0.55,QColor(255,104,8,190)),(1.0,QColor(255,190,25,0))),
                ((0.0,QColor(255,94,5,190)),(0.58,QColor(255,172,18,155)),(1.0,QColor(255,232,95,0))),
                ((0.0,QColor(255,180,28,165)),(0.6,QColor(255,226,94,115)),(1.0,QColor(255,250,180,0)))
            )[layer]
            for stop,color in colors: grad.setColorAt(stop,color)
            painter.setBrush(QBrush(grad)); painter.setPen(Qt.NoPen); painter.drawPath(path)
        for i in range(18):
            x=((i*73.0+self._phase*(22+i%4*7))%(w+24))-12
            travel=(self._phase*(1.8+i%3*0.55)+i*17.0)%(h*0.72)
            radius=0.8+treble*1.8+(i%3)*0.35
            painter.setPen(Qt.NoPen); painter.setBrush(QColor(255,190+(i%3)*18,75,int(55+treble*170)))
            painter.drawEllipse(QPointF(x,baseline-travel),radius,radius*1.45)

    def _paint_speaker(self,painter,w,h,accent):
        """Metallic subwoofer cone with bass excursion and audio-reactive sound rings."""
        bass=sum(self.bars[:7])/max(1,min(7,len(self.bars)))
        treble=sum(self.bars[18:])/max(1,len(self.bars[18:]))
        center=QPointF(w*0.5,h*0.52); outer=min(w*0.31,h*0.43)
        pulse=0.88+bass*0.22+0.035*math.sin(self._phase*2.8)
        for ring in range(4):
            radius=outer*(1.35+ring*0.28)+bass*outer*0.22
            alpha=int((42-ring*8)*(0.35+bass*0.8))
            painter.setBrush(Qt.NoBrush); painter.setPen(QPen(QColor(accent.red(),accent.green(),accent.blue(),alpha),1.2+ring*0.35))
            painter.drawEllipse(center,radius,radius*0.72)
        housing=QRadialGradient(center,outer*1.42)
        housing.setColorAt(0.0,QColor(125,139,155)); housing.setColorAt(0.62,QColor(48,59,73))
        housing.setColorAt(0.88,QColor(13,19,27)); housing.setColorAt(1.0,QColor(115,128,144))
        painter.setPen(QPen(QColor(225,235,246,170),1.4)); painter.setBrush(QBrush(housing))
        painter.drawEllipse(center,outer,outer)
        cone_radius=outer*0.78*pulse
        cone=QRadialGradient(QPointF(center.x()-cone_radius*0.24,center.y()-cone_radius*0.28),cone_radius*1.55)
        cone.setColorAt(0.0,QColor(185,198,211)); cone.setColorAt(0.25,QColor(83,98,116))
        cone.setColorAt(0.68,QColor(26,35,47)); cone.setColorAt(0.9,QColor(7,11,17)); cone.setColorAt(1.0,QColor(115,130,148))
        painter.setPen(QPen(QColor(220,230,240,135),1.1)); painter.setBrush(QBrush(cone))
        painter.drawEllipse(center,cone_radius,cone_radius)
        dust=QRadialGradient(center,cone_radius*0.34)
        dust.setColorAt(0.0,QColor(225,234,244)); dust.setColorAt(0.45,QColor(98,115,135)); dust.setColorAt(1.0,QColor(25,34,46))
        painter.setBrush(QBrush(dust)); painter.setPen(QPen(QColor(235,242,250,125),1))
        painter.drawEllipse(center,cone_radius*0.31,cone_radius*0.31)
        for i in range(24):
            angle=2*math.pi*i/24-self._phase*0.10; radius=outer*1.12
            point=QPointF(center.x()+math.cos(angle)*radius,center.y()+math.sin(angle)*radius)
            painter.setPen(Qt.NoPen); painter.setBrush(QColor(accent.red(),accent.green(),accent.blue(),int(35+treble*190)))
            painter.drawEllipse(point,1.3+treble*1.2,1.3+treble*1.2)

    def mouseDoubleClickEvent(self,event):
        if event.button() == Qt.LeftButton:
            self.double_clicked.emit()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def advance_animation(self):
        # Compatibility hook: no synthetic movement is added to real audio data.
        self.update()


class ImmersiveVisualizerWindow(QWidget):
    """Borderless fullscreen listening experience with live mode switching."""
    closed = Signal(object)
    def __init__(self,accent_color="#C7D0DC",mode="spectrum",parent=None):
        super().__init__(parent,Qt.Window|Qt.FramelessWindowHint)
        self.setObjectName("ImmersiveVisualizerWindow")
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setStyleSheet("""
            QWidget#ImmersiveVisualizerWindow {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #070A0F, stop:0.42 #202833, stop:0.58 #101720, stop:1 #05080D);
                color:#F4F7FB;
            }
            QComboBox {
                color:#F4F7FB; padding:10px 16px; min-height:22px;
                background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #7B8795,stop:0.12 #4C5867,stop:1 #171F2A);
                border:1px solid rgba(255,255,255,0.42);
                border-top:1px solid rgba(255,255,255,0.78); border-radius:14px;
            }
            QComboBox QAbstractItemView { background:#202A36; color:#F4F7FB; selection-background-color:#657487; }
        """)
        self.visualizer=NeonVisualizerWidget()
        self.visualizer.set_accent_color(accent_color)
        self.visualizer.set_mode(mode)
        self.visualizer.double_clicked.connect(self._toggle_fullscreen)
        root=QVBoxLayout(self); root.setContentsMargins(34,24,34,28); root.setSpacing(18)
        top=QHBoxLayout()
        brand=QLabel("KRAI  /  IMMERSIVE")
        brand.setStyleSheet("font-size:13px;font-weight:800;letter-spacing:3px;color:#AEBBCB;")
        top.addWidget(brand); top.addStretch()
        self.mode_combo=QComboBox()
        self.mode_combo.addItem("Spectrum","spectrum")
        self.mode_combo.addItem("Mirror Spectrum","mirror")
        self.mode_combo.addItem("Circular Orbit","circular")
        self.mode_combo.addItem("Bass Pulse","bass")
        self.mode_combo.addItem("Liquid Waves","liquid")
        self.mode_combo.addItem("Fire Pulse · Огонь","fire")
        self.mode_combo.addItem("Subwoofer · Динамик","speaker")
        self.mode_combo.setCurrentIndex(max(0,self.mode_combo.findData(mode)))
        self.mode_combo.currentIndexChanged.connect(lambda:self.visualizer.set_mode(self.mode_combo.currentData()))
        self.mode_combo.setMinimumWidth(170); top.addWidget(self.mode_combo)
        close_btn=QPushButton("✕"); close_btn.setFixedSize(42,42)
        close_btn.setStyleSheet("""
            QPushButton {
                color:#FFFFFF;
                background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #8793A1,stop:0.18 #596675,stop:0.52 #303B48,stop:1 #141B24);
                border:1px solid rgba(255,255,255,0.48);
                border-top:1px solid rgba(255,255,255,0.82);
                border-radius:21px; font-size:17px; font-weight:800;
            }
            QPushButton:hover { border-color:#FFFFFF; background:#697889; }
            QPushButton:pressed { background:#111821; }
        """)
        close_btn.clicked.connect(self.close); top.addWidget(close_btn); root.addLayout(top)
        root.addStretch(1); self.visualizer.setMinimumHeight(260); root.addWidget(self.visualizer,2)
        root.addStretch(1)
        hint=QLabel("ESC  ·  ВЫХОД ИЗ ПОЛНОЭКРАННОГО РЕЖИМА")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet("color:rgba(210,222,238,0.48);font-size:10px;letter-spacing:2px;")
        root.addWidget(hint); self.setFocusPolicy(Qt.StrongFocus)
        # WindowShortcut works even when the mode selector or another child has focus.
        self._escape_shortcut = QShortcut(QKeySequence(Qt.Key_Escape), self)
        self._escape_shortcut.setContext(Qt.WindowShortcut)
        self._escape_shortcut.activated.connect(self.close)

    def set_mode(self,mode):
        self.visualizer.set_mode(mode)
        idx=self.mode_combo.findData(mode)
        if idx>=0:self.mode_combo.setCurrentIndex(idx)

    def update_bars(self,values):self.visualizer.update_bars(values)

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
        self.raise_()
        self.activateWindow()

    def mouseDoubleClickEvent(self,event):
        if event.button() == Qt.LeftButton:
            self._toggle_fullscreen()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self,event):
        if event.key()==Qt.Key_Escape:
            self.close(); event.accept(); return
        super().keyPressEvent(event)

    def closeEvent(self,event):
        self.closed.emit(self)
        super().closeEvent(event)


class MediaPosterCard(QFrame):
    play_requested = Signal(dict)
    add_playlist_requested = Signal(dict)
    change_cover_requested = Signal(dict)
    favorite_requested = Signal(dict, bool)

    def __init__(self, item: dict, parent=None):
        super().__init__(parent)
        self.item = item
        self.setFixedSize(215, 295)
        # Reuse the shared application glass tokens instead of a legacy card skin.
        self.setProperty("class", "GlassPanel")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        self.cover_lbl = QLabel()
        self.cover_lbl.setFixedSize(193, 185)
        self.cover_lbl.setAlignment(Qt.AlignCenter)
        self._load_poster()
        # Clicking the artwork or its title should play the represented item.
        self.cover_lbl.setCursor(Qt.PointingHandCursor)
        self.cover_lbl.mousePressEvent = self._on_cover_clicked
        layout.addWidget(self.cover_lbl)

        title_lbl = QLabel(item.get("title", "Без названия"))
        title_lbl.setStyleSheet("font-weight: 700; font-size: 13px; color: #FFFFFF; border: none;")
        title_lbl.setCursor(Qt.PointingHandCursor)
        title_lbl.mousePressEvent = self._on_cover_clicked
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

    def _on_cover_clicked(self, event):
        if event.button() == Qt.LeftButton:
            self.play_requested.emit(self.item)
            event.accept()
            return
        event.ignore()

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
                background-color: rgba(31, 39, 50, 242);
                border: 1px solid {border_col};
                border-top: 1px solid rgba(255,255,255,0.42);
                border-radius: 14px;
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
