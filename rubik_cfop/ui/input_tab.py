"""Tab "Nhập màu": người chơi tô 54 ô theo khối thật, chương trình kiểm tra hợp lệ rồi giải."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QButtonGroup, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPushButton, QVBoxLayout, QWidget)

from ..core.cube import CENTERS, SOLVED_COLORS, Cube
from ..core.validate import validate
from . import theme
from .net2d import NetWidget
from .widgets import Button, Card, Switch, role, row, side_panel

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
        self.net.setMinimumSize(420, 315)

        pal = Card("Màu đang tô")
        pg = QGridLayout()
        pg.setSpacing(8)
        self.group = QButtonGroup(self)
        self.brush_btn = {}
        self.count_lbl = {}
        for k, c in enumerate(theme.PALETTE_ORDER):
            b = QPushButton(f"{theme.COLOR_LABEL[c]}  ({c})")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            fg = "#FFFFFF" if c in "RGB" else "#111111"
            b.setStyleSheet(f"QPushButton {{ background: {theme.STICKER[c].name()}; color: {fg}; font-weight: 600;"
                            f" border: 2px solid transparent; padding: 9px 4px; }}"
                            f" QPushButton:hover {{ border-color: {theme.MUTED}; }}"
                            f" QPushButton:checked {{ border: 3px solid {theme.HIGHLIGHT.name()}; padding: 8px 3px; }}")
            b.clicked.connect(lambda _=False, col=c: self._set_brush(col))
            self.group.addButton(b)
            self.brush_btn[c] = b
            lbl = QLabel("0/9")
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet(f"font-family: {theme.MONO};")
            self.count_lbl[c] = lbl
            pg.addWidget(b, k // 3 * 2, k % 3)
            pg.addWidget(lbl, k // 3 * 2 + 1, k % 3)
            pg.setColumnStretch(k % 3, 1)
            if k == 0:
                b.setChecked(True)
        pal.body.addLayout(pg)

        self.scr_edit = QLineEdit()
        self.scr_edit.setPlaceholderText("hoặc nhập scramble, vd. R U R' U' F2 …")
        self.scr_edit.returnPressed.connect(self._from_scramble)
        btn_from_scr = Button("Dùng scramble")
        btn_from_scr.clicked.connect(self._from_scramble)
        btn_clear = Button("Xóa hết", "trash")
        btn_clear.clicked.connect(self._clear)
        btn_solved = Button("Khối đã giải", "cube")
        btn_solved.clicked.connect(lambda: self._load(SOLVED_COLORS))
        btn_fill = Button("Tự điền ô suy ra được", "wand")
        btn_fill.setToolTip("Điền những ô chỉ có thể là một màu (dựa trên các góc/cạnh đã biết)")
        btn_fill.clicked.connect(self._autofill)
        self.chk_type = Switch("Gõ phím để tô rồi nhảy sang ô kế tiếp")
        self.chk_type.setToolTip("Nhập bằng bàn phím: gõ W Y R O G B để tô ô đang chọn và nhảy tiếp")
        self.chk_type.setChecked(True)
        self.chk_type.setFocusPolicy(Qt.NoFocus)
        btn_check = Button("Kiểm tra", "check")
        btn_check.clicked.connect(self.check)
        self.btn_solve = Button("Giải và hướng dẫn", "right", variant="primary")
        self.btn_solve.clicked.connect(self._solve)

        self.status = QLabel()
        self.status.setWordWrap(True)
        self.errors = QListWidget()
        self.errors.setWordWrap(True)
        self.errors.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.errors.setFixedHeight(132)
        self.errors.itemClicked.connect(self._error_clicked)
        self.errors.hide()
        guide = role(QLabel(GUIDE), "small")
        guide.setWordWrap(True)

        fast = Card("Nhập nhanh")
        fast.body.addWidget(self.chk_type)
        fast.body.addLayout(row((self.scr_edit, 1), btn_from_scr))
        fast.body.addWidget(btn_fill)
        fast.body.addLayout(row((btn_solved, 1), (btn_clear, 1)))
        done = Card("Kiểm tra và giải")
        done.body.addWidget(self.status)
        done.body.addWidget(self.errors)
        done.body.addLayout(row(btn_check, (self.btn_solve, 1)))

        c_net = Card()
        c_net.body.addWidget(self.net, 1)
        c_guide = Card(margin=14)
        c_guide.body.addWidget(guide)
        left = QVBoxLayout()
        left.setSpacing(12)
        left.addWidget(c_net, 1)
        left.addWidget(c_guide)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 16, 8, 16)
        lay.setSpacing(12)
        lay.addLayout(left, 1)
        lay.addWidget(side_panel(396, pal, done, fast))
        self._clear()

    # ---------------- thao tác ----------------
    def _set_brush(self, c: str) -> None:
        self.net.brush = c
        self.brush_btn[c].setChecked(True)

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
        self.errors.clear()
        self.errors.hide()
        self._changed()

    def _clear(self) -> None:
        cols = ["?"] * 54
        for i, c in zip(CENTERS, "WRGYOB"):
            cols[i] = c
        self._load("".join(cols))

    def _from_scramble(self) -> None:
        try:
            self._load(Cube.from_scramble(self.scr_edit.text()).colors)
        except ValueError as ex:
            self.status.setText(f"<span style='color:#F87171'>{ex}</span>")

    def _changed(self) -> None:
        cols = self.net.text()
        for c, lbl in self.count_lbl.items():
            n = cols.count(c)
            color = "#34D399" if n == 9 else ("#F87171" if n > 9 else theme.TEXT)
            lbl.setText(f"<span style='color:{color}'>{n}/9</span>")
        missing = cols.count("?")
        if missing:
            self.status.setText(f"Còn {missing} ô chưa tô.")
        else:
            self.status.setText("Đã tô đủ 54 ô — bấm “Kiểm tra”.")

    def check(self) -> bool:
        cols = self.net.text()
        self.errors.clear()
        self.errors.hide()
        if "?" in cols:
            self.status.setText(f"<span style='color:#F87171'>Còn {cols.count('?')} ô chưa tô.</span>")
            self.net.errors = {i for i, c in enumerate(cols) if c == "?"}
            self.net.update()
            return False
        res = validate(cols)
        self.net.errors = {i for issue in res.issues for i in issue.facelets}
        self.net.update()
        if res.ok:
            self.status.setText("<span style='color:#34D399'><b>Hợp lệ</b> — khối Rubik này giải được.</span>")
            return True
        self.status.setText(f"<span style='color:#F87171'><b>Có {len(res.issues)} lỗi.</b></span> "
                            "Bấm vào từng lỗi để xem ô liên quan (viền đỏ).")
        for issue in res.issues:
            it = QListWidgetItem(issue.message)
            it.setData(Qt.UserRole, issue.facelets)
            self.errors.addItem(it)
        self.errors.show()
        return False

    def _error_clicked(self, item: QListWidgetItem) -> None:
        f = item.data(Qt.UserRole) or []
        self.net.errors = set(f)
        self.net.update()

    def _solve(self) -> None:
        if self.check():
            self.solveRequested.emit(self.net.text())
