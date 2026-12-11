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
    """Build the same premium glass UI with a selected accent palette."""
    p = get_theme_palette(name)
    return f"""
QMainWindow, QWidget#CentralRoot {{
    background: #090D14;
    color: #F4F7FB;
    font-family: "Segoe UI", "Arial", sans-serif;
    font-size: 13px;
}}
QWidget {{ selection-background-color: {p['selection']}; selection-color: #FFFFFF; }}
QFrame#Sidebar {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #101722,stop:1 #151E2B);
    border-right: 1px solid rgba(220,230,242,0.16);
}}
QFrame#TransportBar {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #1C2634,stop:1 #111923);
    border-top: 1px solid rgba(231,239,249,0.24);
}}
QFrame.GlassPanel {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 rgba(43,54,69,238),stop:0.48 rgba(25,34,47,246),stop:1 rgba(17,25,36,250));
    border: 1px solid rgba(221,232,245,0.20);
    border-top: 1px solid rgba(255,255,255,0.34);
    border-radius: 18px;
}}
QPushButton {{
    color: #F4F7FB;
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #465366,stop:0.48 #303C4D,stop:1 #202B3A);
    border: 1px solid rgba(226,236,248,0.22);
    border-top: 1px solid rgba(255,255,255,0.38);
    border-radius: 12px;
    padding: 9px 15px;
    font-weight: 650;
}}
QPushButton:hover {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #65758B,stop:1 #39485C);
    border: 1px solid {p['accent_bright']};
    color: #FFFFFF;
}}
QPushButton:pressed {{ background: #172230; border: 1px solid {p['accent']}; padding-top: 10px; padding-bottom: 8px; }}
QPushButton:disabled {{ color: #7F8997; background: #202A37; border-color: #303B49; }}
QPushButton:focus, QComboBox:focus, QLineEdit:focus, QSlider:focus, QListWidget:focus {{
    outline: none; border: 1px solid {p['accent_bright']};
}}
QPushButton.NavBtn {{
    background: transparent; border: 1px solid transparent; border-radius: 13px;
    color: #C0CAD7; padding: 12px 16px; text-align: left; font-size: 14px; font-weight: 600;
}}
QPushButton.NavBtn:hover {{
    background: rgba(210,222,238,0.10); border: 1px solid rgba(220,232,246,0.22); color: #FFFFFF;
}}
QPushButton.NavBtn[active="true"] {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 {p['glow']},stop:1 rgba(70,86,106,0.30));
    border: 1px solid {p['accent']}; color: #FFFFFF;
}}
QPushButton.NeonPrimary {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 {p['accent_bright']},stop:0.46 {p['accent']},stop:1 {p['accent_deep']});
    color: #FFFFFF; border: 1px solid rgba(255,255,255,0.62);
    border-top: 1px solid rgba(255,255,255,0.88); border-radius: 13px;
    padding: 10px 19px; font-weight: 750;
}}
QPushButton.NeonPrimary:hover {{ border-color: #FFFFFF; }}
QPushButton.NeonPrimary:pressed {{ background: {p['accent_deep']}; padding-top: 11px; padding-bottom: 9px; }}
QPushButton.NeonSecondary {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #4A5666,stop:1 #293544);
    color: #EAF0F7; border: 1px solid rgba(222,233,246,0.24);
    border-top: 1px solid rgba(255,255,255,0.34); border-radius: 12px;
    padding: 8px 15px; font-weight: 650;
}}
QPushButton.NeonSecondary:hover {{ background: #526174; border-color: {p['accent']}; }}
QPushButton.TransportBtn {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #596779,stop:1 #263343);
    color: #FFFFFF; border: 1px solid rgba(230,239,250,0.30);
    border-top: 1px solid rgba(255,255,255,0.48); border-radius: 23px;
    min-width: 44px; min-height: 44px; font-size: 17px; font-weight: 750;
}}
QPushButton.TransportBtn:hover {{ border-color: {p['accent_bright']}; background: #65758A; }}
QPushButton.PlayHeroBtn {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #FFFFFF,stop:0.46 {p['accent']},stop:1 {p['accent_deep']});
    color: #FFFFFF; border: 1px solid rgba(255,255,255,0.82);
    border-radius: 28px; min-width: 56px; min-height: 56px; font-size: 20px; font-weight: 900;
}}
QLineEdit, QComboBox, QListWidget, QKeySequenceEdit {{
    background: rgba(18,27,39,245); color: #F4F7FB;
    border: 1px solid rgba(210,224,240,0.22); border-radius: 11px; padding: 9px 12px;
}}
QComboBox QAbstractItemView {{ background: #1C2938; color: #F4F7FB; selection-background-color: {p['selection']}; border: 1px solid #718197; }}
QListWidget {{ padding: 7px; }}
QListWidget::item {{ padding: 9px; border-radius: 8px; }}
QListWidget::item:selected {{ background: {p['glow']}; border: 1px solid {p['accent']}; }}
QCheckBox {{ spacing: 9px; color: #EAF0F7; }}
QCheckBox::indicator {{ width: 17px; height: 17px; border-radius: 5px; border: 1px solid #8795A8; background: #202B39; }}
QCheckBox::indicator:checked {{ background: {p['accent']}; border: 1px solid {p['accent_bright']}; }}
QSlider::groove:horizontal {{ height: 7px; background: #354254; border-radius: 4px; }}
QSlider::sub-page:horizontal {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {p['accent_deep']},stop:1 {p['accent_bright']}); border-radius: 4px; }}
QSlider::handle:horizontal {{
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #FFFFFF,stop:1 #C9D3DF);
    border: 2px solid {p['accent']}; width: 16px; height: 16px; margin: -5px 0; border-radius: 9px;
}}
QSlider::groove:vertical {{ width: 7px; background: #354254; border-radius: 4px; }}
QSlider::add-page:vertical {{ background: {p['accent_deep']}; border-radius: 4px; }}
QSlider::handle:vertical {{ background: #F4F7FB; border: 2px solid {p['accent']}; width: 15px; height: 15px; margin: 0 -5px; border-radius: 8px; }}
QMenu {{ background: #1B2736; color: #F4F7FB; border: 1px solid #718197; padding: 6px; }}
QMenu::item {{ padding: 8px 26px; border-radius: 6px; }}
QMenu::item:selected {{ background: {p['selection']}; }}
QToolTip {{ background: #263547; color: #FFFFFF; border: 1px solid {p['accent']}; padding: 6px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 3px; }}
QScrollBar::handle:vertical {{ background: rgba(190,205,224,0.46); border-radius: 5px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: {p['accent']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QLabel {{ color: #EDF2F8; }}
"""

# Compatibility export used by older imports.
BLACK_NEON_QSS = get_theme_stylesheet("silver_glass")
