"""Tab "Timer": bấm giờ cho khối thật bằng phím Space theo luật WCA."""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QComboBox, QFileDialog, QGridLayout, QHeaderView,
                               QInputDialog, QLabel, QMenu, QMessageBox, QSplitter, QTableWidgetItem,
                               QVBoxLayout, QWidget)
from PySide6.QtGui import QColor

from ..core import notation
from ..core.cube import Cube
from ..scramble import generator
from ..timer import stats
from ..timer.stats import DNF, average_of, fmt
from ..timer.storage import Storage
from ..timer.timer import State, Timer
from .net2d import NetWidget
from .widgets import (BigClock, Button, Card, HintTable, ResultChart, StatTile, Switch, fmt_opt, role, row)
from . import settings, sound, theme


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
        btn_new_session = Button("", "plus", tip="Phiên mới")
        btn_new_session.clicked.connect(self._new_session)
        btn_del_session = Button("", "trash", tip="Xóa phiên")
        btn_del_session.clicked.connect(self._delete_session)
        btn_csv = Button("Xuất CSV", "download")
        btn_csv.clicked.connect(self._export)
        self.chk_insp = Switch("Inspection 15 giây")
        self.chk_insp.setChecked(True)
        self.chk_insp.toggled.connect(lambda v: setattr(self.timer, "inspection", v))
        self.kind = QComboBox()
        self.kind.addItems(["Ngẫu nhiên chuẩn WCA", "25 bước ngẫu nhiên"])
        self.kind.setFocusPolicy(Qt.ClickFocus)
        self.kind.activated.connect(lambda _=None: (self.next_scramble(), self.setFocus()))
        btn_next = Button("Scramble khác", "shuffle")
        btn_next.clicked.connect(self.next_scramble)
        btn_copy = Button("", "copy", variant="ghost", tip="Sao chép scramble")
        btn_copy.clicked.connect(lambda: QApplication.clipboard().setText(self.timer.scramble))
        for w in (btn_new_session, btn_del_session, btn_csv, self.chk_insp, btn_next, btn_copy):
            w.setFocusPolicy(Qt.NoFocus)

        self.scramble_lbl = role(QLabel(), "scramble")
        self.scramble_lbl.setWordWrap(True)
        self.scramble_lbl.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        self.scramble_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.clock = BigClock(92)
        self.hint_lbl = role(QLabel("Giữ Space đến khi số chuyển xanh, thả ra để bắt đầu · bấm phím bất kỳ để dừng · "
                                    "Esc để hủy"), "small")
        self.hint_lbl.setAlignment(Qt.AlignCenter)
        self.hint_lbl.setWordWrap(True)
        self.preview = NetWidget()
        self.preview.setMinimumHeight(150)
        self.preview.setMaximumHeight(220)

        scr = Card(spacing=12)
        scr.body.addLayout(row((self.scramble_lbl, 1), btn_copy))
        scr.body.addLayout(row(btn_next, self.kind, None, self.chk_insp))
        stage = Card(spacing=6)
        stage.body.addStretch(1)
        stage.body.addWidget(self.clock)
        stage.body.addWidget(self.hint_lbl)
        stage.body.addStretch(1)
        stage.body.addWidget(self.preview)
        left = QVBoxLayout()
        left.setContentsMargins(0, 0, 0, 0)
        left.setSpacing(12)
        left.addWidget(scr)
        left.addWidget(stage, 1)

        # --- phải: phiên + thống kê + biểu đồ + danh sách ---
        self.stat_labels = {}
        c_stat = Card()
        c_stat.body.addLayout(row((self.session_box, 1), btn_new_session, btn_del_session, btn_csv))
        grid = QGridLayout()
        grid.setSpacing(8)
        for i, (k, name) in enumerate([("best", "Tốt nhất"), ("ao5", "ao5"), ("ao12", "ao12"), ("ao100", "ao100"),
                                       ("mean", "Trung bình"), ("best_ao5", "ao5 tốt nhất"),
                                       ("best_ao12", "ao12 tốt nhất"), ("worst", "Tệ nhất"), ("count", "Số lần")]):
            t = StatTile(name, hero=k == "best")
            self.stat_labels[k] = t.value
            grid.addWidget(t, i // 3, i % 3)
            grid.setColumnStretch(i % 3, 1)
        c_stat.body.addLayout(grid)
        self.chart = ResultChart()
        c_chart = Card(margin=14)
        c_chart.body.addWidget(self.chart)
        self.table = HintTable(0, 4, "Chưa có lần giải nào — giữ Space để bắt đầu lần đầu tiên.")
        self.table.setHorizontalHeaderLabels(["#", "Kết quả", "ao5", "ao12"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._menu)
        self.table.setFocusPolicy(Qt.ClickFocus)
        self.table.itemSelectionChanged.connect(self._show_selected)
        self.detail = role(QLabel("Chuột phải vào một lần giải để đổi OK / +2 / DNF, ghi chú hoặc xóa."), "small")
        self.detail.setWordWrap(True)
        c_table = Card(margin=10, spacing=6)
        c_table.body.addWidget(self.table, 1)
        c_table.body.addWidget(self.detail)

        right = QVBoxLayout()
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(12)
        right.addWidget(c_stat)
        right.addWidget(c_chart, 2)
        right.addWidget(c_table, 3)

        lw, rw = QWidget(), QWidget()
        lw.setLayout(left)
        rw.setLayout(right)
        rw.setMinimumWidth(400)
        split = QSplitter()
        split.setChildrenCollapsible(False)
        split.setHandleWidth(12)
        split.addWidget(lw)
        split.addWidget(rw)
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 2)
        split.setSizes([680, 420])
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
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
            self.clock.set_color(theme.DANGER if t.inspection_elapsed() > 12 else theme.WARNING)
        elif st == State.HOLDING:
            self.clock.set_color(theme.DANGER)
            if not t.inspection:
                self.clock.setText("0.00")
        elif st == State.READY:
            self.clock.set_color(theme.SUCCESS)
            if not t.inspection:
                self.clock.setText("0.00")
        elif st == State.RUNNING:
            self.clock.set_color(theme.TEXT)
            self.clock.setText(fmt(t.elapsed_ms()))
        elif t.last is not None:
            self.clock.set_color(theme.TEXT)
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
        best = s["best"]
        for row, i in enumerate(range(len(sv) - 1, -1, -1)):
            sol = sv[i]
            res = fmt(sol.result_ms) + ("+" if sol.penalty == "+2" else "")
            a5 = average_of(sv[i - 4:i + 1]) if i >= 4 else None
            a12 = average_of(sv[i - 11:i + 1]) if i >= 11 else None
            for col, txt in enumerate([str(i + 1), res, fmt_opt(a5), fmt_opt(a12)]):
                it = QTableWidgetItem(txt)
                it.setTextAlignment(Qt.AlignCenter)
                it.setData(Qt.UserRole, sol.id)
                if col == 1 and sol.result_ms == DNF:
                    it.setForeground(QColor(theme.DANGER))
                elif col == 1 and sol.result_ms == best:
                    it.setForeground(QColor(theme.SUCCESS))
                elif col != 1:
                    it.setForeground(QColor(theme.MUTED))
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
