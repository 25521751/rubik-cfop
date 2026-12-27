"""Cửa sổ chính: thanh điều hướng bên trái + 5 trang."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, QStandardPaths, Qt
from PySide6.QtGui import QAction, QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
                               QStackedWidget, QVBoxLayout, QWidget)

from .. import __version__
from .. import i18n as _i18n
from ..core.cube import Cube
from ..timer.storage import Storage
from .input_tab import InputTab
from .play_tab import PlayTab
from .timer_tab import TimerTab
from .trainer_tab import TrainerTab
from .tutor_tab import TutorTab
from . import icons, settings, theme
from .widgets import Button, row
from ..solver.tables import DATA_DIR

ABOUT = f"""<h3>Rubik CFOP {__version__}</h3>
<p>Giải, hướng dẫn và luyện tập Rubik 3×3×3 theo phương pháp CFOP.</p>
<ul>
<li><b>Tự giải</b>: xoay khối ảo bằng phím/chuột, tự bấm giờ, gợi ý, xem lại.</li>
<li><b>Timer</b>: bấm giờ khối thật (Space) theo luật WCA, thống kê ao5/ao12.</li>
<li><b>Nhập màu</b>: tô màu theo khối thật, kiểm tra hợp lệ.</li>
<li><b>Hướng dẫn</b>: lời giải CFOP từng giai đoạn, từng bước, có hoạt hình và hình minh họa OLL/PLL.</li>
<li><b>Luyện công thức</b>: nhận diện tình huống OLL/PLL, ôn công thức theo mức thuộc.</li>
</ul>
<p>Ký hiệu: R L U D F B = xoay mặt theo chiều kim đồng hồ (nhìn thẳng vào mặt đó),
' = ngược chiều, 2 = xoay 180°. M E S = lớp giữa, x y z = xoay cả khối, r u f… = hai lớp.</p>"""


ABOUT_EN = f"""<h3>Rubik CFOP {__version__}</h3>
<p>Solve, learn and practise the 3×3×3 Rubik's cube with the CFOP method.</p>
<ul>
<li><b>Solve</b>: virtual cube with keyboard/mouse (or a Bluetooth smart cube), automatic timing, hints, replay, solve analysis.</li>
<li><b>Timer</b>: WCA-style timer for a real cube (Space), ao5/ao12 statistics.</li>
<li><b>Enter colors</b>: paint the stickers of your real cube, validity check.</li>
<li><b>Tutorial</b>: CFOP or beginner (layer-by-layer) solution stage by stage, with animation and OLL/PLL diagrams.</li>
<li><b>Alg trainer</b>: recognize OLL/PLL cases and review algorithms by learning level.</li>
</ul>
<p>Notation: R L U D F B = clockwise face turns (looking at that face), ' = counter-clockwise, 2 = 180°.
M E S = slices, x y z = cube rotations, r u f… = wide turns.</p>"""


def data_path() -> Path:
    base = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
    p = Path(base) if base else Path.home() / ".rubik_cfop"
    p.mkdir(parents=True, exist_ok=True)
    return p / "rubik_cfop.db"


class MainWindow(QMainWindow):
    def __init__(self, db_path: str | Path | None = None):
        super().__init__()
        self.setWindowTitle("Rubik CFOP")
        self.setMinimumSize(1040, 640)
        self.resize(1360, 860)
        self.storage = Storage(db_path or data_path())
        self.tabs = QStackedWidget()
        self.play = PlayTab(self.storage)
        self.timer = TimerTab(self.storage)
        self.input = InputTab()
        self.tutor = TutorTab()
        self.trainer = TrainerTab(self.storage)
        self.act_letters = QAction("Hiện chữ cái màu trên từng ô (hỗ trợ người mù màu)", self)
        self.act_letters.setCheckable(True)
        self.addAction(self.act_letters)

        root = QWidget()
        lay = QHBoxLayout(root)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self._build_sidebar())
        lay.addWidget(self.tabs, 1)
        self.setCentralWidget(root)
        self.tabs.currentChanged.connect(self._page_changed)
        self.input.solveRequested.connect(self._solve_input)

        self.act_letters.toggled.connect(self._toggle_letters)
        self.act_letters.setChecked(settings.get("view/letters", False, bool))
        self.act_letters.toggled.connect(lambda v: settings.put("view/letters", v))
        geo = settings.get("window/geometry")
        if geo is not None:
            self.restoreGeometry(geo)
        tab = settings.get("window/tab", 0, int)
        self.tabs.setCurrentIndex(tab if 0 <= tab < self.tabs.count() else 0)
        self.nav[self.tabs.currentIndex()].setChecked(True)
        self.tabs.currentChanged.connect(lambda i: settings.put("window/tab", i))

    # ---------------- thanh điều hướng ----------------
    def _build_sidebar(self) -> QWidget:
        side = QWidget()
        side.setObjectName("sidebar")
        side.setAttribute(Qt.WA_StyledBackground)
        side.setFixedWidth(212)
        self.sidebar, self._compact = side, False
        lay = QVBoxLayout(side)
        lay.setContentsMargins(12, 18, 12, 14)
        lay.setSpacing(4)
        logo = QLabel()
        logo.setPixmap(QIcon(str(DATA_DIR / "icon.png")).pixmap(QSize(28, 28)))
        self.brand = brand = QLabel("Rubik CFOP")
        brand.setObjectName("brand")
        head = row(logo, (brand, 1), spacing=10)
        head.setContentsMargins(8, 0, 0, 14)
        lay.addLayout(head)
        self.nav = []
        group = QButtonGroup(self)
        for i, (page, icon, text) in enumerate(((self.play, "cube", "Tự giải"), (self.timer, "timer", "Timer"),
                                                (self.input, "palette", "Nhập màu"), (self.tutor, "book", "Hướng dẫn"),
                                                (self.trainer, "target", "Luyện công thức"))):
            self.tabs.addWidget(page)
            b = self._nav_button(text, icon)
            b.setCheckable(True)
            b.setToolTip(f"Ctrl+{i + 1}")
            b.clicked.connect(lambda _=False, k=i: self.tabs.setCurrentIndex(k))
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, activated=lambda k=i: self.tabs.setCurrentIndex(k))
            group.addButton(b)
            self.nav.append(b)
            lay.addWidget(b)
        lay.addStretch(1)

        b_letters = self._nav_button("Chữ trên ô màu", "letters")
        b_letters.setProperty("variant", "toggle")
        b_letters.setCheckable(True)
        b_letters.setToolTip(self.act_letters.text())
        b_letters.toggled.connect(self.act_letters.setChecked)
        self.act_letters.toggled.connect(b_letters.setChecked)
        lay.addWidget(b_letters)
        b_about = self._nav_button("Ký hiệu, trợ giúp", "info")
        b_about.setToolTip("F1")
        b_about.clicked.connect(self._about)
        QShortcut(QKeySequence("F1"), self, activated=self._about)
        lay.addWidget(b_about)
        self.lang_box = QComboBox()
        self.lang_box.setProperty("no_tr", True)
        self.lang_box.setAccessibleName("Ngôn ngữ / Language")
        self.lang_box.setToolTip("Ngôn ngữ / Language")
        self.lang_box.setFocusPolicy(Qt.TabFocus)
        for code, label in (("vi", "Tiếng Việt"), ("en", "English")):
            self.lang_box.addItem(icons.icon("globe", theme.MUTED), label, code)
        self.lang_box.setCurrentIndex(max(0, self.lang_box.findData(settings.get("lang", "vi"))))
        self.lang_box.activated.connect(lambda i: self._set_lang(self.lang_box.itemData(i)))
        lay.addSpacing(8)
        lay.addWidget(self.lang_box)
        self.side_buttons = [*self.nav, b_letters, b_about]
        return side

    def _set_compact(self, on: bool) -> None:
        """Cửa sổ hẹp: thanh bên chỉ còn icon, tên trang chuyển vào tooltip."""
        if on == self._compact:
            return
        self._compact = on
        self.sidebar.setFixedWidth(68 if on else 212)
        self.brand.setVisible(not on)
        for b in self.side_buttons:
            if on:
                b.setProperty("full", (b.text(), b.toolTip()))
                b.setToolTip(f"{b.text()} ({b.toolTip()})" if len(b.toolTip()) < 8 else b.toolTip())
                b.setAccessibleName(b.text())
                b.setText("")
            else:
                text, tip = b.property("full")
                b.setText(text)
                b.setToolTip(tip)
        self.lang_box.view().setMinimumWidth(150 if on else 0)
        self.lang_box.setStyleSheet("QComboBox { padding: 6px 11px; } QComboBox::drop-down { width: 0; }"
                                    "QComboBox::down-arrow { image: none; }" if on else "")

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._set_compact(self.width() < 1240)

    @staticmethod
    def _nav_button(text: str, icon: str) -> Button:
        b = Button(text, variant="nav")
        b.setIcon(icons.icon(icon, theme.MUTED, theme.ACCENT))
        b.setIconSize(QSize(20, 20))
        b.setFocusPolicy(Qt.TabFocus)      # bấm chuột không cướp phím Space của đồng hồ
        return b

    def _page_changed(self, i: int) -> None:
        self.nav[i].setChecked(True)
        self.tabs.widget(i).setFocus()

    def _about(self) -> None:
        QMessageBox.about(self, "Rubik CFOP", ABOUT_EN if _i18n.LANG == "en" else ABOUT)

    def _set_lang(self, code: str) -> None:
        if code != settings.get("lang", "vi"):
            settings.put("lang", code)
            QMessageBox.information(self, "Rubik CFOP", "Khởi động lại chương trình để áp dụng ngôn ngữ mới. / "
                                    "Restart the program to apply the new language.")

    def _toggle_letters(self, on: bool) -> None:
        theme.SETTINGS["letters"] = on
        for w in self.findChildren(QWidget):
            w.update()

    def _solve_input(self, colors: str) -> None:
        self.tutor.set_cube(Cube(colors), "(từ màu đã nhập)")
        self.tabs.setCurrentWidget(self.tutor)

    def closeEvent(self, e) -> None:
        settings.put("window/geometry", self.saveGeometry())
        self.storage.close()
        super().closeEvent(e)
