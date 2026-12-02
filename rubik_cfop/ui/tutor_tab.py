"""Tab "Hướng dẫn": xem lời giải CFOP từng giai đoạn, từng bước xoay, có hoạt hình 3D."""
from __future__ import annotations

from typing import List, Tuple

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPushButton, QSlider, QTextBrowser, QVBoxLayout,
                               QWidget)

from ..core import notation
from ..core.cube import Cube
from ..scramble import generator
from ..solver import kociemba_adapter
from ..solver.cfop.solver import CFOPSolver, Solution, Step
from . import theme
from .cube3d import Cube3DWidget
from .ll_diagram import LLDiagram
from . import settings

METHODS = ["CFOP 2-look (dễ học)", "CFOP đầy đủ", "Giải nhanh (Kociemba)", "Người mới: từng tầng (dễ nhất)"]


class TutorTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.start = Cube()
        self.solution: Solution | None = None
        self.flat: List[Tuple[int, str]] = []   # (chỉ số step, bước xoay)
        self.pos = 0
        self.playing = False

        self.cube = Cube3DWidget()
        self.cube.interactive = False
        self.cube.idle.connect(self._anim_idle)

        self.scr_edit = QLineEdit()
        self.scr_edit.setPlaceholderText("Nhập scramble rồi bấm “Giải”, hoặc nhập màu ở tab Nhập màu")
        self.scr_edit.returnPressed.connect(self._from_scramble)
        btn_scr = QPushButton("Giải")
        btn_scr.clicked.connect(self._from_scramble)
        btn_rand = QPushButton("Scramble ngẫu nhiên")
        btn_rand.clicked.connect(self._random)
        self.method = QComboBox()
        self.method.addItems(METHODS)
        self.method.currentIndexChanged.connect(lambda _: self.solve())
        self.cross_box = QComboBox()
        self.cross_box.addItems(["Cross trắng", "Cross tự chọn màu ngắn nhất", "Cross vàng"])
        self.cross_box.currentIndexChanged.connect(lambda _: self.solve())
        self.f2l_box = QComboBox()
        self.f2l_box.addItems(["F2L không xoay khối", "F2L xoay khối (y)"])
        self.f2l_box.currentIndexChanged.connect(lambda _: self.solve())
        self.diagram = LLDiagram()
        self.diagram.setFixedHeight(220)
        self.diagram.hide()
        self._stage_shown = None

        self.steps = QListWidget()
        self.steps.itemClicked.connect(self._step_clicked)
        self.title = QLabel()
        self.title.setStyleSheet("font-size: 13pt; font-weight: bold;")
        self.title.setWordWrap(True)
        self.moves_lbl = QLabel()
        self.moves_lbl.setWordWrap(True)
        self.moves_lbl.setTextFormat(Qt.RichText)
        self.moves_lbl.setStyleSheet("font-family: Consolas; font-size: 15pt;")
        self.expl = QTextBrowser()
        self.expl.setMaximumHeight(130)
        self.summary = QLabel()
        self.summary.setStyleSheet("color: #9A9A9A;")

        self.btn_first = QPushButton("⏮")
        self.btn_prev = QPushButton("◀ Lùi")
        self.btn_play = QPushButton("▶ Chạy")
        self.btn_next = QPushButton("Tới ▶")
        self.btn_step = QPushButton("Cả giai đoạn ⏩")
        self.btn_last = QPushButton("⏭")
        self.btn_first.clicked.connect(lambda: self.goto(0))
        self.btn_last.clicked.connect(lambda: self.goto(len(self.flat)))
        self.btn_prev.clicked.connect(self.back)
        self.btn_next.clicked.connect(self.forward)
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_step.clicked.connect(self.play_step)
        self.speed = QSlider(Qt.Horizontal)
        self.speed.setRange(80, 900)
        self.speed.setValue(350)
        self.speed.valueChanged.connect(lambda v: setattr(self.cube, "ms_per_turn", v))
        self.cube.ms_per_turn = 350
        for b in (self.btn_first, self.btn_prev, self.btn_play, self.btn_next, self.btn_step, self.btn_last):
            b.setFocusPolicy(Qt.NoFocus)

        top = QHBoxLayout()
        top.addWidget(self.scr_edit, 1)
        top.addWidget(btn_scr)
        top.addWidget(btn_rand)
        top.addWidget(self.method)
        top.addWidget(self.cross_box)
        top.addWidget(self.f2l_box)

        ctr = QHBoxLayout()
        for b in (self.btn_first, self.btn_prev, self.btn_play, self.btn_next, self.btn_step, self.btn_last):
            ctr.addWidget(b)
        ctr.addWidget(QLabel("  Tốc độ"))
        ctr.addWidget(self.speed, 1)

        left = QVBoxLayout()
        left.addWidget(self.cube, 1)
        left.addLayout(ctr)
        left.addWidget(QLabel("Phím tắt: → tới · ← lùi · Space chạy/dừng · Home/End"))

        right = QVBoxLayout()
        right.addWidget(self.summary)
        right.addWidget(self.steps, 1)
        right.addWidget(self.diagram)
        right.addWidget(self.title)
        right.addWidget(self.moves_lbl)
        right.addWidget(self.expl)

        body = QHBoxLayout()
        body.addLayout(left, 3)
        side = QWidget()
        side.setLayout(right)
        side.setMaximumWidth(500)
        body.addWidget(side, 2)

        lay = QVBoxLayout(self)
        lay.addLayout(top)
        lay.addLayout(body, 1)
        self.setFocusPolicy(Qt.StrongFocus)
        for w, k in ((self.method, "tutor/method"), (self.cross_box, "tutor/cross"),
                     (self.f2l_box, "tutor/f2l"), (self.speed, "tutor/speed")):
            w.blockSignals(True)
            settings.bind(w, k)
            w.blockSignals(False)
        self.cube.ms_per_turn = self.speed.value()
        self._random()

    # ---------------- nguồn ----------------
    def set_cube(self, cube: Cube, label: str = "") -> None:
        self.start = cube.copy()
        if label:
            self.scr_edit.setText(label)
        self.solve()

    def _from_scramble(self) -> None:
        try:
            self.set_cube(Cube.from_scramble(self.scr_edit.text()))
        except ValueError as ex:
            self.summary.setText(f"<span style='color:#FF6060'>{ex}</span>")

    def _random(self) -> None:
        sc = generator.generate("state")
        self.set_cube(Cube.from_scramble(sc), notation.to_str(sc))

    def solve(self) -> None:
        self._stop()
        m = self.method.currentIndex()
        self.cross_box.setEnabled(m in (0, 1))
        self.f2l_box.setEnabled(m in (0, 1))
        if m == 3:
            from ..solver.beginner import BeginnerSolver
            self.solution = BeginnerSolver().solve(self.start)
        elif m == 2:
            if not kociemba_adapter.available():
                self.summary.setText("<span style='color:#FF6060'>Chưa có thư viện kociemba — "
                                     "dùng CFOP.</span>")
                self.method.setCurrentIndex(0)
                return
            mv = kociemba_adapter.solve(self.start)
            self.solution = Solution([Step("Kociemba", "Lời giải gần tối ưu", mv,
                                           "Lời giải do máy tìm (thuật toán Two-Phase). Ngắn nhưng "
                                           "không theo quy tắc nào để học — dùng để so sánh / kiểm chứng.")],
                                     "Kociemba")
        else:
            color = ["W", "auto", "Y"][self.cross_box.currentIndex()]
            mode = ["mirror", "rotate"][self.f2l_box.currentIndex()]
            self.solution = CFOPSolver("2-look" if m == 0 else "full", cross_color=color,
                                       f2l_mode=mode).solve(self.start)
        self.flat = [(k, mv) for k, s in enumerate(self.solution.steps) for mv in s.moves]
        self.steps.clear()
        for k, s in enumerate(self.solution.steps):
            n = notation.count_moves(s.moves)
            cnt = f"{n} bước" if n or not s.moves else "xoay khối"
            it = QListWidgetItem(f"{s.stage} · {s.case}   ({cnt})")
            it.setForeground(QColor(theme.STAGE_COLOR.get(s.stage, "#CCCCCC")))
            it.setData(Qt.UserRole, k)
            self.steps.addItem(it)
        self.summary.setText(f"{self.solution.method}: tổng {self.solution.move_count} bước, "
                             f"{len(self.solution.steps)} giai đoạn. Bấm vào một dòng để nhảy tới.")
        self.goto(0)

    # ---------------- điều hướng ----------------
    def _state_at(self, pos: int) -> Cube:
        return self.start.applied([mv for _, mv in self.flat[:pos]])

    def _step_index(self) -> int:
        if not self.flat:
            return 0
        return self.flat[min(self.pos, len(self.flat) - 1)][0]

    def _step_start(self, k: int) -> int:
        return next(i for i, (s, _) in enumerate(self.flat) if s == k) if any(
            s == k for s, _ in self.flat) else self.pos

    def goto(self, pos: int) -> None:
        self._stop()
        self.pos = max(0, min(pos, len(self.flat)))
        self.cube.set_cube(self._state_at(self.pos))
        self._show()

    def forward(self) -> None:
        if self.pos >= len(self.flat):
            return
        if self.cube.busy():
            self.cube.finish()
        _, mv = self.flat[self.pos]
        self.pos += 1
        self.cube.play([mv])
        self._show()

    def back(self) -> None:
        self._stop()
        if self.pos <= 0:
            return
        self.cube.finish()
        self.pos -= 1
        self.cube.play(notation.invert([self.flat[self.pos][1]]))
        self._show()

    def play_step(self) -> None:
        """Chạy hết giai đoạn hiện tại."""
        if self.pos >= len(self.flat):
            return
        k = self.flat[self.pos][0]
        self.cube.finish()
        mvs = []
        while self.pos < len(self.flat) and self.flat[self.pos][0] == k:
            mvs.append(self.flat[self.pos][1])
            self.pos += 1
        self.cube.play(mvs)
        self._show()

    def toggle_play(self) -> None:
        if self.playing:
            self._stop()
        else:
            if self.pos >= len(self.flat):
                self.goto(0)
            self.playing = True
            self.btn_play.setText("⏸ Dừng")
            self.forward()

    def _stop(self) -> None:
        self.playing = False
        self.btn_play.setText("▶ Chạy")

    def _anim_idle(self) -> None:
        if self.playing:
            if self.pos < len(self.flat):
                k_prev = self.flat[self.pos - 1][0] if self.pos else -1
                k_next = self.flat[self.pos][0]
                if k_prev != k_next:  # nghỉ một chút giữa hai giai đoạn
                    QTimer.singleShot(600, lambda: self.playing and self.forward())
                else:
                    self.forward()
            else:
                self._stop()
                self._show()

    def _step_clicked(self, item: QListWidgetItem) -> None:
        k = item.data(Qt.UserRole)
        self.goto(self._step_start(k))
        self.setFocus()

    # ---------------- hiển thị ----------------
    def _show(self) -> None:
        if not self.solution:
            return
        if not self.flat:
            self.title.setText("Khối đã được giải sẵn.")
            self.moves_lbl.setText("")
            self.expl.setText("")
            return
        done = self.pos >= len(self.flat)
        k = self.flat[-1][0] if done else self.flat[self.pos][0]
        step = self.solution.steps[k]
        self.steps.blockSignals(True)
        for r in range(self.steps.count()):
            if self.steps.item(r).data(Qt.UserRole) == k:
                self.steps.setCurrentRow(r)
        self.steps.blockSignals(False)
        start = self._step_start(k)
        offset = self.pos - start
        parts = []
        for i, mv in enumerate(step.moves):
            if i < offset:
                parts.append(f"<span style='color:#6A6A6A'>{mv}</span>")
            elif i == offset and not done:
                parts.append(f"<span style='color:#FFFFFF;background:#2D5BA8'>&nbsp;{mv}&nbsp;</span>")
            else:
                parts.append(f"<span style='color:#E6E6E6'>{mv}</span>")
        color = theme.STAGE_COLOR.get(step.stage, "#CCCCCC")
        self.title.setText(f"<span style='color:{color}'>{step.stage}</span> — {step.case}")
        self.moves_lbl.setText("  ".join(parts) or "(không cần xoay)")
        expl = step.explanation
        if done:
            expl = f"<b style='color:#6FE08A'>Hoàn thành!</b> Tổng {self.solution.move_count} bước.<br><br>" + expl
        self.expl.setHtml(expl)
        self.cube.set_highlight(step.highlight if offset == 0 and not done else [])
        # hình minh họa tầng trên cho OLL/PLL, góc nhìn từ dưới cho Cross
        ll_mode = {"OLL": "oll", "Dấu cộng vàng": "oll", "Lật góc vàng": "oll", "PLL": "pll",
                   "Đổi chỗ góc vàng": "pll", "Đổi chỗ cạnh vàng": "pll"}.get(step.stage)
        if ll_mode and not done:
            self.diagram.set_case(self._state_at(start), ll_mode)
            self.diagram.show()
        else:
            self.diagram.hide()
        stage = None if done else step.stage
        if stage != self._stage_shown:
            if stage in ("Cross", "Tầng 1: cross"):
                self.cube.set_view(self.cube.yaw, -32.0)
            elif self._stage_shown in ("Cross", "Tầng 1: cross"):
                self.cube.set_view(self.cube.yaw, 28.0)
            self._stage_shown = stage

    def keyPressEvent(self, e) -> None:
        k = e.key()
        if k == Qt.Key_Right:
            self._stop(); self.forward()
        elif k == Qt.Key_Left:
            self.back()
        elif k == Qt.Key_Space:
            self.toggle_play()
        elif k == Qt.Key_Home:
            self.goto(0)
        elif k == Qt.Key_End:
            self.goto(len(self.flat))
        else:
            super().keyPressEvent(e)
