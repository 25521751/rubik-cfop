"""Tab "Luyện công thức": nhận diện tình huống OLL/PLL, ôn công thức theo kiểu lặp lại ngắt quãng."""
from __future__ import annotations

import random
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QGridLayout, QHBoxLayout, QHeaderView, QLabel,
                               QMessageBox, QProgressBar, QTableWidgetItem, QVBoxLayout, QWidget)

from ..timer.stats import fmt
from ..timer.storage import Storage
from ..trainer import trainer
from .ll_diagram import LLDiagram
from .widgets import Button, Card, HintTable, Switch, role, row, set_variant
from . import settings, theme

# tên nhóm nội bộ trong dữ liệu → tên hiển thị
GROUP_LABEL = {"two_look_edges": "Cạnh (2-look)", "two_look_corners": "Góc (2-look)"}


def group_label(name: str) -> str:
    return GROUP_LABEL.get(name, name)


class TrainerTab(QWidget):
    def __init__(self, storage: Storage, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.rng = random.Random()
        self.case = None
        self.state = "ask"      # ask → (timing) → answer
        self.t0 = None
        self.elapsed = None
        self.recognized = None
        self.setFocusPolicy(Qt.StrongFocus)

        self.diagram = LLDiagram()
        self.diagram.setMinimumSize(280, 280)
        self.prompt = QLabel()
        self.prompt.setAlignment(Qt.AlignCenter)
        self.prompt.setWordWrap(True)
        self.prompt.setStyleSheet("font-size: 15pt; font-weight: 600;")
        self.clock = QLabel("")
        self.clock.setAlignment(Qt.AlignCenter)
        self.clock.setStyleSheet(f"font-size: 28pt; font-weight: bold; font-family: {theme.MONO};")

        self.set_box = QComboBox()
        self.set_box.addItems(list(trainer.CASE_SETS))
        self.set_box.currentIndexChanged.connect(lambda _: self._set_changed())
        self.set_box.setFocusPolicy(Qt.ClickFocus)
        self.chk_weak = Switch("Chỉ ôn các tình huống chưa thuộc (mức < 3)")
        self.chk_time = Switch("Bấm giờ trên khối thật (Space)")
        self.chk_weak.setFocusPolicy(Qt.NoFocus)
        self.chk_time.setFocusPolicy(Qt.NoFocus)
        self.chk_time.toggled.connect(lambda _: self.next_case())

        self.choice_btns = []
        grid = QGridLayout()
        for k in range(4):
            b = Button(key=str(k + 1))
            b.setMinimumHeight(46)
            b.setFocusPolicy(Qt.NoFocus)
            b.clicked.connect(lambda _=False, k=k: self._choose(k))
            self.choice_btns.append(b)
            grid.addWidget(b, k // 2, k % 2)
            grid.setColumnStretch(k % 2, 1)

        self.answer = QLabel()
        self.answer.setWordWrap(True)
        self.answer.setTextFormat(Qt.RichText)
        self.btn_know = Button("Đã thuộc", "check", "1", tip="Đã thuộc công thức")
        self.btn_dont = Button("Chưa thuộc", "cross", "2", tip="Chưa thuộc công thức")
        self.btn_next = Button("Tình huống tiếp theo", "right", "Enter", "primary")
        for b in (self.btn_know, self.btn_dont, self.btn_next):
            b.setFocusPolicy(Qt.NoFocus)
        self.btn_know.clicked.connect(lambda: self._grade(True))
        self.btn_dont.clicked.connect(lambda: self._grade(False))
        self.btn_next.clicked.connect(self.next_case)

        self.table = HintTable(0, 5)
        self.table.setHorizontalHeaderLabels(["Tình huống", "Nhóm", "Mức thuộc", "Đúng / Sai", "Nhanh nhất"])
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setFocusPolicy(Qt.NoFocus)
        self.summary = role(QLabel(), "small")
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        btn_reset = Button("Xóa tiến độ", "trash", variant="ghost", tip="Xóa tiến độ bộ này")
        btn_reset.setFocusPolicy(Qt.NoFocus)
        btn_reset.clicked.connect(self._reset)

        c_opt = Card(margin=14, spacing=6)
        c_opt.body.addWidget(self.set_box)
        c_opt.body.addWidget(self.chk_weak)
        c_opt.body.addWidget(self.chk_time)
        c_ask = Card(margin=20, spacing=12)
        c_ask.body.addWidget(self.prompt)
        c_ask.body.addWidget(self.diagram, 1)
        c_ask.body.addWidget(self.clock)
        c_pick = Card("Đây là tình huống nào?", spacing=10)
        c_pick.body.addLayout(grid)
        self.answer.setMinimumHeight(96)
        self.answer.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        c_pick.body.addWidget(self.answer)
        c_pick.body.addLayout(row((self.btn_know, 1), (self.btn_dont, 1)))
        c_pick.body.addWidget(self.btn_next)
        c_tab = Card(margin=12, spacing=8)
        c_tab.body.addLayout(row((self.summary, 1), btn_reset))
        c_tab.body.addWidget(self.progress)
        c_tab.body.addWidget(self.table, 1)

        left = QVBoxLayout()
        left.setSpacing(12)
        left.addWidget(c_opt)
        left.addWidget(c_ask, 1)
        side = QWidget()
        side.setFixedWidth(560)
        right = QVBoxLayout(side)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(12)
        right.addWidget(c_pick)
        right.addWidget(c_tab, 1)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)
        lay.addLayout(left, 1)
        lay.addWidget(side)

        self._tick = QTimer(self)
        self._tick.timeout.connect(self._update_clock)
        self._tick.start(30)
        for w, k in ((self.set_box, "trainer/set"), (self.chk_weak, "trainer/weak"), (self.chk_time, "trainer/time")):
            w.blockSignals(True)
            settings.bind(w, k)
            w.blockSignals(False)
        self._set_changed()

    # ---------------- dữ liệu ----------------
    @property
    def set_name(self) -> str:
        return list(trainer.CASE_SETS)[max(0, self.set_box.currentIndex())]

    def _set_changed(self) -> None:
        self.cases = trainer.cases(self.set_name)
        self._refresh_table()
        self.next_case()
        self.setFocus()

    def _refresh_table(self) -> None:
        prog = self.storage.trainer_progress(self.set_name)
        self.table.setRowCount(len(self.cases))
        learned = 0
        for r, c in enumerate(self.cases):
            p = prog.get(c.name, {})
            box = p.get("box", 0)
            learned += box >= 3
            vals = [c.name, group_label(c.group), "★" * box + "☆" * (5 - box),
                    f"{p.get('right', 0)} / {p.get('wrong', 0)}",
                    fmt(p["best_ms"]) if p.get("best_ms") else "–"]
            for col, v in enumerate(vals):
                it = QTableWidgetItem(v)
                it.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft if col == 0 else Qt.AlignCenter)
                if col == 0:
                    it.setToolTip(v)
                elif col == 2:
                    it.setForeground(QColor(theme.WARNING if box else theme.DISABLED))
                else:
                    it.setForeground(QColor(theme.MUTED))
                self.table.setItem(r, col, it)
        self.progress.setRange(0, max(1, len(self.cases)))
        self.progress.setValue(learned)
        self.summary.setText(f"Đã thuộc (mức ≥ 3): {learned}/{len(self.cases)} tình huống")

    # ---------------- vòng luyện ----------------
    def next_case(self) -> None:
        prog = self.storage.trainer_progress(self.set_name)
        last = self.case.name if self.case else None
        self.case = trainer.pick(self.cases, prog, last, self.chk_weak.isChecked(), self.rng)
        cube = trainer.case_cube(self.case, self.rng)
        self.diagram.set_case(cube, self.case.kind)
        self.opts = trainer.choices(self.case, self.cases, rng=self.rng)
        for b, name in zip(self.choice_btns, self.opts + [""] * 4):
            b.setText(name)
            b.setEnabled(bool(name))
            set_variant(b, "")
        for b in self.choice_btns[len(self.opts):]:
            b.setText("")
            b.setEnabled(False)
        self.answer.setText("")
        self.btn_know.setEnabled(False)
        self.btn_dont.setEnabled(False)
        self.recognized = None
        self.elapsed = None
        self.t0 = None
        self.state = "ask"
        kind = "mặt trên (OLL)" if self.case.kind == "oll" else "hoán vị tầng trên (PLL)"
        self.prompt.setText(f"Nhận diện {kind}" + (" — bấm Space rồi thực hiện trên khối thật"
                                                   if self.chk_time.isChecked() else ""))
        self.clock.setText("")
        self.setFocus()

    def _choose(self, k: int) -> None:
        if self.state != "ask" or k >= len(self.opts):
            return
        if self.t0 is not None:  # đang bấm giờ mà chọn luôn → dừng giờ
            self.elapsed = int((time.perf_counter() - self.t0) * 1000)
            self.t0 = None
        name = self.opts[k]
        self.recognized = name == self.case.name
        for i, b in enumerate(self.choice_btns[:len(self.opts)]):
            if self.opts[i] == self.case.name:
                set_variant(b, "right")
            elif i == k:
                set_variant(b, "wrong")
        self._reveal()

    def _reveal(self) -> None:
        self.state = "answer"
        c = self.case
        verdict = "" if self.recognized is None else (
            "<b style='color:#34D399'>Nhận diện đúng!</b><br>" if self.recognized else
            "<b style='color:#F87171'>Chưa đúng.</b><br>")
        t = f"<br>Thời gian: <b>{fmt(self.elapsed)}</b>" if self.elapsed else ""
        hint = f"<br><span style='color:{theme.MUTED}'>{c.hint}</span>" if c.hint else ""
        self.answer.setText(f"{verdict}<b>{c.name}</b> · {group_label(c.group)}<br>"
                            f"<span style='font-family:Consolas;font-size:16pt'>{c.alg}</span>{hint}{t}")
        if self.recognized is False:
            self.storage.trainer_record(self.set_name, c.name, False)
            self._refresh_table()
            self.btn_know.setEnabled(False)
            self.btn_dont.setEnabled(False)
        else:
            self.btn_know.setEnabled(True)
            self.btn_dont.setEnabled(True)

    def _grade(self, ok: bool) -> None:
        if self.state != "answer" or not self.btn_know.isEnabled():
            return
        self.storage.trainer_record(self.set_name, self.case.name, ok, self.elapsed if ok else None)
        self._refresh_table()
        self.next_case()

    def _reset(self) -> None:
        if QMessageBox.question(self, "Xóa tiến độ", f"Xóa toàn bộ tiến độ của “{self.set_name}”?") \
                == QMessageBox.Yes:
            self.storage.trainer_reset(self.set_name)
            self._refresh_table()
        self.setFocus()

    def _update_clock(self) -> None:
        if self.t0 is not None:
            self.clock.setText(fmt(int((time.perf_counter() - self.t0) * 1000)))

    # ---------------- bàn phím ----------------
    def keyPressEvent(self, e) -> None:
        if e.isAutoRepeat():
            return
        k = e.key()
        if k == Qt.Key_Space and self.chk_time.isChecked():
            if self.state == "ask" and self.t0 is None and self.elapsed is None:
                self.t0 = time.perf_counter()
            elif self.t0 is not None:
                self.elapsed = int((time.perf_counter() - self.t0) * 1000)
                self.t0 = None
                self.clock.setText(fmt(self.elapsed))
            return
        if k in (Qt.Key_Return, Qt.Key_Enter):
            self.next_case()
        elif Qt.Key_1 <= k <= Qt.Key_4:
            n = k - Qt.Key_1
            if self.state == "ask":
                self._choose(n)
            elif n == 0:
                self._grade(True)
            elif n == 1:
                self._grade(False)
        else:
            super().keyPressEvent(e)

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self.setFocus()
