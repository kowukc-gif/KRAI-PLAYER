BLACK_NEON_QSS = """
QMainWindow, QWidget#CentralRoot {
    background-color: #06050B;
    color: #F3EEFF;
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
}
QLabel, QCheckBox, QListWidget, QListWidget::item {
    color: #F3EEFF;
}
QListWidget {
    background-color: rgba(15, 11, 27, 245);
    border: 1px solid rgba(168, 85, 247, 0.30);
    border-radius: 10px;
    padding: 6px;
    selection-background-color: #6D28D9;
    selection-color: #FFFFFF;
}
QListWidget::item {
    padding: 8px 10px;
    border-radius: 6px;
}
QListWidget::item:hover {
    background-color: rgba(157, 78, 221, 0.22);
}
QListWidget::item:selected {
    background-color: rgba(126, 34, 206, 0.75);
    color: #FFFFFF;
}
QComboBox QAbstractItemView {
    background-color: #171126;
    color: #FFFFFF;
    selection-background-color: #6D28D9;
    selection-color: #FFFFFF;
    border: 1px solid #A855F7;
}
QFrame#Sidebar {
    background-color: rgba(13, 10, 24, 240);
    border-right: 1px solid rgba(168, 85, 247, 0.25);
}
QPushButton.NavBtn {
    background-color: transparent;
    color: #B6A8D9;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 11px 16px;
    text-align: left;
    font-size: 14px;
    font-weight: 600;
}
QPushButton.NavBtn:hover {
    background-color: rgba(157, 78, 221, 0.16);
    color: #FFFFFF;
    border: 1px solid rgba(192, 132, 252, 0.35);
}
QPushButton.NavBtn[active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(157, 78, 221, 0.42),
        stop:1 rgba(192, 132, 252, 0.15));
    color: #FFFFFF;
    border: 1px solid #C084FC;
}
QFrame.GlassPanel {
    background-color: rgba(18, 14, 32, 215);
    border: 1px solid rgba(168, 85, 247, 0.28);
    border-radius: 14px;
}
QPushButton.NeonPrimary {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #9333EA, stop:1 #C084FC);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 10px;
    padding: 9px 18px;
    font-weight: 700;
}
QPushButton.NeonSecondary {
    background-color: rgba(34, 24, 62, 210);
    color: #E9D5FF;
    border: 1px solid rgba(192, 132, 252, 0.45);
    border-radius: 10px;
    padding: 8px 14px;
    font-weight: 600;
}
QPushButton.TransportBtn {
    background-color: rgba(28, 20, 50, 220);
    color: #F3E8FF;
    border: 1px solid rgba(168, 85, 247, 0.35);
    border-radius: 20px;
    min-width: 40px;
    min-height: 40px;
    font-size: 16px;
    font-weight: 700;
}
QPushButton.PlayHeroBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #9D4EDD, stop:1 #E0AAFF);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.24);
    border-radius: 24px;
    min-width: 48px;
    min-height: 48px;
    font-size: 18px;
    font-weight: 900;
}
QLineEdit, QComboBox {
    background-color: rgba(20, 15, 36, 235);
    color: #F5F0FF;
    border: 1px solid rgba(168, 85, 247, 0.38);
    border-radius: 10px;
    padding: 8px 12px;
}
QSlider::groove:horizontal {
    height: 6px;
    background: rgba(55, 42, 92, 180);
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7E22CE, stop:1 #E0AAFF);
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #F3E8FF;
    border: 2px solid #A855F7;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 8px;
}
QSlider::groove:vertical {
    width: 6px;
    background: rgba(55, 42, 92, 180);
    border-radius: 3px;
}
QSlider::add-page:vertical {
    background: qlineargradient(x1:0, y1:1, x2:0, y2:0, stop:0 #7E22CE, stop:1 #E0AAFF);
    border-radius: 3px;
}
QSlider::handle:vertical {
    background: #F3E8FF;
    border: 2px solid #C084FC;
    width: 16px;
    height: 12px;
    margin: 0 -6px;
    border-radius: 6px;
}
QFrame#TransportBar {
    background-color: rgba(11, 8, 21, 248);
    border-top: 1px solid rgba(192, 132, 252, 0.35);
}
"""
