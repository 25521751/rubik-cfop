"""Các widget nhỏ dùng chung: nhãn đồng hồ lớn, biểu đồ kết quả, hàm tiện ích."""
from __future__ import annotations

import math
from typing import List, Optional, Sequence

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QLabel, QSizePolicy, QWidget

from ..i18n import tr
from ..timer.stats import DNF, Solve, average_of, fmt


class BigClock(QLabel):
    def __init__(self, size_pt: int = 54, parent=None):
        super().__init__("0.00", parent)
        self.size_pt = size_pt
        self._color = ""
        self.setAlignment(Qt.AlignCenter)
        self.set_color("#FFFFFF")

    def set_color(self, c: str) -> None:
        if c == self._color:
            return
        self._color = c
        # dùng stylesheet (font đặt bằng setFont bị stylesheet chung ghi đè)
        self.setStyleSheet(f"color: {c}; background: transparent; font-size: {self.size_pt}pt;"
                           " font-weight: bold; font-family: Consolas, 'DejaVu Sans Mono', monospace;")


def fmt_opt(ms: Optional[float]) -> str:
    return "–" if ms is None else fmt(ms)


class ResultChart(QWidget):
    """Biểu đồ đường: từng lần giải (chấm) + ao5 (đường)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.solves: List[Solve] = []
        self.setMinimumHeight(140)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_solves(self, solves: Sequence[Solve]) -> None:
        self.solves = list(solves)[-200:]
        self.update()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(44, 10, self.width() - 56, self.height() - 30)
        p.setPen(QPen(QColor("#3A3C42"), 1))
        p.drawRect(r)
        vals = [s.result_ms for s in self.solves]
        finite = [v for v in vals if v != DNF]
        if len(finite) < 2:
            p.setPen(QColor("#888"))
            p.drawText(r, Qt.AlignCenter, tr("Chưa đủ dữ liệu để vẽ biểu đồ"))
            p.end()
            return
        lo, hi = min(finite), max(finite)
        if hi - lo < 1000:
            hi += 500
            lo = max(0, lo - 500)
        n = len(vals)

        def xy(i, v):
            x = r.left() + (i / max(1, n - 1)) * r.width()
            y = r.bottom() - (v - lo) / (hi - lo) * r.height()
            return QPointF(x, y)

        p.setPen(QColor("#888"))
        p.setFont(QFont(self.font().family(), 8))
        for k in range(4):
            v = lo + (hi - lo) * k / 3
            pt = xy(0, v)
            p.drawText(QRectF(0, pt.y() - 8, 40, 16), Qt.AlignRight | Qt.AlignVCenter, fmt(v))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#6FA8FF"))
        for i, v in enumerate(vals):
            if v != DNF:
                p.drawEllipse(xy(i, v), 2.5, 2.5)
        path = QPainterPath()
        started = False
        for i in range(4, n):
            a = average_of(self.solves[i - 4:i + 1])
            if a is None or a == DNF or math.isinf(a):
                started = False
                continue
            pt = xy(i, a)
            if started:
                path.lineTo(pt)
            else:
                path.moveTo(pt)
                started = True
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#FFB347"), 2))
        p.drawPath(path)
        p.setPen(QColor("#AAA"))
        p.drawText(QRectF(r.left() + 6, r.top() + 2, 220, 16), Qt.AlignLeft,
                   tr("● từng lần giải   — ao5"))
        p.end()
