import itertools
import json
import random

import pytest

from rubik_cfop.core import notation
from rubik_cfop.core.cube import Cube
from rubik_cfop.core.cubie import CubieState, permutation_parity
from rubik_cfop.scramble import generator, practice
from rubik_cfop.solver.cfop.build_f2l import case_state, _masked_target
from rubik_cfop.solver.cfop.solver import CFOPSolver
from rubik_cfop.core.cube import apply_perm, compose
from rubik_cfop.solver.tables import DATA_DIR, cross_table


@pytest.mark.parametrize("level,mode,color", [("2-look", "mirror", "W"), ("full", "mirror", "auto"),
                                              ("2-look", "rotate", "W"), ("full", "rotate", "Y")])
def test_cfop_solves_random_states(level, mode, color):
    rng = random.Random(42)
    solver = CFOPSolver(level, cross_color=color, f2l_mode=mode)
    for _ in range(150):
        c = generator.random_cubie_state(rng).to_cube()
        sol = solver.solve(c)
        assert c.applied(sol.all_moves()).is_solved()
        stages = [s.stage for s in sol.steps]
        # thứ tự giai đoạn đúng CFOP
        order = ["Cầm khối", "Cross", "F2L", "OLL", "PLL", "AUF"]
        idx = [order.index(s) for s in stages if s != "AUF"]
        assert idx == sorted(idx)


def test_solved_cube():
    sol = CFOPSolver().solve(Cube())
    assert sol.all_moves() == []


def test_cross_table_complete_and_optimal_bound():
    t = cross_table()
    vals = [x for x in t if x != 255]
    assert len(vals) == 190080 and max(vals) == 8


def test_f2l_table_covers_all_149_cases_and_is_correct():
    raw = json.loads((DATA_DIR / "f2l.json").read_text())
    assert len(raw) == 149
    target = _masked_target()
    for k, entry in raw.items():
        st = case_state(*map(int, k.split(",")))
        assert apply_perm(st, compose(entry["alg"].split())) == target
    assert sum(e["src"] == "human" for e in raw.values()) >= 140


def test_full_oll_covers_all_57_cases():
    s = CFOPSolver("full")
    for co in itertools.product(range(3), repeat=3):
        for eo in itertools.product(range(2), repeat=3):
            cs = CubieState.solved()
            cs.co[:4] = list(co) + [(-sum(co)) % 3]
            cs.eo[:4] = list(eo) + [sum(eo) % 2]
            steps = s._oll(cs.to_cube())
            assert len(steps) == 1, [x.case for x in steps]  # không phải rơi về 2-look


def test_full_pll_covers_all_cases():
    s = CFOPSolver("full")
    for cp in itertools.permutations(range(4)):
        for ep in itertools.permutations(range(4)):
            if permutation_parity(cp) != permutation_parity(ep):
                continue
            cs = CubieState.solved()
            cs.cp[:4], cs.ep[:4] = list(cp), list(ep)
            c = cs.to_cube()
            steps = s._pll(c)
            assert c.is_solved()
            assert sum(x.stage == "PLL" for x in steps) <= 1


def test_every_step_has_explanation():
    sol = CFOPSolver().solve(Cube.from_scramble("R U F' D2 L B' R2 U' F L2 D B"))
    assert all(s.explanation for s in sol.steps)


def test_random_move_scramble_rules():
    rng = random.Random(5)
    for _ in range(100):
        s = generator.random_moves(25, rng)
        assert len(s) == 25
        assert all(a[0] != b[0] for a, b in zip(s, s[1:]))


def test_random_state_scramble_reaches_state():
    rng = random.Random(9)
    for _ in range(10):
        sc = generator.random_state(rng)
        assert all(m[0] in "URFDLB" for m in sc)
        assert 0 < len(sc) <= 30 or not generator  # kociemba: ~20 bước


def test_practice_case_scramble_produces_that_case():
    pytest.importorskip("kociemba")
    rng = random.Random(1)
    for name in ["T", "Ua", "Y", "E"]:
        c = Cube.from_scramble(practice.case_scramble("pll", name, rng))
        sol = CFOPSolver("full").solve(c)
        assert [s.case for s in sol.steps if s.stage == "PLL"] == [f"{name}-perm"]


def test_mirror_mode_has_no_rotations_in_f2l():
    rng = random.Random(8)
    for _ in range(30):
        sol = CFOPSolver(f2l_mode="mirror").solve(generator.random_cubie_state(rng).to_cube())
        for st in sol.steps:
            if st.stage == "F2L":
                assert not any(m[0] in "xyz" for m in st.moves)


def test_cross_split_into_edges():
    sol = CFOPSolver().solve(Cube.from_scramble("R U F' D2 L B' R2 U' F L2 D B"))
    cross = [s for s in sol.steps if s.stage == "Cross"]
    assert len(cross) >= 2


def test_oll_numbering_matches_reference_patterns():
    """OLL 1–57 phải đúng hình mẫu chuẩn (kiểm tra vài số có hình dễ nhận)."""
    from rubik_cfop.solver.cfop.solver import _load
    full = _load("oll.json")["full"]

    def pattern(n):
        c = Cube().apply(notation.invert(notation.parse(full[n - 1]["alg"])))
        u = c.center("U")
        return "".join("X" if ch == u else "." for ch in c.face("U"))
    assert pattern(20) == "X.X.X.X.X"       # chấm, 4 góc đúng
    assert pattern(57).count("X") == 7       # H (Mohawk)
    assert all(pattern(n)[1::2] == "XXXX" for n in range(21, 28))  # nhóm đã có dấu cộng


def test_analysis_splits_cfop_solve():
    from rubik_cfop.analysis.reconstruct import analyze
    rng = random.Random(11)
    for _ in range(10):
        sc = generator.random_moves(25, rng)
        sol = CFOPSolver("full").solve(Cube.from_scramble(sc)).all_moves()
        an = analyze(sc, sol, list(range(100, 100 * (len(sol) + 1), 100)))
        assert an.is_cfop
        names = [s.name for s in an.stages]
        assert names[0] == "Cross" and names[-1] == "PLL"
        assert sum(s.count for s in an.stages) == notation.count_moves(sol)
        assert sum(s.time_ms for s in an.stages) == an.total_ms


def test_beginner_method_solves_and_uses_few_algs():
    from rubik_cfop.solver.beginner import BeginnerSolver
    rng = random.Random(21)
    stages = set()
    for _ in range(100):
        c = generator.random_cubie_state(rng).to_cube()
        sol = BeginnerSolver().solve(c)
        assert c.applied(sol.all_moves()).is_solved()
        stages |= {s.stage for s in sol.steps}
    assert {"Tầng 1: cross", "Tầng 1: góc", "Tầng 2", "Lật góc vàng"} <= stages
