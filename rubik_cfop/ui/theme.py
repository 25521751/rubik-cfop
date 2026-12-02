"""Màu sắc và stylesheet dùng chung."""
from PySide6.QtGui import QColor

STICKER = {
    "W": QColor("#F4F4F0"), "Y": QColor("#FFD500"), "R": QColor("#C41E3A"),
    "O": QColor("#FF6A00"), "G": QColor("#009E60"), "B": QColor("#0051BA"),
    "X": QColor("#6B6B6B"), "?": QColor("#3A3A3A"),
}
BODY = QColor("#111111")
HIGHLIGHT = QColor("#FF2D95")
ERROR = QColor("#FF3030")

PALETTE_ORDER = "WYROGB"
COLOR_LABEL = {"W": "Trắng", "Y": "Vàng", "R": "Đỏ", "O": "Cam", "G": "Xanh lá", "B": "Xanh dương"}
COLOR_KEY = {"W": "W", "Y": "Y", "R": "R", "O": "O", "G": "G", "B": "B"}

STAGE_COLOR = {
    "Cầm khối": "#8A8A8A", "Cross": "#3D7BD9", "F2L": "#2FA36B",
    "OLL": "#D9A21B", "PLL": "#C8553D", "AUF": "#8A8A8A",
    "Tầng 1: cross": "#3D7BD9", "Tầng 1: góc": "#5B9BE8", "Tầng 2": "#2FA36B",
    "Dấu cộng vàng": "#D9A21B", "Lật góc vàng": "#E0B840", "Đổi chỗ góc vàng": "#C8553D",
    "Đổi chỗ cạnh vàng": "#D9734F",
}

STYLESHEET = """
QMainWindow, QWidget { background: #1E1F22; color: #E6E6E6; font-size: 10.5pt; }
QTabWidget::pane { border: 0; }
QTabBar::tab { background: #2A2B2F; color: #BBBBBB; padding: 8px 18px; margin-right: 2px;
               border-top-left-radius: 6px; border-top-right-radius: 6px; }
QTabBar::tab:selected { background: #3A3C42; color: #FFFFFF; }
QPushButton { background: #34363C; border: 1px solid #45474E; border-radius: 6px; padding: 6px 12px; }
QPushButton:hover { background: #3F424A; }
QPushButton:pressed { background: #2A2C31; }
QPushButton:checked { background: #2D5BA8; border-color: #3D7BD9; }
QPushButton:disabled { color: #777; }
QComboBox, QSpinBox, QLineEdit, QPlainTextEdit, QTextEdit, QListWidget, QTableWidget {
    background: #26272B; border: 1px solid #3A3C42; border-radius: 6px; padding: 4px; }
QHeaderView::section { background: #2A2B2F; border: 0; padding: 4px; }
QGroupBox { border: 1px solid #3A3C42; border-radius: 8px; margin-top: 14px; padding: 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; color: #AAAAAA; }
QSlider::groove:horizontal { height: 4px; background: #3A3C42; border-radius: 2px; }
QSlider::handle:horizontal { background: #3D7BD9; width: 14px; margin: -6px 0; border-radius: 7px; }
QCheckBox::indicator { width: 16px; height: 16px; }
QToolTip { background: #2A2B2F; color: #EEE; border: 1px solid #555; }
"""

# Cài đặt hiển thị dùng chung (main window bật/tắt rồi gọi update cho các widget)
SETTINGS = {"letters": False}  # hiện chữ cái màu trên từng ô (hỗ trợ người mù màu)
