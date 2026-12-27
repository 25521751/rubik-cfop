"""Màu sắc, kiểu chữ và stylesheet dùng chung (một nơi duy nhất để đổi giao diện)."""
from PySide6.QtGui import QColor, QPalette

from ..solver.tables import DATA_DIR

# ---------------- màu giao diện (đặt tên theo vai trò) ----------------
BG = "#0F172A"            # nền cửa sổ
SIDEBAR = "#0B1222"
CARD = "#192134"
CARD_HI = "#222D45"       # nền ô nhập, nút phụ
HOVER = "#2C3956"
BORDER = "#2E3A55"
CONTROL_BORDER = "#64748B"  # viền điều khiển: đủ tương phản 3:1 với nền thẻ
TEXT = "#F1F5F9"
MUTED = "#A3B1C6"
DISABLED = "#66758F"
PRIMARY = "#2563EB"
PRIMARY_HI = "#3470F0"
ACCENT = "#7DB2FF"        # chữ / icon nhấn
SUCCESS = "#34D399"
WARNING = "#FBBF24"
DANGER = "#F87171"

SANS = "'Segoe UI Variable Text', 'Segoe UI', 'Inter', 'Noto Sans', sans-serif"
MONO = "'Cascadia Mono', Consolas, 'DejaVu Sans Mono', monospace"

# ---------------- khối Rubik ----------------
STICKER = {
    "W": QColor("#F4F4F0"), "Y": QColor("#FFD500"), "R": QColor("#C41E3A"),
    "O": QColor("#FF6A00"), "G": QColor("#009E60"), "B": QColor("#0051BA"),
    "X": QColor("#6B6B6B"), "?": QColor("#313C54"),
}
BODY = QColor("#0A0E18")
HIGHLIGHT = QColor("#FF4FA8")
ERROR = QColor("#FF4D4D")

PALETTE_ORDER = "WYROGB"
COLOR_LABEL = {"W": "Trắng", "Y": "Vàng", "R": "Đỏ", "O": "Cam", "G": "Xanh lá", "B": "Xanh dương"}
COLOR_KEY = {"W": "W", "Y": "Y", "R": "R", "O": "O", "G": "G", "B": "B"}

_CROSS, _F2L, _OLL, _PLL, _GREY = "#6AA8FF", "#34D399", "#FBBF24", "#FB8A7A", "#A3B1C6"
STAGE_COLOR = {
    "Cầm khối": _GREY, "Cross": _CROSS, "F2L": _F2L, "OLL": _OLL, "PLL": _PLL, "AUF": _GREY,
    "Tầng 1: cross": _CROSS, "Tầng 1: góc": "#8FBEFF", "Tầng 2": _F2L,
    "Dấu cộng vàng": _OLL, "Lật góc vàng": "#FCD462", "Đổi chỗ góc vàng": _PLL,
    "Đổi chỗ cạnh vàng": "#FCA99C",
}

_CHEVRON = (DATA_DIR / "chevron.png").as_posix()

STYLESHEET = f"""
QWidget {{ color: {TEXT}; font-family: {SANS}; font-size: 10.5pt; }}
QMainWindow, QDialog {{ background: {BG}; }}
QLabel {{ background: transparent; }}
QLabel[role="muted"] {{ color: {MUTED}; }}
QLabel[role="small"] {{ color: {MUTED}; font-size: 9.5pt; }}
QLabel[role="page"] {{ font-size: 17pt; font-weight: 600; }}
QLabel[role="cardTitle"] {{ font-size: 10.5pt; font-weight: 600; color: {MUTED}; }}
QLabel[role="scramble"] {{ font-family: {MONO}; font-size: 15pt; }}
QLabel[role="stat"] {{ font-family: {MONO}; font-size: 14pt; font-weight: 600; }}
QLabel[role="statHero"] {{ font-family: {MONO}; font-size: 14pt; font-weight: 600; color: {SUCCESS}; }}

QFrame#card {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; }}
QFrame#tile {{ background: {CARD_HI}; border: 0; border-radius: 8px; }}
QWidget#sidebar {{ background: {SIDEBAR}; border-right: 1px solid {BORDER}; }}
QLabel#brand {{ font-size: 13pt; font-weight: 700; }}

QPushButton {{ background: {CARD_HI}; border: 1px solid {BORDER}; border-radius: 8px; padding: 7px 14px; min-height: 20px; }}
QPushButton:hover {{ background: {HOVER}; border-color: {CONTROL_BORDER}; }}
QPushButton:pressed {{ background: {CARD}; }}
QPushButton:focus {{ border: 2px solid {ACCENT}; padding: 6px 13px; }}
QPushButton:disabled {{ color: {DISABLED}; background: {CARD}; border-color: {BORDER}; }}
QPushButton[variant="primary"] {{ background: {PRIMARY}; border-color: {PRIMARY}; color: #FFFFFF; font-weight: 600; }}
QPushButton[variant="primary"]:hover {{ background: {PRIMARY_HI}; border-color: {ACCENT}; }}
QPushButton[variant="primary"]:pressed {{ background: #1D4FC4; }}
QPushButton[variant="primary"]:disabled {{ color: {DISABLED}; background: {CARD}; border-color: {BORDER}; }}
QPushButton[variant="ghost"] {{ background: transparent; border-color: transparent; color: {MUTED}; }}
QPushButton[variant="ghost"]:hover {{ background: {CARD_HI}; color: {TEXT}; }}
QPushButton[variant="ghost"]:focus {{ border: 2px solid {ACCENT}; }}
QPushButton[variant="right"], QPushButton[variant="right"]:disabled {{ background: #0F4A3A; border: 2px solid {SUCCESS}; color: #FFFFFF; }}
QPushButton[variant="wrong"], QPushButton[variant="wrong"]:disabled {{ background: #55202A; border: 2px solid {DANGER}; color: #FFFFFF; }}
QPushButton[variant="nav"] {{ background: transparent; border: 1px solid transparent; border-radius: 8px; color: {MUTED};
    text-align: left; padding: 9px 12px; font-size: 11pt; }}
QPushButton[variant="nav"]:hover {{ background: {CARD}; color: {TEXT}; }}
QPushButton[variant="nav"]:checked {{ background: {CARD_HI}; color: #FFFFFF; font-weight: 600; }}
QPushButton[variant="nav"]:focus {{ border: 2px solid {ACCENT}; padding: 8px 11px; }}

QPushButton[variant="toggle"] {{ background: transparent; border: 1px solid transparent; border-radius: 8px; color: {MUTED};
    text-align: left; padding: 9px 12px; font-size: 11pt; }}
QPushButton[variant="toggle"]:hover {{ background: {CARD}; color: {TEXT}; }}
QPushButton[variant="toggle"]:checked {{ border-color: {ACCENT}; color: {ACCENT}; }}
QPushButton[variant="toggle"]:focus {{ border: 2px solid {ACCENT}; padding: 8px 11px; }}

QComboBox, QSpinBox, QLineEdit, QPlainTextEdit, QTextEdit {{ background: {CARD_HI}; border: 1px solid {CONTROL_BORDER};
    border-radius: 8px; padding: 6px 10px; selection-background-color: {PRIMARY}; }}
QComboBox:hover, QLineEdit:hover {{ border-color: {MUTED}; }}
QComboBox:focus, QLineEdit:focus {{ border: 2px solid {ACCENT}; padding: 5px 9px; }}
QComboBox:disabled, QLineEdit:disabled {{ color: {DISABLED}; border-color: {BORDER}; background: {CARD}; }}
QComboBox::drop-down {{ border: 0; width: 26px; }}
QComboBox::down-arrow {{ image: url("{_CHEVRON}"); width: 12px; height: 12px; }}
QComboBox QAbstractItemView {{ background: {CARD_HI}; border: 1px solid {CONTROL_BORDER}; outline: 0; padding: 4px;
    selection-background-color: {PRIMARY}; selection-color: #FFFFFF; }}
QTextBrowser[role="plain"] {{ background: transparent; border: 0; padding: 0; }}

QListWidget, QTableWidget {{ background: transparent; border: 0; outline: 0; gridline-color: transparent;
    alternate-background-color: #1D2740; }}
QListWidget::item {{ padding: 8px; border-radius: 6px; }}
QListWidget::item:hover {{ background: {CARD_HI}; }}
QListWidget::item:selected {{ background: {HOVER}; color: {TEXT}; }}
QTableWidget::item {{ padding: 4px 3px; border: 0; }}
QTableWidget::item:selected {{ background: {HOVER}; color: {TEXT}; }}
QHeaderView {{ background: transparent; }}
QHeaderView::section {{ background: transparent; color: {MUTED}; border: 0; border-bottom: 1px solid {BORDER};
    padding: 6px 3px; font-weight: 600; font-size: 9.5pt; }}
QTableCornerButton::section {{ background: transparent; border: 0; }}

QScrollArea, QScrollArea > QWidget > QWidget#scrollBody {{ background: transparent; border: 0; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: #475672; border-radius: 4px; min-height: 32px; margin: 0 1px; }}
QScrollBar::handle:vertical:hover {{ background: {CONTROL_BORDER}; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; }}
QScrollBar::handle:horizontal {{ background: #475672; border-radius: 4px; min-width: 32px; margin: 1px 0; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

QSlider {{ min-height: 22px; background: transparent; }}
QSlider::groove:horizontal {{ height: 4px; background: #475672; border-radius: 2px; }}
QSlider::sub-page:horizontal {{ background: {ACCENT}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: #FFFFFF; width: 16px; margin: -6px 0; border-radius: 8px; }}
QSlider::handle:horizontal:hover {{ background: {ACCENT}; }}
QProgressBar {{ background: #35435F; border: 0; border-radius: 3px; max-height: 6px; min-height: 6px; }}
QProgressBar::chunk {{ background: {SUCCESS}; border-radius: 3px; }}

QSplitter::handle {{ background: transparent; width: 12px; }}
QMenu {{ background: {CARD_HI}; border: 1px solid {CONTROL_BORDER}; padding: 6px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 6px; }}
QMenu::item:selected {{ background: {PRIMARY}; }}
QMenu::separator {{ height: 1px; background: {BORDER}; margin: 5px 8px; }}
QToolTip {{ background: {CARD_HI}; color: {TEXT}; border: 1px solid {CONTROL_BORDER}; padding: 5px; }}
"""


def apply(app) -> None:
    """Gắn bảng màu tối và stylesheet cho cả chương trình (kể cả hộp thoại của hệ thống)."""
    pal = QPalette()
    for role, c in ((QPalette.Window, BG), (QPalette.WindowText, TEXT), (QPalette.Base, CARD),
                    (QPalette.AlternateBase, CARD_HI), (QPalette.Text, TEXT), (QPalette.Button, CARD_HI),
                    (QPalette.ButtonText, TEXT), (QPalette.Highlight, PRIMARY), (QPalette.HighlightedText, "#FFFFFF"),
                    (QPalette.PlaceholderText, MUTED), (QPalette.ToolTipBase, CARD_HI), (QPalette.ToolTipText, TEXT),
                    (QPalette.Link, ACCENT)):
        pal.setColor(role, QColor(c))
    app.setPalette(pal)
    app.setStyleSheet(STYLESHEET)


# Cài đặt hiển thị dùng chung (main window bật/tắt rồi gọi update cho các widget)
SETTINGS = {"letters": False}  # hiện chữ cái màu trên từng ô (hỗ trợ người mù màu)
