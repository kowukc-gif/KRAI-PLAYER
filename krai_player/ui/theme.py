"""KRAI PLAYER — Apple Glass / Silver theme system.

Five interchangeable accent palettes share one high-contrast glass interface.
Legacy theme IDs are normalized to the new palette IDs for backward compatibility.
"""

THEME_NAMES = {
    "silver_glass": "Silver — Серебристая",
    "blue_glass": "Blue — Синяя",
    "purple_glass": "Purple — Фиолетовая",
    "red_glass": "Red — Красная",
    "emerald_glass": "Emerald — Изумрудная",
}

LEGACY_THEME_ALIASES = {
    "black_neon": "silver_glass",
    "ocean_neon": "blue_glass",
    "crimson_neon": "red_glass",
    "amber_glass": "silver_glass",
}

THEME_PALETTES = {
    "silver_glass": {
        "accent": "#C7D0DC",
        "accent_bright": "#F3F6FA",
        "accent_soft": "#8795A8",
        "accent_deep": "#566273",
        "selection": "#566273",
        "glow": "rgba(211, 222, 236, 0.42)",
    },
    "blue_glass": {
        "accent": "#258BFF",
        "accent_bright": "#8CC8FF",
        "accent_soft": "#4D9EEB",
        "accent_deep": "#155AA8",
        "selection": "#155AA8",
        "glow": "rgba(37, 139, 255, 0.42)",
    },
    "purple_glass": {
        "accent": "#9B78F2",
        "accent_bright": "#C8B5FF",
        "accent_soft": "#9878D8",
        "accent_deep": "#6545A8",
        "selection": "#6545A8",
        "glow": "rgba(155, 120, 242, 0.42)",
    },
    "red_glass": {
        "accent": "#E0525D",
        "accent_bright": "#FF9AA1",
        "accent_soft": "#D45C68",
        "accent_deep": "#96343E",
        "selection": "#96343E",
        "glow": "rgba(224, 82, 93, 0.40)",
    },
    "emerald_glass": {
        "accent": "#28B985",
        "accent_bright": "#8DE8C2",
        "accent_soft": "#43B58D",
        "accent_deep": "#176F54",
        "selection": "#176F54",
        "glow": "rgba(40, 185, 133, 0.40)",
    },
}


def normalize_theme_name(name: str | None) -> str:
    """Resolve old saved theme IDs and unknown values safely."""
    if name in THEME_NAMES:
        return name
    return LEGACY_THEME_ALIASES.get(name, "silver_glass")


def get_theme_palette(name: str = "silver_glass") -> dict:
    return dict(THEME_PALETTES[normalize_theme_name(name)])


def get_theme_stylesheet(name: str = "silver_glass") -> str:
    """Premium Apple-inspired glass interface with five coordinated accent palettes."""
    p = get_theme_palette(name)
    return f"""
QMainWindow, QWidget#CentralRoot {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #090C11,stop:0.48 #151A22,stop:1 #080B10);
    color: #F5F7FA;
    font-family: "Segoe UI Variable", "Segoe UI", "Arial", sans-serif;
    font-size: 13px;
}}
QDialog, QMessageBox {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #252C36,stop:1 #11161E); color: #F5F7FA; }}
QGroupBox {{ color:#E8EDF4; font-weight:700; border:1px solid rgba(220,230,242,0.17); border-top:1px solid rgba(255,255,255,0.27); border-radius:15px; margin-top:13px; padding:14px 10px 10px; }}
QGroupBox::title {{ subcontrol-origin:margin; left:14px; padding:0 7px; color:#DCE4EF; }}
QTabWidget::pane {{ background:rgba(22,28,37,218); border:1px solid rgba(220,230,242,0.18); border-radius:13px; }}
QTabBar::tab {{ color:#AEB9C8; background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #303946,stop:1 #1B222C); border:1px solid rgba(255,255,255,0.12); padding:9px 17px; margin-right:4px; border-top-left-radius:10px; border-top-right-radius:10px; }}
QTabBar::tab:selected {{ color:#FFFFFF; background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #687586,stop:1 #303B49); border-color:{p['accent_bright']}; }}
QToolButton {{ color:#E9EEF5; background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #505B69,stop:0.5 #303A47,stop:1 #1B232E); border:1px solid rgba(255,255,255,0.22); border-top:1px solid rgba(255,255,255,0.48); border-radius:10px; padding:7px 11px; }}
QToolButton:hover {{ border-color:{p['accent_bright']}; background:#596777; }}
QToolButton:pressed {{ background:#151B24; }}
QWidget {{ selection-background-color: {p['selection']}; selection-color: #FFFFFF; }}
QFrame#Sidebar {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 rgba(13,17,24,226), stop:1 rgba(25,31,41,210));
    border-right: 1px solid rgba(235,242,250,0.13);
}}
QFrame#TransportBar {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 rgba(116,128,143,238), stop:0.035 rgba(70,81,96,238),
        stop:0.10 rgba(43,52,65,242), stop:0.52 rgba(27,34,44,246),
        stop:1 rgba(12,17,24,250));
    border-top: 1px solid rgba(255,255,255,0.58);
    border-bottom: 1px solid rgba(0,0,0,0.72);
}}
QFrame[class="GlassPanel"] {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 rgba(91,103,119,190), stop:0.12 rgba(48,57,70,178), stop:0.56 rgba(28,35,46,190), stop:1 rgba(17,22,30,205));
    border: 1px solid rgba(226,236,248,0.20);
    border-top: 1px solid rgba(255,255,255,0.38);
    border-bottom: 1px solid rgba(0,0,0,0.38);
    border-radius: 20px;
}}
QPushButton {{
    color: #F5F7FA;
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #AEB8C5, stop:0.08 #7C8999, stop:0.24 #566273, stop:0.52 #3B4655, stop:0.54 #303A48, stop:1 #202936);
    border: 1px solid rgba(231,239,249,0.30);
    border-top: 1px solid rgba(255,255,255,0.76);
    border-bottom: 1px solid rgba(0,0,0,0.58);
    border-radius: 13px;
    padding: 9px 16px;
    font-weight: 650;
}}
QPushButton:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #C4CEDA,stop:0.35 #718094,stop:1 #303B49);
    border: 1px solid {p['accent_bright']};
}}
QPushButton:pressed {{ background: #171B22; border: 1px solid {p['accent']}; }}
QPushButton:disabled {{ color: #727A86; background: #20242C; border-color: #303640; }}
QPushButton:focus, QComboBox:focus, QLineEdit:focus, QSlider:focus, QListWidget:focus {{
    outline: none; border: 1px solid {p['accent_bright']};
}}
QPushButton[class="NavBtn"] {{
    background: transparent; border: 1px solid transparent; border-radius: 14px;
    color: #AEB6C2; padding: 12px 16px; text-align: left;
    font-size: 14px; font-weight: 600;
}}
QPushButton[class="NavBtn"]:hover {{
    background: rgba(255,255,255,0.065); border: 1px solid rgba(255,255,255,0.075);
    color: #FFFFFF;
}}
QPushButton[class="NavBtn"][active="true"] {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 {p['glow']}, stop:1 rgba(255,255,255,0.035));
    border: 1px solid {p['accent']}; color: #FFFFFF;
}}
QPushButton[class="NeonPrimary"] {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 {p['accent_bright']}, stop:0.48 {p['accent']}, stop:1 {p['accent_deep']});
    color: #FFFFFF; border: 1px solid rgba(255,255,255,0.48);
    border-top: 1px solid rgba(255,255,255,0.72); border-radius: 15px;
    padding: 10px 19px; font-weight: 750;
}}
QPushButton[class="NeonPrimary"]:hover {{ border-color: #FFFFFF; }}
QPushButton[class="NeonPrimary"]:pressed {{ background: {p['accent_deep']}; }}
QPushButton[class="NeonSecondary"] {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #778392,stop:0.16 #4B5665,stop:1 #252E3A);
    color: #E8ECF2; border: 1px solid rgba(255,255,255,0.12);
    border-top: 1px solid rgba(255,255,255,0.19); border-radius: 13px;
    padding: 8px 15px; font-weight: 650;
}}
QPushButton[class="NeonSecondary"]:hover {{ background: #4A5360; border-color: {p['accent']}; }}
QPushButton[class="TransportBtn"] {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #DCE2E9, stop:0.10 #9AA5B2, stop:0.48 #596574, stop:0.52 #46515F, stop:1 #252E39);
    color: #F8FAFC;
    border: 1px solid rgba(238,245,253,0.42);
    border-top: 1px solid rgba(255,255,255,0.82);
    border-bottom: 1px solid rgba(0,0,0,0.72);
    border-radius: 23px;
    min-width: 44px; min-height: 44px; max-width: 44px; max-height: 44px;
    padding: 0; font-size: 17px; font-weight: 800;
}}
QPushButton[class="TransportBtn"]:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #F5F8FC, stop:0.42 #AAB5C2, stop:1 #3A4655);
    border-color: {p['accent_bright']};
}}
QPushButton[class="TransportBtn"]:pressed {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #303946,stop:1 #778493);
    border-top-color: rgba(0,0,0,0.65);
}}
QPushButton#RepeatModeButton:checked {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #FFFFFF, stop:0.18 #E2E8EF, stop:0.48 #AAB5C2,
        stop:0.53 #788594, stop:1 #35404D);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.96);
    border-top: 2px solid #FFFFFF;
    border-bottom: 2px solid #202833;
}}
QPushButton#RepeatModeButton:checked:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #FFFFFF, stop:0.35 #F1F5F9, stop:1 #657283);
}}
QPushButton#RepeatModeButton[repeatMode="one"] {{
    color: #FFFFFF;
    font-size: 15px;
}}
QPushButton[class="PlayHeroBtn"] {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #FFFFFF, stop:0.12 #E7ECF2, stop:0.46 #AAB5C2,
        stop:0.52 #7C8998, stop:1 #3B4654);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.92);
    border-top: 2px solid #FFFFFF;
    border-bottom: 2px solid #202833;
    border-radius: 29px;
    min-width: 58px; min-height: 58px; max-width: 58px; max-height: 58px;
    padding: 0; font-size: 21px; font-weight: 900;
}}
QPushButton[class="PlayHeroBtn"]:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #FFFFFF, stop:0.30 #F0F4F8, stop:1 #657283);
    border-color: {p['accent_bright']};
}}
QPushButton[class="PlayHeroBtn"]:pressed {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #657181,stop:1 #D5DCE5);
    border-top-color: #394351;
}}
QPushButton[class="TimeCodeBtn"] {{
    background: transparent; color: #DCE4ED; border: none;
    padding: 3px 7px; min-width: 48px; font-family: "Segoe UI", sans-serif;
    font-size: 11px; font-weight: 700;
}}
QPushButton[class="TimeCodeBtn"]:hover {{ color: #FFFFFF; }}
QSlider#SeekSlider::groove:horizontal {{
    height: 7px; background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #10151D,stop:1 #394351);
    border: 1px solid rgba(226,236,248,0.24); border-radius: 4px;
}}
QSlider#SeekSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #667486,stop:0.55 #DCE4ED,stop:1 #FFFFFF);
    border-radius: 4px;
}}
QSlider#SeekSlider::handle:horizontal {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #FFFFFF,stop:0.45 #D6DDE6,stop:1 #778493);
    border: 1px solid #FFFFFF; width: 14px; height: 14px; margin: -5px 0; border-radius: 8px;
}}
QSlider#VolumeSlider::groove:horizontal {{
    height: 5px; background: #252D38; border: 1px solid rgba(255,255,255,0.16); border-radius: 3px;
}}
QSlider#VolumeSlider::sub-page:horizontal {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #758395,stop:1 #E8EEF5); border-radius: 3px; }}
QSlider#VolumeSlider::handle:horizontal {{ background: #E8EDF4; border: 1px solid #FFFFFF; width: 11px; height: 11px; margin: -4px 0; border-radius: 7px; }}
QLineEdit, QComboBox, QListWidget, QKeySequenceEdit, QSpinBox, QDoubleSpinBox, QTextEdit, QPlainTextEdit {{
    background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 rgba(9,14,21,218),stop:1 rgba(35,44,57,205)); color:#F5F7FA;
    border:1px solid rgba(210,224,241,0.20); border-top:1px solid rgba(255,255,255,0.16); border-radius:12px; padding:9px 12px;
}}
QComboBox::drop-down {{ border:none; width:28px; }}
QComboBox QAbstractItemView {{
    background: #202630; color: #F5F7FA; selection-background-color: {p['selection']};
    border: 1px solid #596575; border-radius: 8px;
}}
QListWidget {{ padding: 8px; }}
QListWidget::item {{ padding: 10px; border-radius: 9px; }}
QListWidget::item:selected {{ background: {p['glow']}; border: 1px solid {p['accent']}; }}
QCheckBox {{ spacing: 9px; color: #DCE2EA; }}
QCheckBox::indicator {{ width: 17px; height: 17px; border-radius: 6px; border: 1px solid #7D8795; background: #242A34; }}
QCheckBox::indicator:checked {{ background: {p['accent']}; border: 1px solid {p['accent_bright']}; }}
QSlider::groove:horizontal {{ height: 6px; background: #353C47; border-radius: 3px; }}
QSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {p['accent_deep']},stop:1 {p['accent_bright']});
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #FFFFFF,stop:1 #C9D0DA);
    border: 2px solid {p['accent']}; width: 15px; height: 15px; margin: -5px 0; border-radius: 9px;
}}
QSlider::groove:vertical {{ width: 6px; background: #353C47; border-radius: 3px; }}
QSlider::add-page:vertical {{ background: {p['accent_deep']}; border-radius: 3px; }}
QSlider::handle:vertical {{ background: #F5F7FA; border: 2px solid {p['accent']}; width: 14px; height: 14px; margin: 0 -5px; border-radius: 8px; }}
QMenu {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #303946,stop:0.48 #202833,stop:1 #141A23); color:#F5F7FA; border:1px solid rgba(225,235,247,0.42); border-top:1px solid rgba(255,255,255,0.58); padding:7px; border-radius:12px; }}
QMenu::item {{ padding:10px 34px 10px 14px; margin:2px; border-radius:7px; }}
QMenu::item:selected {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {p['selection']},stop:1 #687587); color:#FFFFFF; }}
QMenu::separator {{ height:1px; background:rgba(220,230,242,0.18); margin:5px 10px; }}
QToolTip {{ background: #252D38; color: #FFFFFF; border: 1px solid {p['accent']}; padding: 6px; }}
QScrollBar:vertical {{ background: transparent; width: 9px; margin: 3px; }}
QScrollBar::handle:vertical {{ background: rgba(190,205,224,0.32); border-radius: 4px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: {p['accent']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QLabel {{ color: #EDF1F6; }}
"""
# Compatibility export used by older imports.
BLACK_NEON_QSS = get_theme_stylesheet("silver_glass")
