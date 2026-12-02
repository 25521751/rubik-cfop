"""Cửa sổ chính: 4 tab Tự giải · Timer · Nhập màu · Hướng dẫn."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QStandardPaths
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QMainWindow, QMessageBox, QTabWidget, QWidget

from .. import __version__
from .. import i18n as _i18n
from ..core.cube import Cube
from ..timer.storage import Storage
from .input_tab import InputTab
from .play_tab import PlayTab
from .timer_tab import TimerTab
from .trainer_tab import TrainerTab
from .tutor_tab import TutorTab
from . import settings, theme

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
        self.resize(1280, 800)
        self.storage = Storage(db_path or data_path())
        self.tabs = QTabWidget()
        self.play = PlayTab(self.storage)
        self.timer = TimerTab(self.storage)
        self.input = InputTab()
        self.tutor = TutorTab()
        self.trainer = TrainerTab(self.storage)
        self.tabs.addTab(self.play, "🎮  Tự giải")
        self.tabs.addTab(self.timer, "⏱  Timer")
        self.tabs.addTab(self.input, "🎨  Nhập màu")
        self.tabs.addTab(self.tutor, "📖  Hướng dẫn")
        self.tabs.addTab(self.trainer, "🧠  Luyện công thức")
        self.tabs.currentChanged.connect(lambda i: self.tabs.widget(i).setFocus())
        self.setCentralWidget(self.tabs)
        self.input.solveRequested.connect(self._solve_input)

        view_menu = self.menuBar().addMenu("Hiển thị")
        self.act_letters = QAction("Hiện chữ cái màu trên từng ô (hỗ trợ người mù màu)", self)
        self.act_letters.setCheckable(True)
        self.act_letters.toggled.connect(self._toggle_letters)
        view_menu.addAction(self.act_letters)
        self.act_letters.setChecked(settings.get("view/letters", False, bool))
        self.act_letters.toggled.connect(lambda v: settings.put("view/letters", v))
        geo = settings.get("window/geometry")
        if geo is not None:
            self.restoreGeometry(geo)
        self.tabs.setCurrentIndex(settings.get("window/tab", 0, int))
        self.tabs.currentChanged.connect(lambda i: settings.put("window/tab", i))
        lang_menu = self.menuBar().addMenu("Ngôn ngữ / Language")
        from PySide6.QtGui import QActionGroup
        grp = QActionGroup(self)
        cur = settings.get("lang", "vi")
        for code, label in (("vi", "Tiếng Việt"), ("en", "English")):
            act = QAction(label, self, checkable=True)
            act.setChecked(code == cur)
            act.setProperty("no_tr", True)
            act.triggered.connect(lambda _=False, c=code: self._set_lang(c))
            grp.addAction(act)
            lang_menu.addAction(act)
        help_menu = self.menuBar().addMenu("Trợ giúp")
        about = QAction("Giới thiệu và ký hiệu", self)
        about.setShortcut(QKeySequence("F1"))
        about.triggered.connect(lambda: QMessageBox.about(self, "Rubik CFOP", ABOUT_EN if _i18n.LANG == "en" else ABOUT))
        help_menu.addAction(about)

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
