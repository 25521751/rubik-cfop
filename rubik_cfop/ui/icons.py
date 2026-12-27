"""Biểu tượng nét mảnh (SVG nhúng trong mã) — cùng một độ dày nét, đổi màu theo ngữ cảnh."""
from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from . import theme

_FILL = 'fill="{c}" stroke="none"'
_PATHS = {
    "cube": '<path d="M12 2.8 20 7.3v9.4l-8 4.5-8-4.5V7.3z"/><path d="M4.2 7.4 12 11.8l7.8-4.4M12 11.8v9.2"/>',
    "timer": '<circle cx="12" cy="13.5" r="7.5"/><path d="M12 9.5v4l2.6 1.8M9.5 2.8h5M12 2.8V6"/>',
    "palette": '<path d="M5 14.5 14.2 5.3a2.4 2.4 0 0 1 3.4 0l1.1 1.1a2.4 2.4 0 0 1 0 3.4L9.5 19H5z"/>'
               '<path d="m12.2 7.3 4.5 4.5M14 19h6"/>',
    "book": '<path d="M12 6.5C10 5 7 4.5 3.5 4.7v13.6c3.5-.2 6.500.3 8.500 1.900 2-1.600 5-2.100 8.500-1.900V4.700'
            'C17 4.500 14 5 12 6.500zM12 6.500v13.700"/>',
    "target": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.500"/><circle cx="12" cy="12" r="1" ' + _FILL + '/>',
    "shuffle": '<path d="M3 7h3.500c5 0 6 10 11 10H21M3 17h3.500c1.700 0 2.900-1.100 3.900-2.700M13.600 9.700C14.600 8.100 15.800 7 17.500 7H21"/>'
               '<path d="m18.500 4.500 2.500 2.500-2.500 2.500M18.500 14.500 21 17l-2.500 2.500"/>',
    "bulb": '<path d="M9 17.500h6M10 20.500h4M8.700 14.600a6 6 0 1 1 6.600 0c-.6.500-.9 1.100-.9 1.900H9.600c0-.8-.3-1.400-.9-1.900z"/>',
    "undo": '<path d="M8 5 4 9l4 4"/><path d="M4.500 9H14a5.500 5.500 0 0 1 0 11h-4"/>',
    "replay": '<path d="M4.500 12a7.500 7.500 0 1 0 2.400-5.500L4.500 8.700M4.500 4.500v4.200h4.200"/>',
    "chart": '<path d="M4 20h16M6.500 16.500v-5M12 16.500V5.500M17.500 16.500V9"/>',
    "bluetooth": '<path d="m7 7.500 10 9-5 4.500V3l5 4.500-10 9"/>',
    "eye": '<path d="M2.800 12S6 5.800 12 5.800 21.200 12 21.200 12 18 18.200 12 18.200 2.800 12 2.800 12z"/><circle cx="12" cy="12" r="2.800"/>',
    "copy": '<rect x="8.500" y="8.500" width="11.500" height="11.500" rx="2"/><path d="M15.500 8.500V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v7.500a2 2 0 0 0 2 2h2.500"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "trash": '<path d="M4 6.500h16M9 6.500V4h6v2.500M6.500 6.500 7.300 20h9.400l.8-13.500M10 10.500v5.500M14 10.500v5.500"/>',
    "download": '<path d="M12 4v11M7.500 10.800 12 15.300l4.500-4.500M4.500 20h15"/>',
    "check": '<path d="m5 12.500 4.500 4.500L19 7.500"/>',
    "cross": '<path d="M6 6l12 12M18 6 6 18"/>',
    "wand": '<path d="M4 20 14.500 9.500M17 3v4M15 5h4M20 11v3M18.500 12.500h3M9 4v2.500M7.800 5.200h2.500"/>',
    "right": '<path d="M5 12h14M13.500 6.500 19 12l-5.500 5.500"/>',
    "info": '<circle cx="12" cy="12" r="8.500"/><path d="M12 11v5.500M12 7.500v.1"/>',
    "letters": '<rect x="3.500" y="3.500" width="17" height="17" rx="3"/><path d="M8.500 16.500 12 7.500l3.500 9M9.700 13.600h4.600"/>',
    "globe": '<circle cx="12" cy="12" r="8.500"/><path d="M3.500 12h17M12 3.500c2.500 2.500 3.500 5.300 3.500 8.500s-1 6-3.500 8.500c-2.500-2.500-3.500-5.300-3.500-8.500s1-6 3.500-8.500z"/>',
    "first": '<path d="M6 5.500v13"/><path d="M18.500 6 9.500 12l9 6z" ' + _FILL + '/>',
    "last": '<path d="M18 5.500v13"/><path d="M5.500 6l9 6-9 6z" ' + _FILL + '/>',
    "prev": '<path d="M14.500 6 8.500 12l6 6"/>',
    "next": '<path d="M9.500 6l6 6-6 6"/>',
    "play": '<path d="M8 5.200v13.600L19 12z" ' + _FILL + '/>',
    "pause": '<path d="M7 5.500h3.500v13H7zM13.500 5.500H17v13h-3.500z" ' + _FILL + '/>',
    "stage": '<path d="M4 6v12l7.500-6zM12 6v12l7.500-6z" ' + _FILL + '/>',
}


def pixmap(name: str, color: str, size: int = 20, ratio: float = 2.0) -> QPixmap:
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{c}" '
           'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + _PATHS[name] + "</svg>")
    pm = QPixmap(int(size * ratio), int(size * ratio))
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    QSvgRenderer(QByteArray(svg.replace("{c}", color).encode())).render(p, QRectF(pm.rect()))
    p.end()
    pm.setDevicePixelRatio(ratio)
    return pm


@lru_cache(maxsize=256)
def icon(name: str, color: str = "", on: str = "") -> QIcon:
    """Icon có đủ trạng thái: thường, tắt (mờ) và đang chọn."""
    c = color or theme.TEXT
    ic = QIcon()
    ic.addPixmap(pixmap(name, c), QIcon.Normal, QIcon.Off)
    ic.addPixmap(pixmap(name, on or c), QIcon.Normal, QIcon.On)
    ic.addPixmap(pixmap(name, theme.DISABLED), QIcon.Disabled, QIcon.Off)
    return ic
