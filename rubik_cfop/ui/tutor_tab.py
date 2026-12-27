"""Tab "Hướng dẫn": xem lời giải CFOP từng giai đoạn, từng bước xoay, có hoạt hình 3D."""
from __future__ import annotations

from typing import List, Tuple

from PySide6.QtCore import QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QSlider, QStyle, QStyledItemDelegate, QTextBrowser, QVBoxLayout, QWidget)

from ..core import notation
from ..i18n import tr
from ..core.cube import Cube
from ..scramble import generator
from ..solver import kociemba_adapter
from ..solver.cfop.solver import CFOPSolver, Solution, Step
from . import theme
from .cube3d import Cube3DWidget
from .ll_diagram import LLDiagram
from .widgets import Button, Card, role, row
from . import settings

METHODS = ["CFOP 2-look (dễ học)", "CFOP đầy đủ", "Giải nhanh (Kociemba)", "Người mới: từng tầng (dễ nhất)"]


class StepDelegate(QStyledItemDelegate):
    """Dòng giai đoạn: vạch màu + tên giai đoạn, tình huống, số bước; dòng đang học được tô nền."""

    def sizeHint(self, option, index) -> QSize:
        return QSize(100, 32)

    def paint(self, p, option, index) -> None:
        stage, case, cnt = index.data(Qt.UserRole + 1)
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(option.rect).adjusted(0, 1, -2, -1)
        sel = bool(option.state & QStyle.State_Selected)
        if sel or option.state & QStyle.State_MouseOver:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(theme.HOVER if sel else theme.CARD_HI))
            p.drawRoundedRect(r, 6, 6)
        col = QColor(theme.STAGE_COLOR.get(stage, theme.MUTED))
        p.setPen(Qt.NoPen)
        p.setBrush(col)
        p.drawRoundedRect(QRectF(r.left() + 5, r.top() + 7, 4, r.height() - 14), 2, 2)
        f = QFont(option.font)
        f.setBold(True)
        p.setFont(f)
        fm = p.fontMetrics()
        p.setPen(col)
        name = tr(stage)
        w = max(52, fm.horizontalAdvance(name) + 12)
        p.drawText(QRectF(r.left() + 18, r.top(), w, r.height()), Qt.AlignVCenter, name)
        f.setBold(sel)
        p.setFont(f)
        fm = p.fontMetrics()
        p.setPen(QColor(theme.MUTED))
        cnt = tr(cnt)
        cw = fm.horizontalAdvance(cnt) + 10
        p.drawText(QRectF(r.right() - cw - 6, r.top(), cw, r.height()), Qt.AlignVCenter | Qt.AlignRight, cnt)
        p.setPen(QPen(QColor(theme.TEXT)))
        room = r.width() - 18 - w - cw - 12
        p.drawText(QRectF(r.left() + 18 + w, r.top(), room, r.height()), Qt.AlignVCenter,
                   fm.elidedText(tr(case), Qt.ElideRight, int(room)))
        p.restore()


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
        btn_scr = Button("Giải", "right", variant="primary")
        btn_scr.clicked.connect(self._from_scramble)
        btn_rand = Button("Scramble ngẫu nhiên", "shuffle")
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
        self.diagram.setFixedSize(150, 150)
        self.diagram.hide()
        self._stage_shown = None

        self.steps = QListWidget()
        self.steps.setItemDelegate(StepDelegate(self.steps))
        self.steps.setMouseTracking(True)
        self.steps.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.steps.itemClicked.connect(self._step_clicked)
        self.title = QLabel()
        self.title.setStyleSheet("font-size: 13pt; font-weight: 600;")
        self.title.setWordWrap(True)
        self.moves_lbl = QLabel()
        self.moves_lbl.setWordWrap(True)
        self.moves_lbl.setTextFormat(Qt.RichText)
        self.moves_lbl.setStyleSheet(f"font-family: {theme.MONO}; font-size: 16pt;")
        self.expl = role(QTextBrowser(), "plain")
        self.expl.document().setDocumentMargin(0)
        self.expl.setFixedHeight(150)
        self.summary = role(QLabel(), "small")
        self.summary.setWordWrap(True)

        self.btn_first = Button("", "first", variant="ghost", tip="Về đầu (Home)")
        self.btn_prev = Button("", "prev", tip="Lùi một bước (←)")
        self.btn_play = Button("Chạy", "play", variant="primary", tip="Chạy / dừng (Space)")
        self.btn_play.setMinimumWidth(96)
        self.btn_next = Button("", "next", tip="Tới một bước (→)")
        self.btn_step = Button("Cả giai đoạn", "stage", tip="Chạy hết giai đoạn hiện tại")
        self.btn_last = Button("", "last", variant="ghost", tip="Tới cuối (End)")
        self.btn_first.clicked.connect(lambda: self.goto(0))
        self.btn_last.clicked.connect(lambda: self.goto(len(self.flat)))
        self.btn_prev.clicked.connect(self.back)
        self.btn_next.clicked.connect(self.forward)
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_step.clicked.connect(self.play_step)
        self.speed = QSlider(Qt.Horizontal)
        self.speed.setRange(80, 900)
        self.speed.setValue(350)
        self.speed.setInvertedAppearance(True)       # sang phải = nhanh hơn
        self.speed.setMaximumWidth(170)
        self.speed.setToolTip("Tốc độ hoạt hình")
        self.speed.valueChanged.connect(lambda v: setattr(self.cube, "ms_per_turn", v))
        self.cube.ms_per_turn = 350
        self.seek = QSlider(Qt.Horizontal)           # thanh tiến trình: kéo để tua
        self.seek.setToolTip("Kéo để tua tới bước bất kỳ")
        self.seek.sliderMoved.connect(self.goto)
        self.seek.actionTriggered.connect(lambda _a: self.goto(self.seek.sliderPosition()))
        self.pos_lbl = role(QLabel("0 / 0"), "small")
        self.pos_lbl.setMinimumWidth(62)
        self.pos_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        for b in (self.btn_first, self.btn_prev, self.btn_play, self.btn_next, self.btn_step, self.btn_last,
                  self.seek, self.speed):
            b.setFocusPolicy(Qt.NoFocus)

        top = Card(spacing=10, margin=14)
        top.body.addLayout(row((self.scr_edit, 1), btn_scr, btn_rand))
        top.body.addLayout(row((self.method, 6), (self.cross_box, 5), (self.f2l_box, 6)))

        stage = Card(spacing=8)
        stage.body.addWidget(self.cube, 1)
        stage.body.addLayout(row((self.seek, 1), self.pos_lbl))
        stage.body.addLayout(row(self.btn_first, self.btn_prev, self.btn_play, self.btn_next, self.btn_last,
                                 None, self.btn_step))
        self.scr_edit.setMinimumWidth(150)
        keys = role(QLabel("Phím tắt: → tới · ← lùi · Space chạy/dừng · Home/End"), "small")
        stage.body.addLayout(row(keys, None, role(QLabel("Tốc độ"), "small"), (self.speed, 1)))

        c_now = Card(margin=16)
        c_now.body.addWidget(self.title)
        c_now.body.addWidget(self.moves_lbl)
        c_now.body.addLayout(row((self.expl, 1), self.diagram, spacing=12))
        c_steps = Card(margin=10, spacing=6)
        c_steps.body.addWidget(self.summary)
        c_steps.body.addWidget(self.steps, 1)
        side = QWidget()
        side.setFixedWidth(392)
        right = QVBoxLayout(side)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(12)
        right.addWidget(c_now)
        right.addWidget(c_steps, 1)

        left = QVBoxLayout()
        left.setSpacing(12)
        left.addWidget(top)
        left.addWidget(stage, 1)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)
        lay.addLayout(left, 1)
        lay.addWidget(side)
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
            self.summary.setText(f"<span style='color:#F87171'>{ex}</span>")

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
                self.summary.setText("<span style='color:#F87171'>Chưa có thư viện kociemba — "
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
            it.setForeground(QColor(theme.STAGE_COLOR.get(s.stage, theme.MUTED)))
            it.setData(Qt.UserRole, k)
            it.setData(Qt.UserRole + 1, (s.stage, s.case, cnt))
            it.setToolTip(tr(s.case))
            self.steps.addItem(it)
        self.summary.setText(f"{self.solution.method}: tổng {self.solution.move_count} bước, "
                             f"{len(self.solution.steps)} giai đoạn. Bấm vào một dòng để nhảy tới.")
        self.seek.setRange(0, len(self.flat))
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
            self.btn_play.setText("Dừng")
            self.btn_play.set_icon("pause")
            self.forward()

    def _stop(self) -> None:
        self.playing = False
        self.btn_play.setText("Chạy")
        self.btn_play.set_icon("play")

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
        self.seek.blockSignals(True)
        self.seek.setValue(self.pos)
        self.seek.blockSignals(False)
        self.pos_lbl.setText(f"{self.pos} / {len(self.flat)}")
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
                parts.append(f"<span style='color:{theme.DISABLED}'>{mv}</span>")
            elif i == offset and not done:
                parts.append(f"<span style='color:#FFFFFF;background:{theme.PRIMARY}'>&nbsp;{mv}&nbsp;</span>")
            else:
                parts.append(f"<span style='color:{theme.TEXT}'>{mv}</span>")
        color = theme.STAGE_COLOR.get(step.stage, theme.MUTED)
        self.title.setText(f"<span style='color:{color}'>{step.stage}</span> — {step.case}")
        self.moves_lbl.setText("  ".join(parts) or "(không cần xoay)")
        expl = step.explanation
        if done:
            expl = f"<b style='color:#34D399'>Hoàn thành!</b> Tổng {self.solution.move_count} bước.<br><br>" + expl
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
