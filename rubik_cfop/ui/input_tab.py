"""Tab "Nhập màu": người chơi tô 54 ô theo khối thật, chương trình kiểm tra hợp lệ rồi giải."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QGridLayout, QGroupBox, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout,
                               QWidget)

from ..core.cube import CENTERS, SOLVED_COLORS, Cube
from ..core.validate import validate
from . import theme
from .net2d import NetWidget

GUIDE = (
    "<b>Cách cầm khối khi nhập</b> (tâm trắng ở trên, tâm xanh lá ở trước):<br>"
    "• <b>F, R, B, L</b>: xoay cả khối quanh trục dọc, mỗi mặt nhìn thẳng, giữ trắng ở trên.<br>"
    "• <b>U</b>: từ mặt F, lật khối để nhìn mặt trắng; hàng dưới cùng của U là hàng giáp mặt F.<br>"
    "• <b>D</b>: từ mặt F, lật khối để nhìn mặt vàng; hàng trên cùng của D là hàng giáp mặt F.<br>"
    "Chuột trái: tô · Chuột phải: xóa ô · Phím W Y R O G B: chọn màu (và tô ô có viền đứt nếu bật nhập bằng bàn phím) · "
    "← → di chuyển · Backspace xóa."
)


class InputTab(QWidget):
    solveRequested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.net = NetWidget(editable=True)
        self.net.changed.connect(self._changed)
        self.net.setMinimumSize(520, 390)

        pal = QGroupBox("Màu đang tô")
        pg = QGridLayout(pal)
        self.group = QButtonGroup(self)
        self.count_lbl = {}
        for k, c in enumerate(theme.PALETTE_ORDER):
            b = QPushButton(f"{theme.COLOR_LABEL[c]}  ({c})")
            b.setCheckable(True)
            fg = "#111" if c in "WY" else "#FFF"
            b.setStyleSheet(f"QPushButton {{ background: {theme.STICKER[c].name()}; color: {fg};"
                            f" border: 2px solid #222; font-weight: bold; }}"
                            f" QPushButton:checked {{ border: 3px solid #FF2D95; }}")
            b.clicked.connect(lambda _=False, col=c: self._set_brush(col))
            self.group.addButton(b)
            lbl = QLabel("0/9")
            lbl.setStyleSheet("font-family: Consolas;")
            self.count_lbl[c] = lbl
            pg.addWidget(b, k, 0)
            pg.addWidget(lbl, k, 1)
            if k == 0:
                b.setChecked(True)

        self.scr_edit = QLineEdit()
        self.scr_edit.setPlaceholderText("hoặc nhập scramble, vd. R U R' U' F2 …")
        btn_from_scr = QPushButton("Dùng scramble")
        btn_from_scr.clicked.connect(self._from_scramble)
        btn_clear = QPushButton("Xóa hết")
        btn_clear.clicked.connect(self._clear)
        btn_solved = QPushButton("Khối đã giải")
        btn_solved.clicked.connect(lambda: self._load(SOLVED_COLORS))
        btn_fill = QPushButton("Tự điền ô suy ra được")
        btn_fill.setToolTip("Điền những ô chỉ có thể là một màu (dựa trên các góc/cạnh đã biết)")
        btn_fill.clicked.connect(self._autofill)
        self.chk_type = QCheckBox("Nhập bằng bàn phím: gõ W Y R O G B để tô ô đang chọn và nhảy tiếp")
        self.chk_type.setChecked(True)
        self.chk_type.setFocusPolicy(Qt.NoFocus)
        btn_check = QPushButton("Kiểm tra")
        btn_check.clicked.connect(self.check)
        self.btn_solve = QPushButton("Giải và hướng dẫn  ➜")
        self.btn_solve.setStyleSheet("QPushButton { background: #2D5BA8; font-weight: bold; padding: 8px; }")
        self.btn_solve.clicked.connect(self._solve)

        self.status = QLabel()
        self.status.setWordWrap(True)
        self.errors = QListWidget()
        self.errors.setWordWrap(True)
        self.errors.itemClicked.connect(self._error_clicked)
        guide = QLabel(GUIDE)
        guide.setWordWrap(True)
        guide.setStyleSheet("color: #B0B0B0;")

        right = QVBoxLayout()
        right.addWidget(pal)
        row = QHBoxLayout()
        row.addWidget(btn_clear)
        row.addWidget(btn_solved)
        right.addLayout(row)
        row = QHBoxLayout()
        row.addWidget(self.scr_edit, 1)
        row.addWidget(btn_from_scr)
        right.addLayout(row)
        right.addWidget(self.chk_type)
        right.addWidget(btn_fill)
        row = QHBoxLayout()
        row.addWidget(btn_check)
        row.addWidget(self.btn_solve, 1)
        right.addLayout(row)
        right.addWidget(self.status)
        right.addWidget(self.errors, 1)

        left = QVBoxLayout()
        left.addWidget(self.net, 1)
        left.addWidget(guide)

        lay = QHBoxLayout(self)
        lay.addLayout(left, 3)
        side = QWidget()
        side.setLayout(right)
        side.setMaximumWidth(420)
        lay.addWidget(side, 2)
        self._clear()

    # ---------------- thao tác ----------------
    def _set_brush(self, c: str) -> None:
        self.net.brush = c
        for b in self.group.buttons():
            b.setChecked(b.text().endswith(f"({c})"))

    def keyPressEvent(self, e) -> None:
        t = e.text().upper()
        k = e.key()
        if t and t in theme.PALETTE_ORDER:
            self._set_brush(t)
            if self.chk_type.isChecked():
                self.net.type_color(t)   # tô ô đang chọn rồi nhảy sang ô kế tiếp
        elif k == Qt.Key_Backspace:
            self.net.backspace()
        elif k in (Qt.Key_Right, Qt.Key_Down):
            self.net.move_cursor(1)
        elif k in (Qt.Key_Left, Qt.Key_Up):
            self.net.move_cursor(-1)
        else:
            super().keyPressEvent(e)

    def _autofill(self) -> None:
        from ..core.deduce import fill_unknowns
        new, filled = fill_unknowns(self.net.text())
        if filled:
            self.net.set_colors(new)
            self.net.errors = set(filled)  # viền để thấy ô nào vừa được điền
            self.net.update()
            self._changed()
            self.status.setText(f"Đã tự điền {len(filled)} ô (viền đỏ = ô vừa điền, hãy đối chiếu lại).")
        else:
            self.status.setText("Chưa suy ra được ô nào — hãy tô thêm vài ô nữa.")

    def _load(self, colors: str) -> None:
        self.net.set_colors(colors)
        self._changed()
        self.errors.clear()
        self.status.setText("")

    def _clear(self) -> None:
        cols = ["?"] * 54
        for i, c in zip(CENTERS, "WRGYOB"):
            cols[i] = c
        self._load("".join(cols))

    def _from_scramble(self) -> None:
        try:
            self._load(Cube.from_scramble(self.scr_edit.text()).colors)
        except ValueError as ex:
            self.status.setText(f"<span style='color:#FF6060'>{ex}</span>")

    def _changed(self) -> None:
        cols = self.net.text()
        for c, lbl in self.count_lbl.items():
            n = cols.count(c)
            color = "#6FE08A" if n == 9 else ("#FF6060" if n > 9 else "#E6E6E6")
            lbl.setText(f"<span style='color:{color}'>{n}/9</span>")
        missing = cols.count("?")
        if missing:
            self.status.setText(f"Còn {missing} ô chưa tô.")
        else:
            self.status.setText("Đã tô đủ 54 ô — bấm “Kiểm tra”.")

    def check(self) -> bool:
        cols = self.net.text()
        self.errors.clear()
        if "?" in cols:
            self.status.setText(f"<span style='color:#FF6060'>Còn {cols.count('?')} ô chưa tô.</span>")
            self.net.errors = {i for i, c in enumerate(cols) if c == "?"}
            self.net.update()
            return False
        res = validate(cols)
        self.net.errors = {i for issue in res.issues for i in issue.facelets}
        self.net.update()
        if res.ok:
            self.status.setText("<span style='color:#6FE08A'><b>Hợp lệ</b> — khối Rubik này giải được.</span>")
            return True
        self.status.setText(f"<span style='color:#FF6060'><b>Có {len(res.issues)} lỗi.</b></span> "
                            "Bấm vào từng lỗi để xem ô liên quan (viền đỏ).")
        for issue in res.issues:
            it = QListWidgetItem(issue.message)
            it.setData(Qt.UserRole, issue.facelets)
            self.errors.addItem(it)
        return False

    def _error_clicked(self, item: QListWidgetItem) -> None:
        f = item.data(Qt.UserRole) or []
        self.net.errors = set(f)
        self.net.update()

    def _solve(self) -> None:
        if self.check():
            self.solveRequested.emit(self.net.text())
