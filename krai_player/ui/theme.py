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
    background: #080A0F;
    color: #F5F7FA;
    font-family: "Segoe UI", "Arial", sans-serif;
    font-size: 13px;
}}
QWidget {{ selection-background-color: {p['selection']}; selection-color: #FFFFFF; }}
QFrame#Sidebar {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #101217, stop:1 #171B22);
    border-right: 1px solid rgba(255,255,255,0.075);
}}
QFrame#TransportBar {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 rgba(37,42,51,248), stop:1 rgba(18,21,28,252));
    border-top: 1px solid rgba(255,255,255,0.16);
}}
QFrame.GlassPanel {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 rgba(42,47,57,238), stop:0.52 rgba(27,31,39,246), stop:1 rgba(18,21,28,250));
    border: 1px solid rgba(255,255,255,0.105);
    border-top: 1px solid rgba(255,255,255,0.19);
    border-radius: 20px;
}}
QPushButton {{
    color: #F5F7FA;
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #414854, stop:0.48 #303640, stop:1 #232831);
    border: 1px solid rgba(255,255,255,0.13);
    border-top: 1px solid rgba(255,255,255,0.24);
    border-radius: 14px;
    padding: 9px 16px;
    font-weight: 650;
}}
QPushButton:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #59616E,stop:1 #343B47);
    border: 1px solid {p['accent_bright']};
}}
QPushButton:pressed {{ background: #171B22; border: 1px solid {p['accent']}; }}
QPushButton:disabled {{ color: #727A86; background: #20242C; border-color: #303640; }}
QPushButton:focus, QComboBox:focus, QLineEdit:focus, QSlider:focus, QListWidget:focus {{
    outline: none; border: 1px solid {p['accent_bright']};
}}
QPushButton.NavBtn {{
    background: transparent; border: 1px solid transparent; border-radius: 14px;
    color: #AEB6C2; padding: 12px 16px; text-align: left;
    font-size: 14px; font-weight: 600;
}}
QPushButton.NavBtn:hover {{
    background: rgba(255,255,255,0.065); border: 1px solid rgba(255,255,255,0.075);
    color: #FFFFFF;
}}
QPushButton.NavBtn[active="true"] {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 {p['glow']}, stop:1 rgba(255,255,255,0.035));
    border: 1px solid {p['accent']}; color: #FFFFFF;
}}
QPushButton.NeonPrimary {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 {p['accent_bright']}, stop:0.48 {p['accent']}, stop:1 {p['accent_deep']});
    color: #FFFFFF; border: 1px solid rgba(255,255,255,0.48);
    border-top: 1px solid rgba(255,255,255,0.72); border-radius: 15px;
    padding: 10px 19px; font-weight: 750;
}}
QPushButton.NeonPrimary:hover {{ border-color: #FFFFFF; }}
QPushButton.NeonPrimary:pressed {{ background: {p['accent_deep']}; }}
QPushButton.NeonSecondary {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #414854,stop:1 #252B34);
    color: #E8ECF2; border: 1px solid rgba(255,255,255,0.12);
    border-top: 1px solid rgba(255,255,255,0.19); border-radius: 13px;
    padding: 8px 15px; font-weight: 650;
}}
QPushButton.NeonSecondary:hover {{ background: #4A5360; border-color: {p['accent']}; }}
QPushButton.TransportBtn {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #59616D,stop:1 #252B34);
    color: #FFFFFF; border: 1px solid rgba(255,255,255,0.17);
    border-top: 1px solid rgba(255,255,255,0.30); border-radius: 24px;
    min-width: 46px; min-height: 46px; font-size: 17px; font-weight: 750;
}}
QPushButton.TransportBtn:hover {{ border-color: {p['accent_bright']}; background: #65707E; }}
QPushButton.PlayHeroBtn {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #FFFFFF, stop:0.44 {p['accent']}, stop:1 {p['accent_deep']});
    color: #FFFFFF; border: 1px solid rgba(255,255,255,0.78);
    border-radius: 29px; min-width: 58px; min-height: 58px; font-size: 20px; font-weight: 900;
}}
QLineEdit, QComboBox, QListWidget, QKeySequenceEdit {{
    background: rgba(13,16,22,238); color: #F5F7FA;
    border: 1px solid rgba(255,255,255,0.105); border-radius: 13px; padding: 9px 12px;
}}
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
QMenu {{ background: #1B2029; color: #F5F7FA; border: 1px solid #596575; padding: 6px; }}
QMenu::item {{ padding: 9px 28px; border-radius: 7px; }}
QMenu::item:selected {{ background: {p['selection']}; }}
QToolTip {{ background: #252D38; color: #FFFFFF; border: 1px solid {p['accent']}; padding: 6px; }}
QScrollBar:vertical {{ background: transparent; width: 9px; margin: 3px; }}
QScrollBar::handle:vertical {{ background: rgba(190,205,224,0.32); border-radius: 4px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: {p['accent']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QLabel {{ color: #EDF1F6; }}
"""
# Compatibility export used by older imports.
BLACK_NEON_QSS = get_theme_stylesheet("silver_glass")
