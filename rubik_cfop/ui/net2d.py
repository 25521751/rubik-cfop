"""Khối Rubik trải phẳng hình chữ thập: dùng để nhập màu (click / kéo để tô) và xem trước scramble."""
from __future__ import annotations

from typing import Dict, List, Set, Tuple

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from ..core.cube import CENTERS
from . import theme

_FACE_ORIGIN = {"U": (3, 0), "L": (0, 3), "F": (3, 3), "R": (6, 3), "B": (9, 3), "D": (3, 6)}


def cell_of(idx: int) -> Tuple[int, int]:
    face = "URFDLB"[idx // 9]
    k = idx % 9
    ox, oy = _FACE_ORIGIN[face]
    return ox + k % 3, oy + k // 3


_CELL_TO_IDX: Dict[Tuple[int, int], int] = {cell_of(i): i for i in range(54)}


class NetWidget(QWidget):
    changed = Signal()

    def __init__(self, editable: bool = False, parent=None):
        super().__init__(parent)
        self.editable = editable
        self.colors: List[str] = list("?" * 54)
        for i, c in zip(CENTERS, "WRGYOB"):
            self.colors[i] = c
        self.brush = "W"
        self.lock_centers = True
        self.errors: Set[int] = set()
        self.cursor: int | None = None   # ô đang chọn để nhập bằng bàn phím
        self.setMinimumSize(240, 180)

    def set_colors(self, colors: str) -> None:
        self.colors = list(colors)
        self.errors.clear()
        self.update()

    def text(self) -> str:
        return "".join(self.colors)

    def _geom(self):
        s = min(self.width() / 12, self.height() / 9)
        ox = (self.width() - 12 * s) / 2
        oy = (self.height() - 9 * s) / 2
        return s, ox, oy

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s, ox, oy = self._geom()
        gap = max(1.5, s * 0.07)
        for i in range(54):
            cx, cy = cell_of(i)
            r = QRectF(ox + cx * s + gap / 2, oy + cy * s + gap / 2, s - gap, s - gap)
            col = theme.STICKER.get(self.colors[i], theme.STICKER["?"])
            p.setBrush(col)
            if i in self.errors:
                p.setPen(QPen(theme.ERROR, max(2.5, s * 0.09)))
            else:
                p.setPen(Qt.NoPen)
            p.drawRoundedRect(r, s * 0.12, s * 0.12)
            if i == self.cursor:
                pen = QPen(Qt.white, max(2.0, s * 0.07), Qt.DashLine)
                p.setPen(pen)
                p.setBrush(Qt.NoBrush)
                p.drawRoundedRect(r.adjusted(-gap / 2, -gap / 2, gap / 2, gap / 2), s * 0.14, s * 0.14)
            if theme.SETTINGS["letters"] and self.colors[i] != "?" and i not in CENTERS:
                p.setPen(QPen(Qt.black if self.colors[i] in "WYO" else Qt.white))
                p.setFont(QFont(self.font().family(), max(7, int(s * 0.26)), QFont.Bold))
                p.drawText(r, Qt.AlignCenter, self.colors[i])
            if self.colors[i] == "?" and self.editable:
                p.setPen(QPen(QColor(theme.DISABLED)))
                p.setFont(QFont(self.font().family(), max(7, int(s * 0.3))))
                p.drawText(r, Qt.AlignCenter, "?")
        # chữ cái tên mặt, vẽ trên ô tâm
        if s > 18:
            p.setFont(QFont(self.font().family(), max(7, int(s * 0.26)), QFont.Bold))
            for k, face in enumerate("URFDLB"):
                cx, cy = cell_of(CENTERS[k])
                r = QRectF(ox + cx * s, oy + cy * s, s, s)
                light = self.colors[CENTERS[k]] in ("W", "Y", "O", "?")
                p.setPen(QPen(Qt.black if light else Qt.white))
                p.drawText(r, Qt.AlignCenter, face)
        p.end()

    def _index_at(self, pos) -> int | None:
        s, ox, oy = self._geom()
        cx, cy = int((pos.x() - ox) // s), int((pos.y() - oy) // s)
        return _CELL_TO_IDX.get((cx, cy))

    # thứ tự nhập bằng bàn phím: theo từng mặt U R F D L B, bỏ qua ô tâm
    ORDER = [i for i in range(54) if i not in CENTERS]

    def type_color(self, color: str) -> None:
        """Tô ô đang chọn rồi nhảy sang ô kế tiếp (nhập nhanh bằng bàn phím)."""
        if self.cursor is None:
            self.cursor = self.ORDER[0]
        self.colors[self.cursor] = color
        self.errors.discard(self.cursor)
        k = self.ORDER.index(self.cursor)
        self.cursor = self.ORDER[min(k + 1, len(self.ORDER) - 1)]
        self.update()
        self.changed.emit()

    def move_cursor(self, delta: int) -> None:
        if self.cursor is None:
            self.cursor = self.ORDER[0]
        else:
            k = self.ORDER.index(self.cursor)
            self.cursor = self.ORDER[max(0, min(len(self.ORDER) - 1, k + delta))]
        self.update()

    def backspace(self) -> None:
        if self.cursor is None:
            return
        k = self.ORDER.index(self.cursor)
        if self.colors[self.cursor] == "?" and k > 0:
            self.cursor = self.ORDER[k - 1]
        self.colors[self.cursor] = "?"
        self.update()
        self.changed.emit()

    def _paint_at(self, pos) -> None:
        if not self.editable:
            return
        i = self._index_at(pos)
        if i is None or (self.lock_centers and i in CENTERS):
            return
        self.cursor = i
        if self.colors[i] != self.brush:
            self.colors[i] = self.brush
            self.errors.discard(i)
            self.update()
            self.changed.emit()

    def mousePressEvent(self, e) -> None:
        if e.button() == Qt.RightButton and self.editable:
            i = self._index_at(e.position())
            if i is not None and i not in CENTERS:
                self.cursor = i
                self.colors[i] = "?"
                self.update()
                self.changed.emit()
            return
        self._paint_at(e.position())

    def mouseMoveEvent(self, e) -> None:
        if e.buttons() & Qt.LeftButton:
            self._paint_at(e.position())
