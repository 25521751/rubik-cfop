"""Kiểm thử giao diện (chạy không cần màn hình: QT_QPA_PLATFORM=offscreen)."""
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from rubik_cfop.core.cube import Cube  # noqa: E402
from rubik_cfop.timer.timer import State  # noqa: E402


@pytest.fixture(scope="module")
def app():
    a = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from rubik_cfop.ui import settings, sound
    settings.use_memory_store()
    sound.enabled = False
    return a


@pytest.fixture
def win(app, tmp_path):
    from rubik_cfop.ui.main_window import MainWindow
    w = MainWindow(tmp_path / "t.db")
    w.show()
    yield w
    w.close()


def test_play_tab_keyboard_solve(win):
    tab = win.play
    tab.chk_insp.setChecked(False)
    tab.session.timer.inspection = False
    tab.chk_insp.setChecked(False)
    tab.session.new_scramble(scramble="R U")
    tab.cube.set_cube(tab.session.cube)
    tab.cube.ms_per_turn = 0
    QTest.keyClick(tab, "U", Qt.ShiftModifier)   # U'
    assert tab.session.timer.state == State.RUNNING
    QTest.keyClick(tab, "R", Qt.ShiftModifier)   # R'
    assert tab.session.cube.is_solved()
    assert tab.cube.cube.is_solved()
    assert len(win.storage.solves("Khối ảo")) == 1


def test_play_tab_hint_and_undo(win):
    tab = win.play
    tab.chk_practice.setChecked(True)
    tab.session.practice = True
    tab.session.new_scramble(scramble="R U R' U'")
    tab.cube.set_cube(tab.session.cube)
    tab.cube.ms_per_turn = 0
    tab.hint()
    assert "Gợi ý" in tab.info.text()
    QTest.keyClick(tab, "r")
    tab.undo()
    assert tab.session.cube == Cube.from_scramble("R U R' U'")


def test_drag_maps_to_move(win):
    from rubik_cfop.ui.cube3d import move_for_drag
    assert move_for_drag(0, 1, False) == "R"
    assert move_for_drag(0, 1, True) == "R'"
    assert move_for_drag(1, 1, False) == "U"
    assert move_for_drag(0, 0, True) == "M"


def test_timer_tab_space(win):
    tab = win.timer
    tab.timer.inspection = False
    tab.timer.hold_s = 0
    QTest.keyPress(tab, Qt.Key_Space)
    tab._update()
    QTest.keyRelease(tab, Qt.Key_Space)
    assert tab.timer.state == State.RUNNING
    QTest.qWait(30)
    QTest.keyPress(tab, Qt.Key_A)
    QTest.keyRelease(tab, Qt.Key_A)
    assert len(win.storage.solves(tab.session)) == 1
    assert tab.table.rowCount() == 1


def test_input_tab_validate_and_solve(win):
    tab = win.input
    tab._clear()
    assert not tab.check()
    tab.scr_edit.setText("R U F' D2 L B'")
    tab._from_scramble()
    assert tab.check()
    # làm hỏng một ô → báo lỗi số lượng màu
    cols = list(tab.net.text()); cols[0] = "R" if cols[0] != "R" else "G"
    tab.net.set_colors("".join(cols))
    assert not tab.check() and tab.errors.count() >= 1
    tab.scr_edit.setText("R U F' D2 L B'")
    tab._from_scramble()
    tab._solve()
    assert win.tabs.currentWidget() is win.tutor
    assert win.tutor.solution.steps


def test_tutor_navigation(win):
    t = win.tutor
    t.cube.ms_per_turn = 0
    t.set_cube(Cube.from_scramble("R U R' U' F2 D"))
    n = len(t.flat)
    t.goto(n)
    assert t.cube.cube.is_solved()
    t.goto(0)
    for _ in range(n):
        t.forward()
    t.cube.finish()
    assert t.cube.cube.is_solved()
    t.back(); t.cube.finish()
    assert not t.cube.cube.is_solved()
    for m in range(4):
        t.method.setCurrentIndex(m)
        t.goto(len(t.flat))
        assert t.cube.cube.is_solved()


def test_trainer_tab_flow(win):
    t = win.trainer
    for idx in range(t.set_box.count()):
        t.set_box.setCurrentIndex(idx)
        right = t.opts.index(t.case.name)
        name = t.case.name
        t._choose(right)
        assert t.recognized and t.btn_know.isEnabled()
        t._grade(True)
        assert win.storage.trainer_progress(t.set_name)[name]["box"] == 1
    # chọn sai → về mức 0
    wrong = next(k for k, n in enumerate(t.opts) if n != t.case.name)
    name = t.case.name
    t._choose(wrong)
    assert win.storage.trainer_progress(t.set_name)[name]["wrong"] >= 1


def test_input_keyboard_typing_and_autofill(win):
    tab = win.input
    tab._clear()
    tab.net.cursor = None
    for ch in "WWWWWWWW":           # 8 ô của mặt U (bỏ ô tâm)
        QTest.keyClick(tab, ch)
    assert tab.net.text()[:9] == "W" * 9
    # bỏ trống một số ô của khối đã giải → tự điền phải khôi phục đúng
    full = Cube.from_scramble("R U F'").colors
    cols = list(full)
    for i in (0, 9, 20, 29, 30):
        cols[i] = "?"
    tab.net.set_colors("".join(cols))
    tab._autofill()
    assert tab.net.text() == full


def test_tutor_options_and_diagram(win):
    t = win.tutor
    t.cube.ms_per_turn = 0
    t.method.setCurrentIndex(0)
    t.f2l_box.setCurrentIndex(1)
    t.cross_box.setCurrentIndex(1)
    t.set_cube(Cube.from_scramble("R U F' D2 L B' R2 U' F L2 D B"))
    t.goto(len(t.flat))
    assert t.cube.cube.is_solved()
    k = next(i for i, s in enumerate(t.solution.steps) if s.stage == "OLL")
    t.goto(t._step_start(k))
    assert not t.diagram.isHidden()
    t.f2l_box.setCurrentIndex(0)
    t.cross_box.setCurrentIndex(0)


def test_letters_toggle(win):
    win.act_letters.setChecked(True)
    win.grab()
    win.act_letters.setChecked(False)


def test_settings_persist(win, tmp_path):
    from rubik_cfop.ui import settings
    from rubik_cfop.ui.main_window import MainWindow
    win.tutor.f2l_box.setCurrentIndex(1)
    win.play.keymap.setCurrentIndex(1)
    w2 = MainWindow(tmp_path / "t2.db")
    assert w2.tutor.f2l_box.currentIndex() == 1
    assert w2.play.keymap.currentIndex() == 1
    w2.close()
    win.tutor.f2l_box.setCurrentIndex(0)
    win.play.keymap.setCurrentIndex(0)


def test_inspection_alarm_fires_once():
    from rubik_cfop.ui import sound
    fired = []
    old = sound.play
    sound.play = lambda k: fired.append(k)
    try:
        a = sound.InspectionAlarm()
        for t in (1, 8.1, 8.3, 12.05, 13, 30):
            a.check(t)
    finally:
        sound.play = old
    assert fired == ["8s", "12s"]


def test_english_ui_has_no_vietnamese_left(tmp_path):
    """Chạy giao diện tiếng Anh trong tiến trình riêng, duyệt mọi màn và mọi bước hướng dẫn."""
    import subprocess
    import sys
    from pathlib import Path
    script = Path(__file__).parent / "en_check_script.py"
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    out = subprocess.run([sys.executable, str(script), str(tmp_path / "en.db")], capture_output=True, text=True,
                         cwd=Path(__file__).parent.parent, env=env, timeout=300)
    lines = [ln for ln in out.stdout.strip().splitlines() if ln.strip()]
    assert lines and lines[0] == "0", out.stdout + out.stderr


def test_sidebar_navigation_and_compact(win):
    from PySide6.QtWidgets import QApplication
    for i, b in enumerate(win.nav):
        b.click()
        assert win.tabs.currentIndex() == i and b.isChecked()
    win.tabs.setCurrentWidget(win.tutor)             # đổi trang bằng mã → nút bên trái đổi theo
    assert win.nav[3].isChecked()
    win.resize(1100, 700)
    QApplication.processEvents()
    assert win.nav[0].text() == "" and win.nav[0].accessibleName()
    win.resize(1400, 860)
    QApplication.processEvents()
    assert win.nav[0].text() == "Tự giải"


def test_clicking_nav_keeps_space_for_timer(win):
    win.show()
    QTest.mouseClick(win.nav[1], Qt.LeftButton)
    assert not win.nav[1].hasFocus()
    assert win.tabs.currentWidget() is win.timer


def test_tutor_seek_bar(win):
    t = win.tutor
    t.set_cube(Cube.from_scramble("R U F' D2 L B'"))
    assert t.seek.maximum() == len(t.flat)
    t.seek.setSliderPosition(5)
    t.seek.sliderMoved.emit(5)
    assert t.pos == 5 and t.cube.cube == t._state_at(5)
    t.goto(len(t.flat))
    assert t.seek.value() == len(t.flat)


def test_trainer_hides_internal_group_names(win):
    t = win.trainer
    for idx in range(t.set_box.count()):
        t.set_box.setCurrentIndex(idx)
        assert not any("two_look" in t.table.item(r, 1).text() for r in range(t.table.rowCount()))
