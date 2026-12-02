"""Phân tích một lần giải: tách thành Cross / F2L 1–4 / OLL / PLL, tính bước, thời gian, TPS,
nhận diện tình huống OLL/PLL gặp phải và so với lời giải của máy.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Dict, List, Optional, Sequence

from ..core import notation
from ..core.cube import Cube
from ..solver.cfop.solver import (AUF, ORIENTATIONS, CFOPSolver, _load, _solved_with_auf,
                                  _u_face_done, locate_corner, locate_edge)
from ..solver.tables import CROSS_TARGET, cross_key, cross_table


@dataclass
class Stage:
    name: str
    moves: List[str]
    time_ms: Optional[int]
    case: str = ""

    @property
    def count(self) -> int:
        return notation.count_moves(self.moves)

    @property
    def tps(self) -> Optional[float]:
        if self.time_ms is None or self.time_ms <= 0:
            return None
        return self.count / (self.time_ms / 1000)


@dataclass
class Analysis:
    stages: List[Stage]
    cross_color: Optional[str]
    total_moves: int
    total_ms: Optional[int]
    optimal_cross: Optional[int] = None
    solver_moves: Optional[int] = None
    notes: List[str] = field(default_factory=list)
    is_cfop: bool = True


@lru_cache(maxsize=4096)
def _rotation_for(centers: str, color: str) -> str:
    """Xoay cả khối thế nào để tâm `color` xuống dưới (tính theo vị trí các tâm hiện tại)."""
    c = Cube("".join(ch * 9 for ch in centers))
    for rot in ORIENTATIONS:
        if c.applied(rot).center("D") == color:
            return rot
    return ""


def _framed(cube: Cube, color: str) -> Cube:
    centers = "".join(cube.center(f) for f in "URFDLB")
    return cube.applied(_rotation_for(centers, color))


def _cross_ok(t: Cube) -> bool:
    return CFOPSolver._cross_locs(t) == CROSS_TARGET


def _pairs(t: Cube) -> int:
    n = 0
    for rot in ("", "y", "y2", "y'"):
        x = t.applied(rot)
        d, f, r = x.center("D"), x.center("F"), x.center("R")
        if locate_corner(x, (d, f, r)) == (4, 0) and locate_edge(x, (f, r)) == (8, 0):
            n += 1
    return n


def _case_name(t: Cube, kind: str) -> str:
    data = _load(f"{kind}.json")["full"]
    s = CFOPSolver("full")
    if kind == "oll":
        if _u_face_done(t):
            return "OLL skip"
        hit = s._best_alg(t, data, _u_face_done)
    else:
        if _solved_with_auf(t) is not None:
            return "PLL skip"
        hit = s._best_alg(t, data, lambda x: _solved_with_auf(x) is not None)
        if hit:
            return f"{hit[1]['name']}-perm"
    return hit[1]["name"] if hit else "?"


def analyze(scramble: Sequence[str] | str, moves: Sequence[str] | str,
            times: Optional[Sequence[int]] = None) -> Analysis:
    scramble = notation.parse(scramble) if isinstance(scramble, str) else list(scramble)
    moves = notation.parse(moves) if isinstance(moves, str) else list(moves)
    times = list(times) if times else None
    if times is not None and len(times) != len(moves):
        times = None
    states = [Cube.from_scramble(scramble)]
    for m in moves:
        states.append(states[-1].applied([m]))
    n = len(moves)

    def t_at(i: int) -> Optional[int]:
        if times is None:
            return None
        return times[i - 1] if i > 0 else 0

    # 1. cross: lần đầu tiên có một dấu cộng hoàn chỉnh (ưu tiên trắng nếu cùng lúc)
    colors = sorted({states[0].center(f) for f in "URFDLB"}, key=lambda c: (c != "W", c))
    i_cross, color = None, None
    for i in range(n + 1):
        for c in colors:
            if _cross_ok(_framed(states[i], c)):
                i_cross, color = i, c
                break
        if i_cross is not None:
            break
    if i_cross is None or not states[-1].is_solved():
        return Analysis([Stage("Toàn bộ", moves, t_at(n))], None, notation.count_moves(moves), t_at(n),
                        notes=["Không nhận ra các giai đoạn CFOP trong lần giải này."], is_cfop=False)
    marks = [("Cross", i_cross)]
    prev = i_cross
    got = _pairs(_framed(states[i_cross], color))
    k = got
    while k < 4:
        for i in range(prev, n + 1):
            t = _framed(states[i], color)
            if _cross_ok(t) and _pairs(t) > k:
                p = _pairs(t)
                marks.append((f"F2L {k + 1}" if p == k + 1 else f"F2L {k + 1}–{p}", i))
                k, prev = p, i
                break
        else:
            break
    i_oll = None
    for i in range(prev, n + 1):
        t = _framed(states[i], color)
        if _cross_ok(t) and _pairs(t) == 4 and _u_face_done(t):
            i_oll = i
            break
    if k == 4 and i_oll is not None:
        marks.append(("OLL", i_oll))
    marks.append(("PLL", n))

    stages: List[Stage] = []
    start = 0
    for name, end in marks:
        st = Stage(name, moves[start:end], (t_at(end) - t_at(start)) if times is not None else None)
        if name == "OLL":
            st.case = _case_name(_framed(states[start], color), "oll")
        elif name == "PLL":
            st.case = _case_name(_framed(states[start], color), "pll")
        stages.append(st)
        start = end
    if k < 4 or i_oll is None:
        for st in stages:
            if st.name == "PLL":
                st.name = "Tầng cuối"
    an = Analysis(stages, color, notation.count_moves(moves), t_at(n))
    t0 = _framed(states[0], color)
    an.optimal_cross = cross_table()[cross_key(CFOPSolver._cross_locs(t0))]
    an.solver_moves = CFOPSolver("full", cross_color=color).solve(states[0]).move_count
    _add_notes(an)
    return an


def _add_notes(an: Analysis) -> None:
    from ..core.cube import COLOR_NAMES
    cross = an.stages[0]
    if an.optimal_cross is not None:
        extra = cross.count - an.optimal_cross
        an.notes.append(f"Cross {COLOR_NAMES.get(an.cross_color, an.cross_color)}: {cross.count} bước "
                        f"(tối ưu {an.optimal_cross})" + (" — rất tốt!" if extra <= 1 else
                                                         f" — dư {extra} bước, thử lên kế hoạch cross "
                                                         "trong lúc inspection."))
    if an.total_ms:
        f2l = [s for s in an.stages if s.name.startswith("F2L")]
        f2l_ms = sum(s.time_ms or 0 for s in f2l)
        share = f2l_ms / an.total_ms * 100
        an.notes.append(f"F2L chiếm {share:.0f}% thời gian" + (
            " — đây thường là chỗ cải thiện được nhiều nhất (tìm cặp tiếp theo trong lúc đang làm cặp hiện tại)."
            if share > 55 else "."))
        slow = max(an.stages, key=lambda s: (s.time_ms or 0))
        an.notes.append(f"Giai đoạn lâu nhất: {slow.name} ({(slow.time_ms or 0) / 1000:.2f} s).")
    if an.solver_moves:
        an.notes.append(f"Tổng {an.total_moves} bước; bộ giải CFOP đầy đủ của chương trình dùng "
                        f"{an.solver_moves} bước cho cùng scramble.")
    for s in an.stages:
        if s.name == "OLL" and s.case and s.case != "OLL skip" and s.count > 14:
            an.notes.append(f"{s.case}: dùng {s.count} bước — có thể bạn đang làm 2-look; học công thức "
                            "1-look cho tình huống này sẽ nhanh hơn.")
