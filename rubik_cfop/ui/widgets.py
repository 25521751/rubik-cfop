"""Các widget nhỏ dùng chung: thẻ, ô số liệu, nút có phím tắt, công tắc, đồng hồ lớn, biểu đồ."""
from __future__ import annotations

import math
from typing import List, Optional, Sequence

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QCheckBox, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy,
                               QTableWidget, QVBoxLayout, QWidget)

from ..i18n import tr
from ..timer.stats import DNF, Solve, average_of, fmt
from . import icons, theme


# ---------------- thẻ và nhãn ----------------
def role(w, name: str):
    """Gán vai trò hiển thị (xem QLabel[role=…] trong theme.py)."""
    w.setProperty("role", name)
    return w


def set_variant(w, name: str) -> None:
    """Đổi kiểu nút lúc đang chạy (primary / ghost / right / wrong / rỗng)."""
    if w.property("variant") != name:
        w.setProperty("variant", name)
        w.style().unpolish(w)
        w.style().polish(w)


class Card(QFrame):
    """Khung nền bo góc; nội dung thêm vào self.body."""

    def __init__(self, title: str = "", spacing: int = 10, margin: int = 16, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(margin, margin - 2, margin, margin)
        self.body.setSpacing(spacing)
        if title:
            self.body.addWidget(role(QLabel(title), "cardTitle"))


class StatTile(QFrame):
    """Ô số liệu: tên nhỏ ở trên, giá trị lớn ở dưới."""

    def __init__(self, name: str, hero: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("tile")
        self.setMinimumHeight(56)              # cửa sổ thấp: không để số đè lên tên
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 8, 8, 8)
        lay.setSpacing(1)
        lay.addWidget(role(QLabel(name), "small"))
        self.value = role(QLabel("–"), "statHero" if hero else "stat")
        lay.addWidget(self.value)


def side_panel(width: int, *cards) -> QScrollArea:
    """Cột bên phải: các thẻ xếp dọc, tự cuộn khi cửa sổ thấp."""
    body = QWidget()
    body.setObjectName("scrollBody")
    lay = QVBoxLayout(body)
    lay.setContentsMargins(0, 0, 8, 0)
    lay.setSpacing(12)
    for c in cards:
        lay.addWidget(c)
    lay.addStretch(1)
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.NoFrame)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    area.setFocusPolicy(Qt.NoFocus)
    area.setFixedWidth(width)
    area.setWidget(body)
    return area


def row(*items, spacing: int = 8) -> QHBoxLayout:
    """Hàng ngang; phần tử có thể là widget, (widget, hệ số giãn) hoặc None (khoảng giãn)."""
    lay = QHBoxLayout()
    lay.setSpacing(spacing)
    for it in items:
        if it is None:
            lay.addStretch(1)
        elif isinstance(it, tuple):
            lay.addWidget(it[0], it[1])
        else:
            lay.addWidget(it)
    return lay


# ---------------- nút ----------------
class Button(QPushButton):
    """Nút có icon và (tùy chọn) phím tắt hiện thành ô nhỏ ở mép phải."""

    def __init__(self, text: str = "", icon: str = "", key: str = "", variant: str = "", tip: str = "", parent=None):
        super().__init__(text, parent)
        self.key = key
        self.icon_name = ""
        self.setCursor(Qt.PointingHandCursor)
        if variant:
            self.setProperty("variant", variant)
        if icon:
            self.set_icon(icon)
        if tip:
            self.setToolTip(tip)
            self.setAccessibleName(tip)
        if key:
            self.setStyleSheet(f"text-align: left; padding-right: {self._chip_width() + 14}px;")

    def set_icon(self, name: str) -> None:
        self.icon_name = name
        v = self.property("variant")
        self.setIcon(icons.icon(name, "#FFFFFF" if v == "primary" else theme.MUTED if v == "ghost" else theme.ACCENT))
        self.setIconSize(QSize(18, 18))

    def _chip_font(self) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(11)
        f.setBold(True)
        return f

    def _chip_width(self) -> int:
        return max(20, QFontMetrics(self._chip_font()).horizontalAdvance(self.key) + 12)

    def paintEvent(self, e) -> None:
        super().paintEvent(e)
        if not self.key:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self._chip_width()
        r = QRectF(self.width() - w - 9, (self.height() - 20) / 2, w, 20)
        on = self.isEnabled()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, 80 if on else 40))
        p.drawRoundedRect(r, 5, 5)
        p.setFont(self._chip_font())
        p.setPen(QColor("#E2E8F0" if on else theme.DISABLED))
        p.drawText(r, Qt.AlignCenter, self.key)
        p.end()


class Switch(QCheckBox):
    """Công tắc bật/tắt: trạng thái tắt vẫn nhìn rõ, bấm được trên cả dòng chữ."""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.PointingHandCursor)

    def sizeHint(self) -> QSize:
        return QSize(46 + self.fontMetrics().horizontalAdvance(self.text()) + 4, max(30, self.fontMetrics().height() + 8))

    minimumSizeHint = sizeHint

    def hitButton(self, pos) -> bool:
        return self.rect().contains(pos)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        on, live = self.isChecked(), self.isEnabled()
        t = QRectF(2, self.height() / 2 - 9, 34, 18)
        p.setPen(QPen(QColor(theme.ACCENT if on else theme.CONTROL_BORDER), 1.2))
        p.setBrush(QColor(theme.PRIMARY if on else theme.CARD_HI) if live else QColor(theme.CARD))
        p.drawRoundedRect(t, 9, 9)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#FFFFFF" if on else theme.MUTED) if live else QColor(theme.DISABLED))
        p.drawEllipse(QPointF(t.right() - 9 if on else t.left() + 9, t.center().y()), 6, 6)
        if self.hasFocus():
            p.setPen(QPen(QColor(theme.ACCENT), 2))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 8, 8)
        p.setPen(QColor(theme.TEXT if live else theme.DISABLED))
        p.drawText(self.rect().adjusted(46, 0, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, self.text())
        p.end()


class HintTable(QTableWidget):
    """Bảng có lời hướng dẫn ở giữa khi chưa có dòng nào."""

    def __init__(self, rows: int, cols: int, empty: str = "", parent=None):
        super().__init__(rows, cols, parent)
        self.empty = empty
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(32)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)

    def paintEvent(self, e) -> None:
        super().paintEvent(e)
        if self.rowCount() == 0 and self.empty:
            p = QPainter(self.viewport())
            p.setPen(QColor(theme.MUTED))
            p.drawText(self.viewport().rect().adjusted(16, 0, -16, 0), Qt.AlignCenter | Qt.TextWordWrap, tr(self.empty))
            p.end()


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
                           f" font-weight: bold; font-family: {theme.MONO};")


def fmt_opt(ms: Optional[float]) -> str:
    return "–" if ms is None else fmt(ms)


class ResultChart(QWidget):
    """Biểu đồ đường: từng lần giải (chấm) + ao5 (đường)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.solves: List[Solve] = []
        self.setMinimumHeight(104)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_solves(self, solves: Sequence[Solve]) -> None:
        self.solves = list(solves)[-200:]
        self.update()

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(48, 26, self.width() - 58, self.height() - 38)
        vals = [s.result_ms for s in self.solves]
        finite = [v for v in vals if v != DNF]
        if len(finite) < 2:
            p.setPen(QColor(theme.MUTED))
            p.drawText(QRectF(self.rect()).adjusted(12, 0, -12, 0), Qt.AlignCenter | Qt.TextWordWrap,
                       tr("Chưa đủ dữ liệu để vẽ biểu đồ"))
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

        f = QFont(self.font())
        f.setPixelSize(11)
        p.setFont(f)
        for k in range(4):                                  # lưới ngang mờ + nhãn thời gian
            v = lo + (hi - lo) * k / 3
            y = xy(0, v).y()
            p.setPen(QPen(QColor(theme.BORDER), 1))
            p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
            p.setPen(QColor(theme.MUTED))
            p.drawText(QRectF(0, y - 8, 42, 16), Qt.AlignRight | Qt.AlignVCenter, fmt(v))
        p.setPen(Qt.NoPen)
        dot = QColor(theme.ACCENT)
        dot.setAlpha(150)
        p.setBrush(dot)
        for i, v in enumerate(vals):
            if v != DNF:
                p.drawEllipse(xy(i, v), 2.5, 2.5)
        runs: List[List[QPointF]] = [[]]                     # đường ao5, ngắt đoạn khi gặp DNF
        for i in range(4, n):
            a = average_of(self.solves[i - 4:i + 1])
            if a is None or a == DNF or math.isinf(a):
                runs.append([])
            else:
                runs[-1].append(xy(i, a))
        for pts in runs:
            if len(pts) < 2:
                continue
            path = QPainterPath(pts[0])
            for pt in pts[1:]:
                path.lineTo(pt)
            fill = QPainterPath(path)
            fill.lineTo(pts[-1].x(), r.bottom())
            fill.lineTo(pts[0].x(), r.bottom())
            g = QLinearGradient(0, r.top(), 0, r.bottom())
            g.setColorAt(0, QColor(251, 191, 36, 60))
            g.setColorAt(1, QColor(251, 191, 36, 0))
            p.fillPath(fill, g)
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(theme.WARNING), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.drawPath(path)
        # chú thích
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(theme.ACCENT))
        p.drawEllipse(QPointF(r.left() + 5, 9), 3, 3)
        p.setPen(QColor(theme.MUTED))
        text = tr("Từng lần giải")
        p.drawText(QRectF(r.left() + 14, 0, 200, 18), Qt.AlignVCenter, text)
        x = r.left() + 14 + p.fontMetrics().horizontalAdvance(text) + 18
        p.setPen(QPen(QColor(theme.WARNING), 2))
        p.drawLine(QPointF(x, 9), QPointF(x + 14, 9))
        p.setPen(QColor(theme.MUTED))
        p.drawText(QRectF(x + 20, 0, 60, 18), Qt.AlignVCenter, "ao5")
        p.end()
