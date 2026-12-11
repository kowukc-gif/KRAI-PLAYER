PREMIUM_SILVER_QSS = """
QMainWindow, QWidget#CentralRoot {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #11151A, stop:0.52 #1B2027, stop:1 #0D1116);
    color: #E8EDF2;
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
}
QLabel, QCheckBox, QListWidget, QListWidget::item { color: #E8EDF2; }
QLabel { background: transparent; }
QLabel:disabled, QCheckBox:disabled { color: #777F89; }
QFrame#Sidebar {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #252C34, stop:0.48 #171D24, stop:1 #11161C);
    border-right: 1px solid rgba(226,235,244,0.16);
}
QFrame[class="GlassPanel"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(75,85,96,0.42), stop:0.08 rgba(47,55,64,0.78), stop:1 rgba(27,33,40,0.86));
    border: 1px solid rgba(224,233,242,0.18);
    border-top: 1px solid rgba(255,255,255,0.30);
    border-radius: 18px;
}
QFrame#TransportBar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(62,73,84,0.80), stop:0.12 rgba(34,43,53,0.78), stop:1 rgba(19,26,34,0.76));
    border-top: 1px solid rgba(239,245,250,0.26);
}
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(132,146,159,0.76), stop:0.12 rgba(83,97,111,0.72), stop:0.50 rgba(52,63,74,0.78), stop:1 rgba(35,44,54,0.82));
    color: #F5F7F9;
    border: 1px solid rgba(229,237,245,0.28);
    border-top: 1px solid rgba(255,255,255,0.48);
    border-radius: 12px;
    padding: 9px 16px;
    min-height: 20px;
    font-size: 13px;
    font-weight: 650;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(159,174,187,0.82), stop:0.5 rgba(94,109,123,0.78), stop:1 rgba(52,64,76,0.82));
    border-color: rgba(245,249,252,0.62);
    color: #FFFFFF;
}
QPushButton:pressed { background: #222A32; border-color: rgba(210,222,233,0.58); padding-top: 10px; padding-bottom: 8px; }
QPushButton:disabled { background: #252C33; color: #78818B; border-color: rgba(255,255,255,0.06); }
QPushButton:focus { border: 1px solid #DCE5ED; }
QPushButton[class="NavBtn"] {
    background: transparent; color: #B8C1CA; border: 1px solid transparent;
    border-radius: 12px; padding: 12px 15px; text-align: left; font-size: 14px; font-weight: 600;
}
QPushButton[class="NavBtn"]:hover {
    background: rgba(218,229,239,0.09); color: #FFFFFF; border: 1px solid rgba(218,229,239,0.12);
}
QPushButton[class="NavBtn"][active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(193,207,220,0.28), stop:1 rgba(111,128,145,0.12));
    color: #FFFFFF; border: 1px solid rgba(213,226,238,0.34);
}
QPushButton[class="NeonPrimary"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(244,248,251,0.94), stop:0.18 rgba(201,213,223,0.88), stop:0.52 rgba(140,155,168,0.82), stop:1 rgba(83,99,113,0.90));
    color: #151B21; border: 1px solid rgba(255,255,255,0.68);
    border-top: 1px solid #FFFFFF; border-radius: 13px; padding: 10px 18px; font-weight: 800;
}
QPushButton[class="NeonPrimary"]:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,255,255,0.98), stop:0.45 rgba(218,228,236,0.95), stop:1 rgba(130,146,159,0.94));
    border-color: #FFFFFF;
}
QPushButton[class="NeonPrimary"]:pressed { background: #788691; color: #10161B; }
QPushButton[class="NeonSecondary"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(145,160,174,0.72), stop:0.45 rgba(75,87,99,0.80), stop:1 rgba(34,43,53,0.82));
    color: #EDF2F6; border: 1px solid rgba(221,231,240,0.25);
    border-top: 1px solid rgba(255,255,255,0.35); border-radius: 12px; padding: 9px 15px; font-weight: 650;
}
QPushButton[class="NeonSecondary"]:hover { background: #687581; border-color: rgba(239,246,251,0.58); }
QPushButton[class="TransportBtn"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(150,165,178,0.84), stop:0.16 rgba(86,102,116,0.79), stop:0.52 rgba(51,63,75,0.82), stop:1 rgba(28,38,48,0.86));
    color: #F7F9FA; border: 1px solid rgba(229,238,245,0.32);
    border-top: 1px solid rgba(255,255,255,0.55); border-radius: 22px;
    min-width: 42px; min-height: 42px; padding: 2px; font-size: 17px; font-weight: 700;
}
QPushButton[class="TransportBtn"]:hover { background: rgba(167,184,198,0.92); border-color: #EAF0F5; color: #10161C; }
QPushButton[class="TransportBtn"]:pressed { background: rgba(18,25,32,0.92); color: #FFFFFF; }
QPushButton[class="TransportBtn"]:checked { background: rgba(166,184,198,0.30); border-color: rgba(239,247,252,0.72); }
QPushButton[class="PlayHeroBtn"] {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,255,255,0.97), stop:0.22 rgba(218,228,236,0.92), stop:0.58 rgba(154,170,183,0.88), stop:1 rgba(92,109,123,0.92));
    color: #172029; border: 1px solid #FFFFFF; border-top: 1px solid #FFFFFF;
    border-radius: 26px; min-width: 52px; min-height: 52px; padding: 0; font-size: 19px; font-weight: 900;
}
QPushButton[class="PlayHeroBtn"]:hover { background: #FFFFFF; }
QLineEdit, QComboBox {
    background: rgba(17,23,29,0.88); color: #EAF0F5; border: 1px solid rgba(208,220,231,0.20);
    border-top: 1px solid rgba(255,255,255,0.18); border-radius: 11px; padding: 9px 12px;
    selection-background-color: #8796A3; selection-color: #10161B;
}
QLineEdit:focus, QComboBox:focus { border: 1px solid #C7D3DE; background: #252E37; }
QLineEdit::placeholder { color: #8F9AA5; }
QComboBox QAbstractItemView {
    background: #202831; color: #EAF0F5; selection-background-color: #687784;
    selection-color: #FFFFFF; border: 1px solid rgba(222,233,242,0.25); outline: 0;
}
QListWidget {
    background: rgba(15,21,27,0.76); color: #E8EDF2; border: 1px solid rgba(211,223,234,0.14);
    border-radius: 14px; padding: 7px; selection-background-color: #586875; selection-color: #FFFFFF;
}
QListWidget::item { color: #E8EDF2; padding: 9px 11px; border-radius: 8px; }
QListWidget::item:hover { background: rgba(222,233,242,0.08); }
QListWidget::item:selected { background: rgba(125,143,159,0.72); color: #FFFFFF; }
QSlider::groove:horizontal { height: 5px; background: #3D4852; border-radius: 3px; }
QSlider::sub-page:horizontal { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8493A0, stop:1 #E5EBF0); border-radius: 3px; }
QSlider::handle:horizontal { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #FFFFFF, stop:1 #AEBBC6); border: 1px solid #F7FAFC; width: 14px; height: 14px; margin: -6px 0; border-radius: 8px; }
QSlider::groove:vertical { width: 5px; background: #3D4852; border-radius: 3px; }
QSlider::add-page:vertical { background: #8493A0; border-radius: 3px; }
QSlider::handle:vertical { background: #E9EEF2; border: 1px solid #FFFFFF; width: 14px; height: 14px; margin: 0 -6px; border-radius: 7px; }
QCheckBox { color: #E8EDF2; spacing: 10px; }
QCheckBox::indicator { width: 18px; height: 18px; border-radius: 5px; background: #29323B; border: 1px solid #82909C; }
QCheckBox::indicator:checked { background: #AEBBC6; border: 1px solid #F4F7F9; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 3px; }
QScrollBar::handle:vertical { background: rgba(190,203,214,0.38); border-radius: 5px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: rgba(218,230,240,0.68); }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: transparent; height: 10px; }
QScrollBar::handle:horizontal { background: rgba(190,203,214,0.38); border-radius: 5px; min-width: 28px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QMenu { background: #202831; color: #EAF0F5; border: 1px solid rgba(218,230,240,0.28); border-radius: 10px; padding: 6px; }
QMenu::item { padding: 8px 26px 8px 12px; border-radius: 6px; }
QMenu::item:selected { background: #687784; color: #FFFFFF; }
QMenu::item:disabled { color: #7D8994; }
QMenu::separator { height: 1px; background: #4B5863; margin: 5px 8px; }
QToolTip { background: #252F38; color: #F5F8FA; border: 1px solid rgba(218,230,240,0.40); border-radius: 7px; padding: 6px 8px; }
"""
# Keep the old symbol as a compatibility alias for existing imports.
BLACK_NEON_QSS = PREMIUM_SILVER_QSS
