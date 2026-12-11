BLACK_NEON_QSS = """
QMainWindow, QWidget#CentralRoot {
    background-color: #090A10;
    color: #F5F6FC;
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
}
QLabel, QCheckBox, QListWidget, QListWidget::item {
    color: #F1F2FA;
}
QFrame#Sidebar {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #11131D, stop:1 #0B0D15);
    border-right: 1px solid rgba(255,255,255,0.07);
}
QFrame[class="GlassPanel"] {
    background-color: rgba(25, 27, 40, 225);
    border: 1px solid rgba(255,255,255,0.10);
    border-top: 1px solid rgba(255,255,255,0.17);
    border-radius: 20px;
}
QFrame#TransportBar {
    background-color: rgba(17, 19, 29, 250);
    border-top: 1px solid rgba(255,255,255,0.10);
}
QLabel {
    background: transparent;
}
QLabel:disabled, QCheckBox:disabled {
    color: #777B8D;
}
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #34384A, stop:0.48 #292D3D, stop:1 #202331);
    color: #F8F8FC;
    border: 1px solid rgba(255,255,255,0.16);
    border-top: 1px solid rgba(255,255,255,0.25);
    border-radius: 13px;
    padding: 10px 17px;
    min-height: 20px;
    font-size: 13px;
    font-weight: 650;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #454B61, stop:1 #30364A);
    border: 1px solid rgba(196,181,253,0.62);
    color: #FFFFFF;
}
QPushButton:pressed {
    background: #1B1E2B;
    border: 1px solid rgba(167,139,250,0.72);
    padding-top: 11px;
    padding-bottom: 9px;
}
QPushButton:disabled {
    background: #20222C;
    color: #747888;
    border-color: rgba(255,255,255,0.05);
}
QPushButton:focus {
    border: 1px solid #A78BFA;
}
QPushButton[class="NavBtn"] {
    background: transparent;
    color: #B9BDCC;
    border: 1px solid transparent;
    border-radius: 14px;
    padding: 12px 16px;
    text-align: left;
    font-size: 14px;
    font-weight: 600;
}
QPushButton[class="NavBtn"]:hover {
    background-color: rgba(255,255,255,0.07);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.08);
}
QPushButton[class="NavBtn"][active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(139,92,246,0.34), stop:1 rgba(99,102,241,0.14));
    color: #FFFFFF;
    border: 1px solid rgba(167,139,250,0.48);
}
QPushButton[class="NeonPrimary"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #B9A2FF, stop:0.48 #9271F4, stop:1 #7654D8);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.30);
    border-top: 1px solid rgba(255,255,255,0.55);
    border-radius: 14px;
    padding: 10px 19px;
    font-weight: 750;
}
QPushButton[class="NeonPrimary"]:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #CBB9FF, stop:1 #8968ED);
    border-color: rgba(255,255,255,0.55);
}
QPushButton[class="NeonPrimary"]:pressed {
    background: #6747C5;
}
QPushButton[class="NeonSecondary"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 rgba(75,78,101,0.96), stop:1 rgba(43,46,64,0.98));
    color: #F0EDFF;
    border: 1px solid rgba(255,255,255,0.15);
    border-top: 1px solid rgba(255,255,255,0.24);
    border-radius: 13px;
    padding: 9px 16px;
    font-weight: 650;
}
QPushButton[class="NeonSecondary"]:hover {
    background: #42465D;
    border-color: rgba(196,181,253,0.55);
}
QPushButton[class="TransportBtn"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #3A3E50, stop:1 #222635);
    color: #F5F3FF;
    border: 1px solid rgba(255,255,255,0.18);
    border-top: 1px solid rgba(255,255,255,0.30);
    border-radius: 22px;
    min-width: 42px;
    min-height: 42px;
    padding: 2px;
    font-size: 17px;
    font-weight: 700;
}
QPushButton[class="TransportBtn"]:hover {
    background: #4B5067;
    border-color: rgba(196,181,253,0.7);
}
QPushButton[class="TransportBtn"]:pressed {
    background: #202332;
}
QPushButton[class="PlayHeroBtn"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #D4C5FF, stop:0.45 #A78BFA, stop:1 #7957DF);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.48);
    border-top: 1px solid rgba(255,255,255,0.75);
    border-radius: 26px;
    min-width: 52px;
    min-height: 52px;
    padding: 0;
    font-size: 19px;
    font-weight: 900;
}
QPushButton[class="PlayHeroBtn"]:hover {
    background: #B69CFF;
}
QLineEdit, QComboBox {
    background-color: rgba(30,33,47,245);
    color: #F5F6FC;
    border: 1px solid rgba(255,255,255,0.13);
    border-radius: 12px;
    padding: 9px 12px;
    selection-background-color: #7557D8;
    selection-color: #FFFFFF;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #A78BFA;
    background-color: #25283A;
}
QLineEdit::placeholder {
    color: #9297AA;
}
QComboBox QAbstractItemView {
    background-color: #202334;
    color: #F5F6FC;
    selection-background-color: #6550B8;
    selection-color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.18);
    outline: 0;
}
QListWidget {
    background-color: rgba(22,24,36,235);
    color: #F1F2FA;
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 15px;
    padding: 7px;
    selection-background-color: #51418C;
    selection-color: #FFFFFF;
}
QListWidget::item {
    color: #F1F2FA;
    padding: 9px 11px;
    border-radius: 9px;
}
QListWidget::item:hover {
    background-color: rgba(255,255,255,0.07);
}
QListWidget::item:selected {
    background-color: rgba(124,96,220,0.62);
    color: #FFFFFF;
}
QSlider::groove:horizontal {
    height: 5px;
    background: #3A3D4D;
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8064E8, stop:1 #C4B5FD);
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #FFFFFF;
    border: 2px solid #A78BFA;
    width: 14px;
    height: 14px;
    margin: -6px 0;
    border-radius: 8px;
}
QSlider::groove:vertical {
    width: 5px;
    background: #3A3D4D;
    border-radius: 3px;
}
QSlider::add-page:vertical {
    background: #8064E8;
    border-radius: 3px;
}
QSlider::handle:vertical {
    background: #FFFFFF;
    border: 2px solid #A78BFA;
    width: 14px;
    height: 14px;
    margin: 0 -6px;
    border-radius: 7px;
}
QCheckBox {
    color: #F1F2FA;
    spacing: 10px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 6px;
    background: #292D3D;
    border: 1px solid #666B82;
}
QCheckBox::indicator:checked {
    background: #8064E8;
    border: 1px solid #C4B5FD;
}
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 3px;
}
QScrollBar::handle:vertical {
    background: rgba(180,184,205,0.35);
    border-radius: 5px;
    min-height: 28px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(196,181,253,0.65);
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    background: transparent;
    height: 10px;
}
QScrollBar::handle:horizontal {
    background: rgba(180,184,205,0.35);
    border-radius: 5px;
    min-width: 28px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}
QToolTip {
    background: #242738;
    color: #FFFFFF;
    border: 1px solid rgba(196,181,253,0.45);
    border-radius: 7px;
    padding: 6px 8px;
}
"""