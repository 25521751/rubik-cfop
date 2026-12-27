"""Hộp thoại phân tích lần giải: bảng giai đoạn + thanh thời gian + nhận xét."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QDialog, QHeaderView, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from ..analysis.reconstruct import Analysis
from ..i18n import tr
from ..timer.stats import fmt
from . import theme
from .widgets import Button, Card, HintTable, row


def _stage_color(name: str) -> str:
    for key in ("Cross", "F2L", "OLL", "PLL"):
        if name.startswith(key):
            return theme.STAGE_COLOR[key]
    return theme.MUTED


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
            p.drawRoundedRect(r, 6, 6)
            if seg > 40:
                p.setPen(QPen(QColor("#0B1222")))      # chữ tối trên nền sáng: đủ tương phản
                p.drawText(r, Qt.AlignCenter, tr(s.name))
            x += seg
        p.end()


class AnalysisDialog(QDialog):
    def __init__(self, an: Analysis, title: str = "Phân tích lần giải", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(820, 760)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)
        head = f"<b>Tổng: {an.total_moves} bước</b>"
        if an.total_ms:
            head += f" · {fmt(an.total_ms)} · {an.total_moves / (an.total_ms / 1000):.2f} TPS"
        title_lbl = QLabel(head)
        title_lbl.setStyleSheet("font-size: 15pt;")
        lay.addWidget(title_lbl)
        lay.addWidget(StageBar(an))
        tbl = HintTable(len(an.stages), 6)
        tbl.setHorizontalHeaderLabels(["Giai đoạn", "Tình huống", "Bước", "Thời gian", "% thời gian", "TPS"])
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
        tbl.setFocusPolicy(Qt.NoFocus)
        tbl.setSelectionMode(QTableWidget.NoSelection)
        c_tbl = Card(margin=10)
        c_tbl.body.addWidget(tbl)
        lay.addWidget(c_tbl, 1)
        notes = QLabel("<br>".join("• " + n for n in an.notes))
        notes.setWordWrap(True)
        c_notes = Card("Nhận xét", spacing=8)
        c_notes.body.addWidget(notes)
        lay.addWidget(c_notes)
        moves = QLabel("<br>".join(f"<b>{s.name}</b>: <span style='font-family:Consolas'>"
                                   f"{' '.join(s.moves) or '—'}</span>" for s in an.stages))
        moves.setWordWrap(True)
        moves.setTextInteractionFlags(Qt.TextSelectableByMouse)
        c_moves = Card("Các bước đã xoay", spacing=8)
        c_moves.body.addWidget(moves)
        lay.addWidget(c_moves)
        b_close = Button("Đóng", variant="primary")
        b_close.clicked.connect(self.accept)
        lay.addLayout(row(None, b_close))
        from ..i18n import translate_tree
        translate_tree(self)
