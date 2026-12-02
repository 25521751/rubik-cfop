"""Hình minh họa tầng trên (nhìn từ trên xuống) cho OLL / PLL.

* Chế độ 'oll': ô cùng màu mặt trên tô màu, các ô khác tô xám — đúng kiểu bảng OLL.
* Chế độ 'pll': hiện màu thật của các ô bên cạnh + mũi tên chỉ mảnh nào đi đâu.
"""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QSizePolicy, QWidget

from ..core.cube import Cube
from ..core.cubie import CORNER_FACELETS, EDGE_FACELETS, piece_colors
from . import theme

# ô của mặt U: (cột, hàng) trên lưới 3×3 (hàng 0 = phía sau)
_U_CELL = {i: (i % 3, i // 3) for i in range(9)}
# dải màu bên cạnh: (ô, vị trí trên lưới mở rộng 5×5)
_SIDES = ([(47, (1, 0)), (46, (2, 0)), (45, (3, 0))] +     # B phía trên
          [(11, (4, 1)), (10, (4, 2)), (9, (4, 3))] +      # R bên phải
          [(18, (1, 4)), (19, (2, 4)), (20, (3, 4))] +     # F phía dưới
          [(36, (0, 1)), (37, (0, 2)), (38, (0, 3))])      # L bên trái
_CORNER_CELL = {0: (2, 2), 1: (0, 2), 2: (0, 0), 3: (2, 0)}   # URF UFL ULB UBR
_EDGE_CELL = {0: (2, 1), 1: (1, 2), 2: (0, 1), 3: (1, 0)}     # UR UF UL UB


def pll_moves(cube: Cube) -> Tuple[Cube, List[Tuple[Tuple[int, int], Tuple[int, int]]]]:
    """Chỉnh U sao cho nhiều mảnh đứng yên nhất, trả về (khối đã chỉnh, danh sách mũi tên)."""
    best = None
    for auf in ("", "U", "U2", "U'"):
        c = cube.applied(auf)
        corners, edges = piece_colors(c)
        arrows = []
        for pos in range(4):
            cols = {c[i] for i in CORNER_FACELETS[pos]}
            home = next(j for j in range(4) if set(corners[j]) == cols) if any(
                set(corners[j]) == cols for j in range(4)) else pos
            if home != pos:
                arrows.append((_CORNER_CELL[pos], _CORNER_CELL[home]))
            ecols = {c[i] for i in EDGE_FACELETS[pos]}
            ehome = next((j for j in range(4) if set(edges[j]) == ecols), pos)
            if ehome != pos:
                arrows.append((_EDGE_CELL[pos], _EDGE_CELL[ehome]))
        if best is None or len(arrows) < len(best[1]):
            best = (c, arrows)
    return best  # type: ignore[return-value]


class LLDiagram(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cube = Cube().apply("z2")
        self.mode = "oll"
        self.arrows: List = []
        self.setMinimumSize(150, 150)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_case(self, cube: Cube, mode: str) -> None:
        self.mode = mode
        if mode == "pll":
            self.cube, self.arrows = pll_moves(cube)
        else:
            self.cube, self.arrows = cube.copy(), []
        self.update()

    def heightForWidth(self, w: int) -> int:
        return w

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        side = min(self.width(), self.height())
        s = side / 5.4
        ox = (self.width() - 5 * s) / 2
        oy = (self.height() - 5 * s) / 2
        u = self.cube.center("U")
        gray = QColor("#4A4A4A")

        def col(idx: int) -> QColor:
            ch = self.cube[idx]
            if self.mode == "oll":
                return theme.STICKER[u] if ch == u else gray
            return theme.STICKER.get(ch, gray)

        def cell_rect(cx, cy, inset=0.06):
            return QRectF(ox + (cx + inset) * s, oy + (cy + inset) * s, s * (1 - 2 * inset), s * (1 - 2 * inset))

        # nền tầng trên
        p.setPen(Qt.NoPen)
        p.setBrush(theme.BODY)
        p.drawRoundedRect(QRectF(ox + s * 0.95, oy + s * 0.95, s * 3.1, s * 3.1), s * 0.15, s * 0.15)
        for i in range(9):
            cx, cy = _U_CELL[i]
            r = cell_rect(cx + 1, cy + 1)
            c = col(i)
            p.setBrush(c)
            p.setPen(QPen(c.darker(150), 1))
            p.drawRoundedRect(r, s * 0.12, s * 0.12)
            self._letter(p, r, i)
        for idx, (gx, gy) in _SIDES:
            if gy in (0, 4):
                r = QRectF(ox + (gx + 0.06) * s, oy + (gy + (0.55 if gy == 0 else 0.05)) * s, s * 0.88, s * 0.4)
            else:
                r = QRectF(ox + (gx + (0.55 if gx == 0 else 0.05)) * s, oy + (gy + 0.06) * s, s * 0.4, s * 0.88)
            c = col(idx)
            p.setBrush(c)
            p.setPen(QPen(c.darker(150), 1))
            p.drawRoundedRect(r, s * 0.08, s * 0.08)
            self._letter(p, r, idx)
        # mũi tên PLL
        if self.arrows:
            pen = QPen(QColor("#111111"), max(2.0, s * 0.09))
            pen.setCapStyle(Qt.RoundCap)
            for (a, b) in self.arrows:
                pa = QPointF(ox + (a[0] + 1.5) * s, oy + (a[1] + 1.5) * s)
                pb = QPointF(ox + (b[0] + 1.5) * s, oy + (b[1] + 1.5) * s)
                dx, dy = pb.x() - pa.x(), pb.y() - pa.y()
                L = math.hypot(dx, dy) or 1
                ux, uy = dx / L, dy / L
                pa2 = QPointF(pa.x() + ux * s * 0.25, pa.y() + uy * s * 0.25)
                pb2 = QPointF(pb.x() - ux * s * 0.25, pb.y() - uy * s * 0.25)
                p.setPen(pen)
                p.drawLine(pa2, pb2)
                h = s * 0.28
                tip = QPolygonF([pb2, QPointF(pb2.x() - ux * h - uy * h * 0.6, pb2.y() - uy * h + ux * h * 0.6),
                                 QPointF(pb2.x() - ux * h + uy * h * 0.6, pb2.y() - uy * h - ux * h * 0.6)])
                p.setBrush(QColor("#111111"))
                p.setPen(Qt.NoPen)
                p.drawPolygon(tip)
        p.end()

    def _letter(self, p: QPainter, r: QRectF, idx: int) -> None:
        if not theme.SETTINGS["letters"] or (self.mode == "oll" and self.cube[idx] != self.cube.center("U")):
            return
        ch = self.cube[idx]
        p.setPen(QPen(Qt.black if ch in "WYO" else Qt.white))
        p.setFont(QFont(self.font().family(), max(6, int(min(r.width(), r.height()) * 0.42)), QFont.Bold))
        p.drawText(r, Qt.AlignCenter, ch)
