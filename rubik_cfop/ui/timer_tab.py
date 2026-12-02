"""Tab "Timer": bấm giờ cho khối thật bằng phím Space theo luật WCA."""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QFileDialog, QGridLayout,
                               QGroupBox, QHBoxLayout, QHeaderView, QInputDialog, QLabel, QMenu,
                               QMessageBox, QPushButton, QSplitter, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from ..core import notation
from ..core.cube import Cube
from ..scramble import generator
from ..timer import stats
from ..timer.stats import DNF, average_of, fmt
from ..timer.storage import Storage
from ..timer.timer import State, Timer
from .net2d import NetWidget
from .widgets import BigClock, ResultChart, fmt_opt
from . import settings, sound


class TimerTab(QWidget):
    def __init__(self, storage: Storage, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.timer = Timer()
        self.timer.on_finish.append(self._finished)
        self.setFocusPolicy(Qt.StrongFocus)

        # --- trái: đồng hồ + scramble ---
        self.session_box = QComboBox()
        self.session_box.setProperty("no_tr", True)  # tên phiên là dữ liệu, không dịch
        self.session_box.setFocusPolicy(Qt.ClickFocus)
        self.session_box.activated.connect(lambda _=None: (self._refresh(), self.setFocus()))
        btn_new_session = QPushButton("+ Phiên")
        btn_new_session.clicked.connect(self._new_session)
        btn_del_session = QPushButton("Xóa phiên")
        btn_del_session.clicked.connect(self._delete_session)
        btn_csv = QPushButton("Xuất CSV")
        btn_csv.clicked.connect(self._export)
        self.chk_insp = QCheckBox("Inspection 15 giây")
        self.chk_insp.setChecked(True)
        self.chk_insp.toggled.connect(lambda v: setattr(self.timer, "inspection", v))
        self.kind = QComboBox()
        self.kind.addItems(["Ngẫu nhiên chuẩn WCA", "25 bước ngẫu nhiên"])
        self.kind.setFocusPolicy(Qt.ClickFocus)
        self.kind.activated.connect(lambda _=None: (self.next_scramble(), self.setFocus()))
        btn_next = QPushButton("Scramble khác")
        btn_next.clicked.connect(self.next_scramble)
        for w in (btn_new_session, btn_del_session, btn_csv, self.chk_insp, btn_next):
            w.setFocusPolicy(Qt.NoFocus)

        self.scramble_lbl = QLabel()
        self.scramble_lbl.setWordWrap(True)
        self.scramble_lbl.setAlignment(Qt.AlignCenter)
        self.scramble_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.scramble_lbl.setStyleSheet("font-size: 15pt; font-family: Consolas;")
        self.clock = BigClock(72)
        self.hint_lbl = QLabel("Giữ Space đến khi số chuyển xanh, thả ra để bắt đầu · bấm phím bất kỳ để dừng · Esc để hủy")
        self.hint_lbl.setAlignment(Qt.AlignCenter)
        self.hint_lbl.setStyleSheet("color: #9A9A9A;")
        self.preview = NetWidget()
        self.preview.setMinimumHeight(170)
        self.preview.setMaximumHeight(240)

        top = QHBoxLayout()
        top.addWidget(QLabel("Phiên:"))
        top.addWidget(self.session_box, 1)
        top.addWidget(btn_new_session)
        top.addWidget(btn_del_session)
        top.addWidget(btn_csv)
        row2 = QHBoxLayout()
        row2.addWidget(self.chk_insp)
        row2.addStretch(1)
        row2.addWidget(self.kind)
        row2.addWidget(btn_next)
        left = QVBoxLayout()
        left.addLayout(top)
        left.addLayout(row2)
        left.addWidget(self.scramble_lbl)
        left.addStretch(1)
        left.addWidget(self.clock)
        left.addWidget(self.hint_lbl)
        left.addStretch(1)
        left.addWidget(self.preview)

        # --- phải: thống kê + danh sách + biểu đồ ---
        self.stat_labels = {}
        g = QGroupBox("Thống kê")
        grid = QGridLayout(g)
        for i, (k, name) in enumerate([("count", "Số lần"), ("best", "Tốt nhất"), ("worst", "Tệ nhất"),
                                       ("mean", "Trung bình"), ("ao5", "ao5"), ("ao12", "ao12"),
                                       ("ao100", "ao100"), ("best_ao5", "ao5 tốt nhất"),
                                       ("best_ao12", "ao12 tốt nhất")]):
            lbl = QLabel("–")
            lbl.setStyleSheet("font-family: Consolas; font-size: 11pt;")
            self.stat_labels[k] = lbl
            grid.addWidget(QLabel(name), i // 3, (i % 3) * 2)
            grid.addWidget(lbl, i // 3, (i % 3) * 2 + 1)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["#", "Kết quả", "ao5", "ao12"])
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._menu)
        self.table.setFocusPolicy(Qt.ClickFocus)
        self.table.itemSelectionChanged.connect(self._show_selected)
        self.detail = QLabel("Chuột phải vào một lần giải để đổi OK / +2 / DNF, ghi chú hoặc xóa.")
        self.detail.setWordWrap(True)
        self.detail.setStyleSheet("color: #9A9A9A;")
        self.chart = ResultChart()

        right = QVBoxLayout()
        right.addWidget(g)
        right.addWidget(self.table, 2)
        right.addWidget(self.detail)
        right.addWidget(self.chart, 1)

        lw, rw = QWidget(), QWidget()
        lw.setLayout(left)
        rw.setLayout(right)
        split = QSplitter()
        split.addWidget(lw)
        split.addWidget(rw)
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 2)
        lay = QVBoxLayout(self)
        lay.addWidget(split)

        self.alarm = sound.InspectionAlarm()
        settings.bind(self.chk_insp, "timer/inspection")
        settings.bind(self.kind, "timer/kind")
        self.timer.inspection = self.chk_insp.isChecked()
        self._tick = QTimer(self)
        self._tick.timeout.connect(self._update)
        self._tick.start(15)
        self._load_sessions(settings.get("timer/session"))
        self.session_box.currentTextChanged.connect(lambda t: settings.put("timer/session", t))
        self.next_scramble()

    # ---------------- phiên ----------------
    def _load_sessions(self, select: str | None = None) -> None:
        names = self.storage.sessions()
        if "Khối thật" not in names:
            self.storage.session("Khối thật")
            names = self.storage.sessions()
        names = [n for n in names if n != "Khối ảo"] + (["Khối ảo"] if "Khối ảo" in names else [])
        self.session_box.clear()
        self.session_box.addItems(names)
        if select:
            self.session_box.setCurrentText(select)
        self._refresh()

    @property
    def session(self) -> str:
        return self.session_box.currentText() or "Khối thật"

    def _new_session(self) -> None:
        name, ok = QInputDialog.getText(self, "Phiên mới", "Tên phiên (vd. OH, 3x3 sáng, thi thử):")
        if ok and name.strip():
            self.storage.session(name.strip())
            self._load_sessions(name.strip())
        self.setFocus()

    def _delete_session(self) -> None:
        if QMessageBox.question(self, "Xóa phiên", f"Xóa phiên “{self.session}” và toàn bộ kết quả? "
                                "Không thể hoàn tác.") == QMessageBox.Yes:
            self.storage.delete_session(self.session)
            self._load_sessions()
        self.setFocus()

    def _export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Xuất CSV", f"{self.session}.csv", "CSV (*.csv)")
        if path:
            self.storage.export_csv(self.session, path)
        self.setFocus()

    # ---------------- scramble ----------------
    def next_scramble(self) -> None:
        sc = generator.generate("state" if self.kind.currentIndex() == 0 else "moves")
        self.timer.scramble = notation.to_str(sc)
        self.scramble_lbl.setText(self.timer.scramble)
        self.preview.set_colors(Cube.from_scramble(sc).colors)

    # ---------------- bàn phím ----------------
    def keyPressEvent(self, e) -> None:
        if e.isAutoRepeat():
            return
        if e.key() == Qt.Key_Escape:
            self.timer.reset()
            return
        if self.timer.state == State.RUNNING or e.key() == Qt.Key_Space:
            self.timer.press()
            return
        super().keyPressEvent(e)

    def keyReleaseEvent(self, e) -> None:
        if e.isAutoRepeat():
            return
        if e.key() == Qt.Key_Space or self.timer.state == State.STOPPED:
            self.timer.release()
            return
        super().keyReleaseEvent(e)

    def _finished(self, solve) -> None:
        self.storage.add(self.session, solve)
        self._refresh()
        self.next_scramble()

    def _update(self) -> None:
        t = self.timer
        t.tick()
        st = t.state
        if st in (State.INSPECTING, State.HOLDING, State.READY) and t.inspection:
            self.alarm.check(t.inspection_elapsed())
        elif st == State.IDLE:
            self.alarm.reset()
        if st == State.INSPECTING:
            self.clock.setText(t.inspection_display())
            self.clock.set_color("#FF4040" if t.inspection_elapsed() > 12 else "#FFB347")
        elif st == State.HOLDING:
            self.clock.set_color("#FF4040")
            if not t.inspection:
                self.clock.setText("0.00")
        elif st == State.READY:
            self.clock.set_color("#6FE08A")
            if not t.inspection:
                self.clock.setText("0.00")
        elif st == State.RUNNING:
            self.clock.set_color("#FFFFFF")
            self.clock.setText(fmt(t.elapsed_ms()))
        elif t.last is not None:
            self.clock.set_color("#FFFFFF")
            txt = fmt(t.last.result_ms)
            if t.last.penalty == "+2":
                txt += "+"
            self.clock.setText(txt)

    # ---------------- danh sách & thống kê ----------------
    def _refresh(self) -> None:
        sv = self.storage.solves(self.session)
        self._solves = sv
        s = stats.summary(sv)
        for k, lbl in self.stat_labels.items():
            lbl.setText(str(s[k]) if k == "count" else fmt_opt(s[k]))
        self.table.setRowCount(len(sv))
        for row, i in enumerate(range(len(sv) - 1, -1, -1)):
            sol = sv[i]
            res = fmt(sol.result_ms) + ("+" if sol.penalty == "+2" else "")
            a5 = average_of(sv[i - 4:i + 1]) if i >= 4 else None
            a12 = average_of(sv[i - 11:i + 1]) if i >= 11 else None
            for col, txt in enumerate([str(i + 1), res, fmt_opt(a5), fmt_opt(a12)]):
                it = QTableWidgetItem(txt)
                it.setTextAlignment(Qt.AlignCenter)
                it.setData(Qt.UserRole, sol.id)
                self.table.setItem(row, col, it)
        self.chart.set_solves(sv)

    def _selected(self):
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return None
        sid = self.table.item(rows[0].row(), 0).data(Qt.UserRole)
        return next((s for s in self._solves if s.id == sid), None)

    def _show_selected(self) -> None:
        s = self._selected()
        if s:
            pen = f" · phạt: {s.penalty}" if s.penalty else ""
            note = f"<br>Ghi chú: {s.note}" if s.note else ""
            self.detail.setText(f"<b>{fmt(s.result_ms)}</b> (đo được {fmt(s.time_ms)}{pen}) · "
                                f"{s.created_at:%d/%m/%Y %H:%M}<br>"
                                f"<span style='font-family:Consolas'>{s.scramble}</span>{note}")
        self.setFocus()  # để phím Space vẫn điều khiển đồng hồ

    def _menu(self, pos) -> None:
        s = self._selected()
        if not s:
            return
        m = QMenu(self)
        a_ok, a_p2, a_dnf = m.addAction("OK"), m.addAction("+2"), m.addAction("DNF")
        a_note = m.addAction("Ghi chú…")
        a_an = m.addAction("Phân tích lần giải…") if s.moves else None
        m.addSeparator()
        a_del = m.addAction("Xóa lần giải này")
        act = m.exec(self.table.viewport().mapToGlobal(pos))
        if act in (a_ok, a_p2, a_dnf):
            self.storage.set_penalty(s.id, {a_ok: None, a_p2: "+2", a_dnf: "DNF"}[act])
        elif act == a_note:
            txt, ok = QInputDialog.getText(self, "Ghi chú", "Ghi chú:", text=s.note)
            if ok:
                self.storage.set_note(s.id, txt)
        elif a_an is not None and act == a_an:
            from ..analysis.reconstruct import analyze
            from .analysis_view import AnalysisDialog
            times = [int(x) for x in s.move_times.split()] if s.move_times else None
            AnalysisDialog(analyze(s.scramble, s.moves, times), parent=self).exec()
        elif act == a_del:
            self.storage.delete(s.id)
        self._refresh()
        self.setFocus()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self._refresh()
        self.setFocus()
