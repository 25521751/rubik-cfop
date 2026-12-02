"""Logic luyện công thức OLL/PLL (không phụ thuộc giao diện).

Lặp lại ngắt quãng kiểu Leitner: mỗi tình huống có "mức thuộc" 0..5. Trả lời đúng → lên 1 mức,
sai → về 0. Tình huống mức thấp (và chưa gặp) được chọn thường xuyên hơn.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Optional

from ..core import notation
from ..core.cube import Cube
from ..solver.cfop.solver import _load

CASE_SETS = {
    "OLL 2-look": ("oll", ["two_look_edges", "two_look_corners"]),
    "OLL đầy đủ (57)": ("oll", ["full"]),
    "PLL 2-look": ("pll", ["two_look_corners", "two_look_edges"]),
    "PLL đầy đủ (21)": ("pll", ["full"]),
}
AUF = ("", "U", "U2", "U'")


@dataclass
class Case:
    name: str
    alg: str
    group: str
    hint: str
    kind: str  # 'oll' | 'pll'


def cases(case_set: str) -> List[Case]:
    kind, groups = CASE_SETS[case_set]
    data = _load(f"{kind}.json")
    out = []
    for g in groups:
        for e in data[g]:
            out.append(Case(e["name"], e["alg"], e.get("group", g), e.get("hint", ""), kind))
    return out


def case_cube(case: Case, rng: Optional[random.Random] = None) -> Cube:
    """Khối ở đúng tình huống: mặt cuối (vàng) ở trên, F2L xong, chỉnh U ngẫu nhiên."""
    rng = rng or random.Random()
    c = Cube().apply("z2")
    c.apply(notation.invert(notation.parse(case.alg)))
    c.apply(rng.choice(AUF))
    return c


def pick(all_cases: List[Case], progress: Dict[str, dict], last: Optional[str] = None,
         only_weak: bool = False, rng: Optional[random.Random] = None) -> Case:
    rng = rng or random.Random()
    pool = [c for c in all_cases if c.name != last] or all_cases
    if only_weak:
        weak = [c for c in pool if progress.get(c.name, {}).get("box", 0) < 3]
        pool = weak or pool
    weights = [1.0 / (1 + progress.get(c.name, {}).get("box", 0)) ** 2 for c in pool]
    return rng.choices(pool, weights=weights, k=1)[0]


def choices(case: Case, all_cases: List[Case], n: int = 4, rng: Optional[random.Random] = None) -> List[str]:
    """Các phương án tên để nhận diện: đáp án đúng + tình huống cùng nhóm/ngẫu nhiên."""
    rng = rng or random.Random()
    same = [c.name for c in all_cases if c.group == case.group and c.name != case.name]
    other = [c.name for c in all_cases if c.name != case.name and c.name not in same]
    rng.shuffle(same)
    rng.shuffle(other)
    opts = [case.name] + (same + other)[: n - 1]
    rng.shuffle(opts)
    return opts
