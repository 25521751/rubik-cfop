"""Tạo scramble ngẫu nhiên.

* random_state(): mọi trạng thái hợp lệ có xác suất như nhau (cách WCA dùng).
  Tạo trạng thái ngẫu nhiên → giải bằng Kociemba → đảo ngược lời giải.
  Nếu chưa cài thư viện `kociemba`, dùng bộ giải CFOP của chương trình (scramble sẽ dài hơn).
* random_moves(n): n bước ngẫu nhiên, không xoay cùng mặt liên tiếp, không kiểu R L R.
"""
from __future__ import annotations

import random
from typing import List, Optional

from ..core import notation
from ..core.cubie import CubieState, permutation_parity

_AXIS = {"U": 0, "D": 0, "R": 1, "L": 1, "F": 2, "B": 2}


def random_moves(n: int = 25, rng: Optional[random.Random] = None) -> List[str]:
    rng = rng or random.Random()
    out: List[str] = []
    while len(out) < n:
        face = rng.choice("URFDLB")
        if out:
            last = out[-1][0]
            if face == last:
                continue
            # tránh A B A khi A, B cùng trục (vd. R L R)
            if len(out) >= 2 and _AXIS[face] == _AXIS[last] == _AXIS[out[-2][0]]:
                continue
        out.append(face + rng.choice(["", "'", "2"]))
    return out


def random_cubie_state(rng: Optional[random.Random] = None) -> CubieState:
    rng = rng or random.Random()
    cp = list(range(8)); rng.shuffle(cp)
    ep = list(range(12)); rng.shuffle(ep)
    if permutation_parity(cp) != permutation_parity(ep):
        ep[0], ep[1] = ep[1], ep[0]
    co = [rng.randrange(3) for _ in range(7)]
    co.append((-sum(co)) % 3)
    eo = [rng.randrange(2) for _ in range(11)]
    eo.append(sum(eo) % 2)
    return CubieState(cp, co, ep, eo)


def random_state(rng: Optional[random.Random] = None) -> List[str]:
    from ..solver import kociemba_adapter
    cube = random_cubie_state(rng).to_cube()
    if kociemba_adapter.available():
        sol = kociemba_adapter.solve(cube)
    else:
        from ..solver.cfop.solver import CFOPSolver
        from ..core.cube import without_rotations
        sol = CFOPSolver(level="full").solve(cube).all_moves()
        return without_rotations(notation.invert(sol))
    return notation.simplify(notation.invert(sol))


def generate(kind: str = "state", rng: Optional[random.Random] = None) -> List[str]:
    """kind = 'state' (mặc định) hoặc 'moves'."""
    return random_state(rng) if kind == "state" else random_moves(rng=rng)
