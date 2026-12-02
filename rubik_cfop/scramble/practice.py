"""Scramble luyện tập: tạo đúng một tình huống F2L / OLL / PLL để tập riêng."""
from __future__ import annotations

import random
from typing import List, Optional

from ..core import notation
from ..core.cube import Cube, without_rotations
from ..core.cubie import CubieState, permutation_parity
from ..solver import kociemba_adapter
from ..solver.cfop.solver import _load

AUF = ("", "U", "U2", "U'")


def _hide(cube: Cube) -> List[str]:
    """Biến trạng thái thành một scramble 'trông ngẫu nhiên' (không lộ công thức)."""
    if kociemba_adapter.available():
        return notation.simplify(notation.invert(kociemba_adapter.solve(cube)))
    raise RuntimeError("cần thư viện kociemba")


def _scramble_for(setup: List[str]) -> List[str]:
    cube = Cube().apply(setup)
    try:
        return _hide(cube)
    except RuntimeError:
        return without_rotations(setup)


def case_names(stage: str) -> List[str]:
    """stage: 'oll' | 'pll' — danh sách tên tình huống bản đầy đủ."""
    return [e["name"] for e in _load(f"{stage}.json")["full"]]


def case_scramble(stage: str, name: str, rng: Optional[random.Random] = None) -> List[str]:
    """Scramble đưa khối (trắng trên, xanh lá trước) về đúng tình huống `name`.
    Tình huống nằm ở mặt vàng (phía dưới khi cầm trắng trên) — khi tập, lật khối cho vàng lên trên."""
    rng = rng or random.Random()
    entry = next(e for e in _load(f"{stage}.json")["full"] if e["name"] == name)
    # Giải trên khung "vàng trên": dựng tình huống trong khung z2 rồi quay về
    setup = ["z2"] + notation.parse(rng.choice(AUF)) + notation.invert(notation.parse(entry["alg"])) \
        + notation.parse(rng.choice(AUF)) + ["z2"]
    return _scramble_for([m for m in setup if m])


def last_layer_scramble(rng: Optional[random.Random] = None, oriented: bool = False) -> List[str]:
    """F2L xong, tầng cuối ngẫu nhiên (để tập OLL+PLL). oriented=True: chỉ còn PLL."""
    rng = rng or random.Random()
    cs = CubieState.solved()
    cp = list(range(4)); rng.shuffle(cp)
    ep = list(range(4)); rng.shuffle(ep)
    if permutation_parity(cp) != permutation_parity(ep):
        ep[0], ep[1] = ep[1], ep[0]
    # vị trí 4..7 là tầng D (mặt vàng) — đổi tầng này, giữ nguyên cross trắng và F2L
    cs.cp[4:], cs.ep[4:8] = [4 + x for x in cp], [4 + x for x in ep]
    if not oriented:
        co = [rng.randrange(3) for _ in range(3)]
        eo = [rng.randrange(2) for _ in range(3)]
        cs.co[4:] = co + [(-sum(co)) % 3]
        cs.eo[4:8] = eo + [sum(eo) % 2]
    letter_cube = cs.to_cube()
    try:
        return _hide(letter_cube)
    except RuntimeError:
        from ..solver.cfop.solver import CFOPSolver
        return without_rotations(notation.invert(CFOPSolver("full").solve(letter_cube).all_moves()))
