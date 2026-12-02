"""Hộp thoại phân tích lần giải: bảng giai đoạn + thanh thời gian + nhận xét."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QHeaderView, QLabel, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from ..analysis.reconstruct import Analysis
from ..i18n import tr
from ..timer.stats import fmt
from . import theme


def _stage_color(name: str) -> str:
    for key in ("Cross", "F2L", "OLL", "PLL"):
        if name.startswith(key):
            return theme.STAGE_COLOR[key]
    return "#8A8A8A"


class StageBar(QWidget):
    """Thanh ngang: độ dài mỗi đoạn tỉ lệ với thời gian (hoặc số bước nếu không có giờ)."""

    def __init__(self, an: Analysis, parent=None):
        super().__init__(parent)
        self.an = an
        self.setMinimumHeight(46)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        use_time = self.an.total_ms
        vals = [(s.time_ms or 0) if use_time else s.count for s in self.an.stages]
        total = sum(vals) or 1
        x = 4.0
        w = self.width() - 8
        for s, v in zip(self.an.stages, vals):
            seg = w * v / total
            r = QRectF(x, 6, max(seg - 2, 1), self.height() - 12)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(_stage_color(s.name)))
            p.drawRoundedRect(r, 4, 4)
            if seg > 40:
                p.setPen(QPen(Qt.white))
                p.drawText(r, Qt.AlignCenter, tr(s.name))
            x += seg
        p.end()


class AnalysisDialog(QDialog):
    def __init__(self, an: Analysis, title: str = "Phân tích lần giải", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(720, 520)
        lay = QVBoxLayout(self)
        head = f"<b>Tổng: {an.total_moves} bước</b>"
        if an.total_ms:
            head += f" · {fmt(an.total_ms)} · {an.total_moves / (an.total_ms / 1000):.2f} TPS"
        lay.addWidget(QLabel(head))
        lay.addWidget(StageBar(an))
        tbl = QTableWidget(len(an.stages), 6)
        tbl.setHorizontalHeaderLabels(["Giai đoạn", "Tình huống", "Bước", "Thời gian", "% thời gian", "TPS"])
        tbl.verticalHeader().setVisible(False)
        tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        for r, s in enumerate(an.stages):
            pct = f"{(s.time_ms or 0) / an.total_ms * 100:.0f}%" if an.total_ms else "–"
            vals = [s.name, s.case or "", str(s.count), fmt(s.time_ms) if s.time_ms is not None else "–",
                    pct, f"{s.tps:.2f}" if s.tps else "–"]
            for c, v in enumerate(vals):
                it = QTableWidgetItem(v)
                it.setTextAlignment(Qt.AlignCenter)
                if c == 0:
                    it.setForeground(QColor(_stage_color(s.name)))
                tbl.setItem(r, c, it)
        lay.addWidget(tbl, 1)
        notes = QLabel("<br>".join("• " + n for n in an.notes))
        notes.setWordWrap(True)
        lay.addWidget(notes)
        moves = QLabel("<br>".join(f"<b>{s.name}</b>: <span style='font-family:Consolas'>"
                                   f"{' '.join(s.moves) or '—'}</span>" for s in an.stages))
        moves.setWordWrap(True)
        moves.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(moves)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        from ..i18n import translate_tree
        translate_tree(self)
