"""KRAI PLAYER Premium Glass visual theme."""
PREMIUM_GLASS_QSS = """
QMainWindow, QWidget#CentralRoot { background-color: #100E16; color: #F4F0FA; font-family: "Segoe UI", sans-serif; font-size: 13px; }
QWidget { selection-background-color: #7655AD; selection-color: #FFFFFF; }
QFrame#Sidebar { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #17141F,stop:1 #1D1928); border-right: 1px solid rgba(220,205,255,0.10); }
QPushButton { color: #F4F0FA; background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #393344,stop:0.48 #2C2737,stop:1 #211D2B); border: 1px solid rgba(235,225,255,0.16); border-top: 1px solid rgba(255,255,255,0.23); border-radius: 12px; padding: 9px 15px; font-weight: 650; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #514465,stop:1 #342A45); border: 1px solid rgba(203,174,255,0.58); color: #FFFFFF; }
QPushButton:pressed { background: #211B2C; border: 1px solid rgba(176,143,235,0.42); padding-top: 10px; padding-bottom: 8px; }
QPushButton:disabled { color: #777180; background: #211F27; border-color: #302C38; }
QPushButton.NavBtn { background: transparent; border: 1px solid transparent; border-radius: 13px; color: #BDB5CC; padding: 12px 16px; text-align: left; font-size: 14px; font-weight: 600; }
QPushButton.NavBtn:hover { background: rgba(151,119,207,0.13); border: 1px solid rgba(190,164,238,0.22); color: #FFFFFF; }
QPushButton.NavBtn[active="true"] { background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(133,96,190,0.40),stop:1 rgba(77,61,105,0.26)); border: 1px solid rgba(199,174,245,0.42); color: #FFFFFF; }
QFrame.GlassPanel { background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(42,36,54,238),stop:0.55 rgba(31,27,41,245),stop:1 rgba(25,22,34,248)); border: 1px solid rgba(221,207,250,0.15); border-top: 1px solid rgba(255,255,255,0.20); border-radius: 17px; }
QPushButton.NeonPrimary { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #A98AE0,stop:0.46 #8664C2,stop:1 #65469E); color: #FFFFFF; border: 1px solid rgba(237,224,255,0.50); border-top: 1px solid rgba(255,255,255,0.72); border-radius: 13px; padding: 10px 19px; font-weight: 750; }
QPushButton.NeonPrimary:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #B99BEF,stop:1 #7958B6); border-color: #E2D2FF; }
QPushButton.NeonPrimary:pressed { background: #5C4389; padding-top: 11px; padding-bottom: 9px; }
QPushButton.NeonSecondary { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #454050,stop:1 #2B2735); color: #E9E1F7; border: 1px solid rgba(218,203,244,0.22); border-top: 1px solid rgba(255,255,255,0.23); border-radius: 12px; padding: 8px 15px; font-weight: 650; }
QPushButton.NeonSecondary:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #5A506A,stop:1 #393044); border-color: rgba(211,190,247,0.58); }
QPushButton.NeonSecondary:pressed { background: #26212F; }
QPushButton.TransportBtn { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #494254,stop:1 #282330); color: #F8F4FF; border: 1px solid rgba(225,213,246,0.24); border-top: 1px solid rgba(255,255,255,0.32); border-radius: 23px; min-width: 44px; min-height: 44px; font-size: 17px; font-weight: 750; }
QPushButton.TransportBtn:hover { border-color: #BDA1EA; background: #514563; }
QPushButton.TransportBtn:pressed { background: #211C29; }
QPushButton.PlayHeroBtn { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #C4A8F3,stop:0.48 #9874D1,stop:1 #7351AA); color: #FFFFFF; border: 1px solid rgba(255,255,255,0.68); border-radius: 28px; min-width: 56px; min-height: 56px; font-size: 20px; font-weight: 900; }
QLineEdit, QComboBox, QListWidget { background: rgba(26,23,35,245); color: #F4F0FA; border: 1px solid rgba(207,191,235,0.18); border-radius: 11px; padding: 9px 12px; }
QLineEdit:focus, QComboBox:focus { border: 1px solid rgba(183,151,235,0.72); }
QComboBox QAbstractItemView { background: #24202E; color: #F4F0FA; selection-background-color: #594477; border: 1px solid #5A4B70; }
QListWidget { padding: 7px; }
QListWidget::item { padding: 9px; border-radius: 8px; }
QListWidget::item:selected { background: rgba(139,108,190,0.36); }
QSlider::groove:horizontal { height: 7px; background: #332D3E; border-radius: 4px; }
QSlider::sub-page:horizontal { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #7655AD,stop:1 #C0A5EF); border-radius: 4px; }
QSlider::handle:horizontal { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #FFFFFF,stop:1 #CFC1E7); border: 2px solid #9577C7; width: 15px; height: 15px; margin: -5px 0; border-radius: 9px; }
QSlider::groove:vertical { width: 7px; background: #332D3E; border-radius: 4px; }
QSlider::add-page:vertical { background: qlineargradient(x1:0,y1:1,x2:0,y2:0,stop:0 #7655AD,stop:1 #C0A5EF); border-radius: 4px; }
QSlider::handle:vertical { background: #F4F0FA; border: 2px solid #9577C7; width: 15px; height: 15px; margin: 0 -5px; border-radius: 9px; }
QFrame#TransportBar { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #211D2B,stop:1 #17141F); border-top: 1px solid rgba(221,207,250,0.18); }
QMenu { background: #25212F; color: #F4F0FA; border: 1px solid #5C4C72; padding: 6px; }
QMenu::item { padding: 8px 26px; border-radius: 6px; }
QMenu::item:selected { background: #57436F; }
QToolTip { background: #30283D; color: #FFFFFF; border: 1px solid #8F75B5; padding: 5px; }
"""
BLACK_NEON_QSS = PREMIUM_GLASS_QSS
THEME_NAMES = {"black_neon": "Premium Glass", "ocean_neon": "Ocean Glass", "crimson_neon": "Crimson Glass"}

def get_theme_stylesheet(name: str = "black_neon") -> str:
    """Return a built-in premium theme while retaining saved theme identifiers."""
    if name == "ocean_neon":
        return PREMIUM_GLASS_QSS.replace("#9577C7", "#579DB5").replace("#7655AD", "#326F8A").replace("#C0A5EF", "#A6D8E8")
    if name == "crimson_neon":
        return PREMIUM_GLASS_QSS.replace("#9577C7", "#B65B70").replace("#7655AD", "#81384F").replace("#C0A5EF", "#E5A1B1")
    return PREMIUM_GLASS_QSS
