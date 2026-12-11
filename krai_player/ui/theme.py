"""KRAI PLAYER Premium Glass theme system.

All built-in themes share the same component geometry and interaction states.
Only the accent palette changes, so switching skins never changes behavior.
"""

PREMIUM_GLASS_QSS = """
QMainWindow, QWidget#CentralRoot { background-color: #100E16; color: #F4F0FA; font-family: "Segoe UI", sans-serif; font-size: 13px; }
QWidget { selection-background-color: #7655AD; selection-color: #FFFFFF; }
QFrame#Sidebar { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #17141F,stop:1 #1D1928); border-right: 1px solid rgba(220,205,255,0.10); }
QFrame#TransportBar { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #211D2B,stop:1 #17141F); border-top: 1px solid rgba(221,207,250,0.18); }
QFrame.GlassPanel { background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(48,41,62,245),stop:0.48 rgba(31,27,41,248),stop:1 rgba(23,20,32,250)); border: 1px solid rgba(221,207,250,0.17); border-top: 1px solid rgba(255,255,255,0.23); border-radius: 18px; }
QPushButton { color: #F4F0FA; background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #393344,stop:0.48 #2C2737,stop:1 #211D2B); border: 1px solid rgba(235,225,255,0.16); border-top: 1px solid rgba(255,255,255,0.25); border-radius: 12px; padding: 9px 15px; font-weight: 650; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #514465,stop:1 #342A45); border: 1px solid rgba(203,174,255,0.62); color: #FFFFFF; }
QPushButton:pressed { background: #211B2C; border: 1px solid rgba(176,143,235,0.48); padding-top: 10px; padding-bottom: 8px; }
QPushButton:disabled { color: #777180; background: #211F27; border-color: #302C38; }
QPushButton:focus, QComboBox:focus, QLineEdit:focus, QSlider:focus { outline: none; border-color: #B99BEF; }
QPushButton.NavBtn { background: transparent; border: 1px solid transparent; border-radius: 13px; color: #BDB5CC; padding: 12px 16px; text-align: left; font-size: 14px; font-weight: 600; }
QPushButton.NavBtn:hover { background: rgba(151,119,207,0.13); border: 1px solid rgba(190,164,238,0.22); color: #FFFFFF; }
QPushButton.NavBtn[active="true"] { background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(133,96,190,0.40),stop:1 rgba(77,61,105,0.26)); border: 1px solid rgba(199,174,245,0.42); color: #FFFFFF; }
QPushButton.NeonPrimary { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #B99BEF,stop:0.46 #8664C2,stop:1 #65469E); color: #FFFFFF; border: 1px solid rgba(237,224,255,0.54); border-top: 1px solid rgba(255,255,255,0.78); border-radius: 13px; padding: 10px 19px; font-weight: 750; }
QPushButton.NeonPrimary:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #D0B9FF,stop:1 #7958B6); border-color: #E2D2FF; }
QPushButton.NeonPrimary:pressed { background: #5C4389; padding-top: 11px; padding-bottom: 9px; }
QPushButton.NeonSecondary { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #454050,stop:1 #2B2735); color: #E9E1F7; border: 1px solid rgba(218,203,244,0.22); border-top: 1px solid rgba(255,255,255,0.25); border-radius: 12px; padding: 8px 15px; font-weight: 650; }
QPushButton.NeonSecondary:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #5A506A,stop:1 #393044); border-color: rgba(211,190,247,0.62); }
QPushButton.TransportBtn { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #494254,stop:1 #282330); color: #F8F4FF; border: 1px solid rgba(225,213,246,0.24); border-top: 1px solid rgba(255,255,255,0.36); border-radius: 23px; min-width: 44px; min-height: 44px; font-size: 17px; font-weight: 750; }
QPushButton.TransportBtn:hover { border-color: #BDA1EA; background: #514563; }
QPushButton.TransportBtn:pressed { background: #211C29; }
QPushButton.PlayHeroBtn { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #D0B9FF,stop:0.48 #9874D1,stop:1 #7351AA); color: #FFFFFF; border: 1px solid rgba(255,255,255,0.72); border-radius: 28px; min-width: 56px; min-height: 56px; font-size: 20px; font-weight: 900; }
QLineEdit, QComboBox, QListWidget, QKeySequenceEdit { background: rgba(26,23,35,245); color: #F4F0FA; border: 1px solid rgba(207,191,235,0.18); border-radius: 11px; padding: 9px 12px; }
QComboBox QAbstractItemView { background: #24202E; color: #F4F0FA; selection-background-color: #594477; border: 1px solid #5A4B70; }
QListWidget { padding: 7px; }
QListWidget::item { padding: 9px; border-radius: 8px; }
QListWidget::item:selected { background: rgba(139,108,190,0.36); }
QCheckBox { spacing: 9px; color: #EAE4F4; }
QCheckBox::indicator { width: 17px; height: 17px; border-radius: 5px; border: 1px solid rgba(207,191,235,0.48); background: #211D2B; }
QCheckBox::indicator:checked { background: #8664C2; border: 1px solid #D0B9FF; }
QSlider::groove:horizontal { height: 7px; background: #332D3E; border-radius: 4px; }
QSlider::sub-page:horizontal { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #7655AD,stop:1 #C0A5EF); border-radius: 4px; }
QSlider::handle:horizontal { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #FFFFFF,stop:1 #CFC1E7); border: 2px solid #9577C7; width: 15px; height: 15px; margin: -5px 0; border-radius: 9px; }
QSlider::groove:vertical { width: 7px; background: #332D3E; border-radius: 4px; }
QSlider::add-page:vertical { background: qlineargradient(x1:0,y1:1,x2:0,y2:0,stop:0 #7655AD,stop:1 #C0A5EF); border-radius: 4px; }
QSlider::handle:vertical { background: #F4F0FA; border: 2px solid #9577C7; width: 15px; height: 15px; margin: 0 -5px; border-radius: 8px; }
QMenu { background: #25212F; color: #F4F0FA; border: 1px solid #5C4C72; padding: 6px; }
QMenu::item { padding: 8px 26px; border-radius: 6px; }
QMenu::item:selected { background: #57436F; }
QToolTip { background: #30283D; color: #FFFFFF; border: 1px solid #8F75B5; padding: 5px; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 3px; }
QScrollBar::handle:vertical { background: rgba(174,148,216,0.45); border-radius: 5px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: rgba(195,169,238,0.72); }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""

BLACK_NEON_QSS = PREMIUM_GLASS_QSS
THEME_NAMES = {
    "black_neon": "Premium Glass",
    "ocean_neon": "Ocean Glass",
    "crimson_neon": "Crimson Glass",
    "emerald_glass": "Emerald Glass",
    "amber_glass": "Amber Glass",
}

def get_theme_stylesheet(name: str = "black_neon") -> str:
    """Return a built-in theme while preserving legacy theme identifiers."""
    replacements = {
        "ocean_neon": {
            "#9577C7": "#579DB5", "#7655AD": "#326F8A", "#C0A5EF": "#A6D8E8",
            "#8664C2": "#397F9B", "#65469E": "#285C73", "#B99BEF": "#A3D8E8",
            "#D0B9FF": "#C2ECF5", "#594477": "#285C73", "#57436F": "#285C73",
        },
        "crimson_neon": {
            "#9577C7": "#B65B70", "#7655AD": "#81384F", "#C0A5EF": "#E5A1B1",
            "#8664C2": "#9C4058", "#65469E": "#702D42", "#B99BEF": "#E5A1B1",
            "#D0B9FF": "#F4C4CF", "#594477": "#702D42", "#57436F": "#702D42",
        },
        "emerald_glass": {
            "#9577C7": "#55A88A", "#7655AD": "#286E59", "#C0A5EF": "#A5E4C8",
            "#8664C2": "#34866A", "#65469E": "#225B49", "#B99BEF": "#A5E4C8",
            "#D0B9FF": "#C8F5DE", "#594477": "#225B49", "#57436F": "#225B49",
        },
        "amber_glass": {
            "#9577C7": "#C18B45", "#7655AD": "#80551F", "#C0A5EF": "#F0D19A",
            "#8664C2": "#A8732D", "#65469E": "#70491C", "#B99BEF": "#F0D19A",
            "#D0B9FF": "#F8E5BF", "#594477": "#70491C", "#57436F": "#70491C",
        },
    }
    stylesheet = PREMIUM_GLASS_QSS
    for old, new in replacements.get(name, {}).items():
        stylesheet = stylesheet.replace(old, new)
    return stylesheet
