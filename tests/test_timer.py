from rubik_cfop.play.session import VirtualSession
from rubik_cfop.timer import stats
from rubik_cfop.timer.stats import DNF, Solve, fmt
from rubik_cfop.timer.storage import Storage
from rubik_cfop.timer.timer import State, Timer


class FakeClock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t

    def advance(self, s):
        self.t += s


def test_physical_flow_with_inspection():
    clk = FakeClock()
    t = Timer(clock=clk)
    t.press(); t.release()                  # bắt đầu inspection
    assert t.state == State.INSPECTING
    clk.advance(5); t.press()
    clk.advance(0.1); t.tick(); assert t.state == State.HOLDING
    clk.advance(0.3); t.tick(); assert t.state == State.READY
    t.release(); assert t.state == State.RUNNING
    clk.advance(12.345); t.press()
    assert t.state == State.STOPPED and t.last.time_ms == 12345 and t.last.penalty is None
    t.release(); assert t.state == State.IDLE


def test_early_release_goes_back():
    clk = FakeClock()
    t = Timer(inspection=False, clock=clk)
    t.press(); clk.advance(0.1); t.release()
    assert t.state == State.IDLE


def test_inspection_penalties():
    for wait, pen in ((14.0, None), (16.0, "+2"), (18.0, "DNF")):
        clk = FakeClock()
        t = Timer(clock=clk)
        t.press(); t.release()
        clk.advance(wait); t.press(); clk.advance(0.5); t.tick(); t.release()
        clk.advance(10); t.press()
        assert t.last.penalty == pen


def test_virtual_session_autostop():
    clk = FakeClock()
    s = VirtualSession(timer=Timer(clock=clk))
    s.new_scramble(scramble="R U")
    assert s.timer.state == State.INSPECTING
    clk.advance(3)
    assert s.move("U'") is None and s.timer.state == State.RUNNING
    clk.advance(1.5)
    res = s.move("R'")
    assert res is not None and res.time_ms == 1500 and res.moves == "U' R'"
    assert s.replay().tps == 2 / 1.5


def test_hint_marks_solve():
    s = VirtualSession(timer=Timer(clock=FakeClock()))
    s.new_scramble(scramble="R U R' U'")
    step = s.hint()
    assert step is not None and step.moves and s.used_hint


def test_format():
    assert fmt(12345) == "12.34" and fmt(75310) == "1:15.31" and fmt(DNF) == "DNF"


def test_wca_averages():
    sv = lambda ms, p=None: Solve(ms, p)
    five = [sv(10000), sv(12000), sv(11000), sv(9000), sv(30000)]
    assert stats.average_of(five) == 11000
    assert stats.average_of(five[:4] + [sv(5000, "DNF")]) == 11000   # 1 DNF bị bỏ
    assert stats.average_of([sv(1, "DNF"), sv(1, "DNF"), sv(10000), sv(10000), sv(10000)]) == DNF
    assert stats.average_of(five[:2] + [sv(10000, "+2")] + five[3:]) == 34000 / 3
    assert stats.best_average(five + [sv(1000)], 5) <= stats.average_of(five)


def test_storage_roundtrip(tmp_path):
    st = Storage(tmp_path / "t.db")
    st.add("Khối thật", Solve(12000, None, "R U"))
    sid = st.add("Khối thật", Solve(15000, "+2", "F2"))
    st.set_penalty(sid, "DNF")
    sv = st.solves("Khối thật")
    assert [x.result_ms for x in sv] == [12000, DNF]
    st.export_csv("Khối thật", tmp_path / "out.csv")
    assert "Kết quả" in (tmp_path / "out.csv").read_text(encoding="utf-8-sig")


def test_rotation_does_not_start_timer():
    clk = FakeClock()
    s = VirtualSession(timer=Timer(clock=clk))
    s.new_scramble(scramble="R U")
    s.move("y")
    assert s.timer.state == State.INSPECTING
    s.move("y'")
    s.move("U'")
    assert s.timer.state == State.RUNNING
