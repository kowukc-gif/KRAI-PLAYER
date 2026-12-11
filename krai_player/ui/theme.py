BLACK_NEON_QSS = """
QMainWindow, QWidget#CentralRoot {
    background-color: #06050B;
    color: #F3EEFF;
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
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
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 10px;
    padding: 9px 18px;
    font-weight: 700;
}
QPushButton.NeonPrimary:hover { border: 1px solid #E9D5FF; }
QPushButton.NeonPrimary:pressed { background: #7E22CE; }
QPushButton.NeonSecondary {
    background-color: rgba(34, 24, 62, 210);
    color: #E9D5FF;
    border: 1px solid rgba(192, 132, 252, 0.45);
    border-radius: 10px;
    padding: 8px 14px;
    font-weight: 600;
}
QPushButton.NeonSecondary:hover { background-color: rgba(88, 52, 145, 230); border-color: #D8B4FE; }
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
    border: 1px solid rgba(255, 255, 255, 0.18);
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

THEME_NAMES = {
    "black_neon": "Black Neon",
    "ocean_neon": "Ocean Neon",
    "crimson_neon": "Crimson Neon",
}


def get_theme_stylesheet(name: str = "black_neon") -> str:
    """Return a built-in color theme while preserving the same readable layout."""
    if name == "black_neon":
        return BLACK_NEON_QSS

    palettes = {
        "ocean_neon": {
            "#A855F7": "#06B6D4", "#C084FC": "#67E8F9",
            "#9333EA": "#0891B2", "#9D4EDD": "#0E7490",
            "#E0AAFF": "#A5F3FC", "#7E22CE": "#155E75",
            "#B6A8D9": "#A5DCE8", "#B794F4": "#7DD3FC",
            "#E9D5FF": "#CFFAFE", "#D8B4FE": "#A5F3FC",
            "rgba(168, 85, 247": "rgba(6, 182, 212",
            "rgba(157, 78, 221": "rgba(14, 116, 144",
            "rgba(192, 132, 252": "rgba(103, 232, 249",
            "rgba(55, 42, 92": "rgba(22, 78, 99",
        },
        "crimson_neon": {
            "#A855F7": "#E11D48", "#C084FC": "#FDA4AF",
            "#9333EA": "#BE123C", "#9D4EDD": "#9F1239",
            "#E0AAFF": "#FECDD3", "#7E22CE": "#881337",
            "#B6A8D9": "#E7B8C2", "#B794F4": "#FDA4AF",
            "#E9D5FF": "#FFE4E6", "#D8B4FE": "#FECDD3",
            "rgba(168, 85, 247": "rgba(225, 29, 72",
            "rgba(157, 78, 221": "rgba(159, 18, 57",
            "rgba(192, 132, 252": "rgba(253, 164, 175",
            "rgba(55, 42, 92": "rgba(76, 20, 38",
        },
    }
    stylesheet = BLACK_NEON_QSS
    for source, target in palettes.get(name, {}).items():
        stylesheet = stylesheet.replace(source, target)
    return stylesheet
