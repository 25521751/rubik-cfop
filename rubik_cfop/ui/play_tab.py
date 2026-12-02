"""Tab "Tự giải": giải trên khối ảo bằng bàn phím / chuột, có scramble, timer, gợi ý, xem lại."""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel,
                               QPushButton, QSlider, QVBoxLayout, QWidget)

from ..core import notation
from ..core.cube import Cube
from ..play.keymap import LAYOUTS
from ..play.session import VirtualSession
from ..timer import stats
from ..timer.stats import fmt
from ..timer.storage import Storage
from ..timer.timer import State, Timer
from . import theme
from .cube3d import Cube3DWidget
from .widgets import BigClock, fmt_opt
from . import settings, sound

SESSION = "Khối ảo"

HELP = {
    "simple": "Phím: R L U D F B (Shift = ngược chiều) · M E S · x y z (xoay khối)",
    "cstimer": "Kiểu csTimer: I/K=R/R' · D/E=L/L' · J/F=U/U' · S/L=D/D' · H/G=F/F' · W/O=B/B' · ;/A=y/y' · T/B=x/x'",
}


def _nofocus(*ws):
    for w in ws:
        w.setFocusPolicy(Qt.NoFocus)


class PlayTab(QWidget):
    def __init__(self, storage: Storage, parent=None, link=None):
        super().__init__(parent)
        self.storage = storage
        from ..smartcube.link import SmartCubeLink
        self.link = link or SmartCubeLink(self)
        self.smart_state = None        # trạng thái khối thật (theo dõi qua Bluetooth)
        self.smart_queue = []          # các bước còn phải xoay để khớp scramble
        self.link.moved.connect(self._smart_move)
        self.link.faceletsReceived.connect(self._smart_facelets)
        self.link.battery.connect(lambda b: self.smart_lbl.setText(f"{self.link.device_name} · pin {b}%"))
        self.link.connectedChanged.connect(self._smart_connected)
        self.session = VirtualSession(timer=Timer())
        self.replaying = False
        self.setFocusPolicy(Qt.StrongFocus)

        self.cube = Cube3DWidget()
        self.cube.setFocusPolicy(Qt.NoFocus)
        self.cube.userMove.connect(self._user_move)
        self.cube.idle.connect(self._anim_idle)

        self.clock = BigClock(48)
        self.scramble_lbl = QLabel("Bấm “Scramble mới” (hoặc phím Enter) để bắt đầu.")
        self.scramble_lbl.setWordWrap(True)
        self.scramble_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.scramble_lbl.setStyleSheet("font-size: 12pt; font-family: Consolas;")
        self.info = QLabel("")
        self.info.setWordWrap(True)

        self.btn_new = QPushButton("Scramble mới  (Enter)")
        self.btn_new.clicked.connect(self.new_scramble)
        self.kind = QComboBox()
        self.kind.addItems(["Ngẫu nhiên chuẩn WCA", "25 bước ngẫu nhiên"])
        self.chk_insp = QCheckBox("Inspection 15 giây")
        self.chk_insp.setChecked(True)
        self.chk_practice = QCheckBox("Chế độ luyện (không tính giờ, cho hoàn tác)")
        self.chk_practice.toggled.connect(self._practice_toggled)
        self.btn_hint = QPushButton("Gợi ý  (Ctrl+H)")
        self.btn_hint.clicked.connect(self.hint)
        self.btn_undo = QPushButton("Hoàn tác  (Ctrl+Z)")
        self.btn_undo.clicked.connect(self.undo)
        self.btn_replay = QPushButton("Xem lại lần giải")
        self.btn_replay.clicked.connect(self.replay)
        self.btn_analyze = QPushButton("Phân tích lần giải")
        self.btn_analyze.clicked.connect(self.analyze)
        self.btn_analyze.setFocusPolicy(Qt.NoFocus)
        self.btn_smart = QPushButton("Khối Bluetooth…")
        self.btn_smart.setFocusPolicy(Qt.NoFocus)
        self.btn_smart.clicked.connect(self.open_smartcube)
        self.btn_view = QPushButton("Đặt lại góc nhìn")
        self.btn_view.clicked.connect(self.cube.reset_view)
        self.keymap = QComboBox()
        self.keymap.addItems(["simple", "cstimer"])
        self.keymap.currentTextChanged.connect(self._keymap_changed)
        self.speed = QSlider(Qt.Horizontal)
        self.speed.setRange(0, 400)
        self.speed.setValue(120)
        self.speed.valueChanged.connect(lambda v: setattr(self.cube, "ms_per_turn", v))
        self.cube.ms_per_turn = 120
        self.help_lbl = QLabel(HELP["simple"])
        self.help_lbl.setWordWrap(True)
        self.help_lbl.setStyleSheet("color: #9A9A9A;")
        self.stats_lbl = QLabel()
        self.stats_lbl.setStyleSheet("font-family: Consolas;")
        _nofocus(self.btn_new, self.chk_insp, self.chk_practice, self.btn_hint, self.btn_undo,
                 self.btn_replay, self.btn_view, self.speed)
        for cb in (self.kind, self.keymap):
            cb.setFocusPolicy(Qt.ClickFocus)
            cb.activated.connect(lambda _=None: self.setFocus())

        right = QVBoxLayout()
        right.addWidget(self.clock)
        right.addWidget(self.scramble_lbl)
        row = QHBoxLayout()
        row.addWidget(self.btn_new)
        row.addWidget(self.kind)
        right.addLayout(row)
        right.addWidget(self.chk_insp)
        right.addWidget(self.chk_practice)
        row = QHBoxLayout()
        row.addWidget(self.btn_hint)
        row.addWidget(self.btn_undo)
        right.addLayout(row)
        right.addWidget(self.info)
        row = QHBoxLayout()
        row.addWidget(self.btn_smart)
        self.smart_lbl = QLabel("Chưa kết nối khối Bluetooth")
        self.smart_lbl.setStyleSheet("color: #9A9A9A;")
        row.addWidget(self.smart_lbl, 1)
        right.addLayout(row)
        g = QGroupBox("Điều khiển")
        f = QFormLayout(g)
        f.addRow("Bố trí phím", self.keymap)
        f.addRow("Tốc độ hoạt hình", self.speed)
        f.addRow(self.help_lbl)
        mouse = QLabel("Chuột: kéo trên ô màu = xoay lớp · kéo chỗ trống = xoay góc nhìn · nháy đúp = đặt lại")
        mouse.setWordWrap(True)
        mouse.setStyleSheet("color: #9A9A9A;")
        f.addRow(mouse)
        row = QHBoxLayout()
        row.addWidget(self.btn_replay)
        row.addWidget(self.btn_analyze)
        row.addWidget(self.btn_view)
        f.addRow(row)
        right.addWidget(g)
        g2 = QGroupBox("Thống kê (khối ảo)")
        v2 = QVBoxLayout(g2)
        v2.addWidget(self.stats_lbl)
        right.addWidget(g2)
        right.addStretch(1)

        lay = QHBoxLayout(self)
        lay.addWidget(self.cube, 3)
        side = QWidget()
        side.setLayout(right)
        side.setMaximumWidth(460)
        lay.addWidget(side, 2)

        self.chk_sound = QCheckBox("Âm báo inspection (8 s, 12 s)")
        self.chk_sound.setChecked(True)
        self.chk_sound.setFocusPolicy(Qt.NoFocus)
        self.chk_sound.toggled.connect(lambda v: setattr(sound, "enabled", v))
        right.insertWidget(right.indexOf(self.chk_practice) + 1, self.chk_sound)
        self.alarm = sound.InspectionAlarm()
        for w, k in ((self.kind, "play/kind"), (self.chk_insp, "play/inspection"),
                     (self.keymap, "play/keymap"), (self.speed, "play/speed"), (self.chk_sound, "sound")):
            settings.bind(w, k)
        sound.enabled = self.chk_sound.isChecked()
        self._tick = QTimer(self)
        self._tick.timeout.connect(self._update_clock)
        self._tick.start(30)
        self._refresh_stats()

    # ---------------- hành động ----------------
    def new_scramble(self) -> None:
        self.cube.finish()
        self.replaying = False
        self.session.timer.inspection = self.chk_insp.isChecked()
        self.session.practice = self.chk_practice.isChecked()
        self.session.timer.reset()
        kind = "state" if self.kind.currentIndex() == 0 else "moves"
        sc = self.session.new_scramble(kind)
        self.alarm.reset()
        if self.link.connected and self.smart_state is not None:
            self._smart_prepare()
            return
        self.cube.set_highlight([])
        self.cube.set_cube(self.session.cube)
        self.scramble_lbl.setText(notation.to_str(sc))
        self.info.setText("Inspection đã bắt đầu — bước xoay đầu tiên sẽ bấm giờ."
                          if self.session.timer.inspection and not self.session.practice else
                          "Bước xoay đầu tiên sẽ bấm giờ." if not self.session.practice else
                          "Chế độ luyện: không tính giờ, có thể hoàn tác.")
        self.setFocus()

    def _apply(self, mv: str) -> None:
        if self.replaying:
            return
        self.cube.set_highlight([])
        result = self.session.move(mv)
        self.cube.play([mv])
        if result is not None:
            self.storage.add(SESSION, result)
            tps = self.session.replay().tps if self.session.replay() else 0
            pen = f" ({result.penalty})" if result.penalty else ""
            note = " — đã dùng gợi ý" if self.session.used_hint else ""
            summary = ""
            try:
                from ..analysis.reconstruct import analyze
                self._last_analysis = analyze(self.session.scramble, self.session.history, self.session.times)
                if self._last_analysis.is_cfop:
                    summary = "<br>" + " · ".join(
                        f"{st.name} {st.count} bước" + (f" {st.time_ms / 1000:.1f}s" if st.time_ms else "")
                        for st in self._last_analysis.stages)
            except Exception:
                self._last_analysis = None
            self.info.setText(f"Hoàn thành! {fmt(result.result_ms)}{pen} · "
                              f"{notation.count_moves(self.session.history)} bước · {tps:.2f} TPS{note}"
                              f"{summary}<br><i>Bấm “Phân tích lần giải” để xem chi tiết.</i>")
            self._refresh_stats()
        elif self.session.practice and self.session.cube.is_solved() and self.session.history:
            self.info.setText(f"Đã giải xong (chế độ luyện) — {notation.count_moves(self.session.history)} bước.")

    def _user_move(self, mv: str) -> None:
        self._apply(mv)

    def _anim_idle(self) -> None:
        if self.replaying:
            self.replaying = False
            self.info.setText("Xem lại xong.")

    def hint(self) -> None:
        if self.session.cube.is_solved():
            return
        step = self.session.hint()
        if step:
            self.cube.set_highlight(step.highlight)
            self.info.setText(f"<b>Gợi ý — {step.stage}: {step.case}</b><br>"
                              f"<span style='font-family:Consolas;font-size:12pt'>{notation.to_str(step.moves)}</span><br>"
                              f"{step.explanation}<br><i>Lần giải này sẽ được đánh dấu “dùng gợi ý”.</i>")

    def undo(self) -> None:
        if not self.session.practice:
            self.info.setText("Hoàn tác chỉ dùng được trong chế độ luyện.")
            return
        if self.session.history:
            last = self.session.history[-1]
            self.session.undo()
            self.cube.play(notation.invert([last]))

    def replay(self) -> None:
        rp = self.session.replay()
        if rp is None:
            self.info.setText("Chưa có lần giải nào để xem lại.")
            return
        from ..core.cube import Cube
        self.replaying = True
        self.cube.set_cube(Cube.from_scramble(rp.scramble))
        self.cube.play(rp.moves)
        self.info.setText(f"Đang xem lại: {len(rp.moves)} bước, {fmt(rp.time_ms)}, {rp.tps:.2f} TPS")

    def _practice_toggled(self, on: bool) -> None:
        self.session.practice = on
        if on:
            self.session.timer.reset()

    def _keymap_changed(self, name: str) -> None:
        self.help_lbl.setText(HELP[name])
        self.setFocus()

    # ---------------- bàn phím ----------------
    def keyPressEvent(self, e) -> None:
        mods = e.modifiers()
        if e.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.new_scramble()
            return
        if mods & Qt.ControlModifier:
            if e.key() == Qt.Key_Z:
                self.undo()
            elif e.key() == Qt.Key_H:
                self.hint()
            return
        if e.isAutoRepeat():
            return
        mv = LAYOUTS[self.keymap.currentText()].get(e.text())
        if mv and self.session.scramble:
            self._apply(mv)
        else:
            super().keyPressEvent(e)

    # ---------------- hiển thị ----------------
    def _update_clock(self) -> None:
        t = self.session.timer
        if self.session.practice:
            self.clock.setText("Luyện tập")
            self.clock.set_color("#9A9A9A")
            return
        if t.state == State.INSPECTING:
            self.alarm.check(t.inspection_elapsed())
            self.clock.setText(t.inspection_display())
            self.clock.set_color("#FF4040" if t.inspection_elapsed() > 12 else "#FFB347")
        elif t.state == State.RUNNING:
            self.clock.setText(fmt(t.elapsed_ms()))
            self.clock.set_color("#FFFFFF")
        elif t.state == State.STOPPED and t.last:
            self.clock.setText(fmt(t.last.result_ms) + (" (+2)" if t.last.penalty == "+2" else ""))
            self.clock.set_color("#6FE08A")
        elif t.state == State.READY:
            self.clock.setText("0.00")
            self.clock.set_color("#6FE08A")

    def _refresh_stats(self) -> None:
        sv = self.storage.solves(SESSION)
        s = stats.summary(sv)
        self.stats_lbl.setText(
            f"Số lần: {s['count']}\nTốt nhất: {fmt_opt(s['best'])}\n"
            f"ao5: {fmt_opt(s['ao5'])}   ao12: {fmt_opt(s['ao12'])}\n"
            f"ao5 tốt nhất: {fmt_opt(s['best_ao5'])}")

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self.setFocus()

    def analyze(self) -> None:
        an = getattr(self, "_last_analysis", None)
        if an is None:
            self.info.setText("Chưa có lần giải nào (đã tính giờ) để phân tích.")
            return
        from .analysis_view import AnalysisDialog
        AnalysisDialog(an, parent=self).exec()
        self.setFocus()

    # ---------------- khối Bluetooth ----------------
    def open_smartcube(self) -> None:
        from .smartcube_dialog import SmartCubeDialog
        SmartCubeDialog(self.link, self).exec()
        self.setFocus()

    def _smart_connected(self, on: bool) -> None:
        if on:
            self.smart_lbl.setText(f"Đã kết nối: {self.link.device_name}")
            self.smart_lbl.setStyleSheet("color: #6FE08A;")
            self.info.setText("Khối Bluetooth đã kết nối. Bấm “Scramble mới”, xoay khối thật theo hướng dẫn; "
                              "khi khớp scramble, inspection tự bắt đầu và đồng hồ chạy ở bước xoay đầu tiên.")
        else:
            self.smart_lbl.setText("Chưa kết nối khối Bluetooth")
            self.smart_lbl.setStyleSheet("color: #9A9A9A;")
            self.smart_state = None
            self.smart_queue = []

    def _smart_facelets(self, colors: str) -> None:
        from ..core.cube import Cube
        cube = Cube(colors)
        if self.smart_state is None or self.smart_state != cube:
            self.smart_state = cube          # đồng bộ lại (lần đầu, hoặc khi lỡ mất vài bước)
            if not self.session.scramble or self.smart_queue:
                self.cube.set_cube(cube)
                if self.smart_queue:
                    self._smart_prepare()

    def _smart_prepare(self) -> None:
        """Tính các bước khối thật cần xoay để tới đúng trạng thái scramble."""
        from ..core.cube import Cube
        target = Cube.from_scramble(self.session.scramble)
        self.session.timer.reset()
        self.cube.set_cube(self.smart_state)
        if self.smart_state == target:
            self._smart_start()
            return
        if self.smart_state.is_solved():
            seq = list(self.session.scramble)
        else:
            from ..solver import kociemba_adapter
            if kociemba_adapter.available():
                fix = kociemba_adapter.solve(self.smart_state) + notation.invert(kociemba_adapter.solve(target))
                seq = notation.simplify(fix)
            else:
                seq = list(self.session.scramble)
                self.info.setText("Hãy giải khối thật về trạng thái đã giải trước, rồi xoay theo scramble.")
        self.smart_queue = [m for mv in seq for m in self._quarters(mv)]
        self._smart_show_queue()

    @staticmethod
    def _quarters(mv: str):
        base, cnt = notation.split(mv)
        return [base] * 2 if cnt == 2 else [mv]

    def _smart_show_queue(self) -> None:
        nxt = " ".join(self.smart_queue[:12])
        self.info.setText(f"<b>Xoay khối thật theo:</b><br><span style='font-family:Consolas;font-size:13pt'>"
                          f"{nxt}{' …' if len(self.smart_queue) > 12 else ''}</span><br>"
                          f"Còn {len(self.smart_queue)} bước (R2 = hai lần R).")

    def _smart_start(self) -> None:
        from ..core.cube import Cube
        self.smart_queue = []
        self.session.cube = self.smart_state.copy()
        self.session.history, self.session.times = [], []
        self.session.timer.inspection = self.chk_insp.isChecked()
        self.session.timer.start_virtual(notation.to_str(self.session.scramble))
        self.alarm.reset()
        self.info.setText("Khối đã khớp scramble — inspection bắt đầu! Đồng hồ chạy ở bước xoay đầu tiên.")

    def _smart_move(self, mv: str) -> None:
        if self.smart_state is None:
            return
        self.smart_state.apply([mv])
        if self.smart_queue:  # đang xáo theo scramble
            self.cube.play([mv])
            if mv == self.smart_queue[0]:
                self.smart_queue.pop(0)
            else:
                self.smart_queue.insert(0, notation.invert([mv])[0])  # xoay nhầm: xoay ngược lại bước vừa rồi
            if not self.smart_queue or self.smart_state == Cube.from_scramble(self.session.scramble):
                self._smart_start()
            else:
                self._smart_show_queue()
            return
        if self.session.scramble and self.session.timer.state in (State.INSPECTING, State.READY, State.RUNNING):
            self._apply(mv)
        else:
            self.cube.play([mv])
