"""Trạng thái khối Rubik: 54 ô màu, mỗi ô là một ký tự màu.

Bảng màu mặc định (cầm khối trắng trên, xanh lá trước):
    U=W (trắng)  R=R (đỏ)  F=G (xanh lá)  D=Y (vàng)  L=O (cam)  B=B (xanh dương)
Có thể dùng bất kỳ 6 ký tự nào — màu của mỗi mặt được xác định bởi ô tâm.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Iterable, List, Sequence, Tuple

from . import notation
from .rings import layer_turn_cycle

SOLVED_COLORS = "W" * 9 + "R" * 9 + "G" * 9 + "Y" * 9 + "O" * 9 + "B" * 9
COLOR_NAMES = {"W": "trắng", "Y": "vàng", "R": "đỏ", "O": "cam", "G": "xanh lá", "B": "xanh dương"}
CENTERS = (4, 13, 22, 31, 40, 49)  # tâm U R F D L B

Perm = Tuple[int, ...]


@lru_cache(maxsize=None)
def move_perm(move: str) -> Perm:
    """Hoán vị của một bước: new[i] = old[perm[i]]. Sinh từ mô hình 9 vòng."""
    base, count = notation.split(move)
    axis, layers, q = notation.MOVE_DEFS[base]
    perm = list(range(54))
    for layer in layers:
        for src, dst in layer_turn_cycle(axis, layer, q * count).items():
            perm[dst] = src
    return tuple(perm)


def compose(moves: Iterable[str]) -> Perm:
    """Hoán vị tổng hợp của một chuỗi bước."""
    p: List[int] = list(range(54))
    for m in moves:
        mp = move_perm(m)
        p = [p[i] for i in mp]
    return tuple(p)


def apply_perm(state: bytes, perm: Sequence[int]) -> bytes:
    return bytes(state[i] for i in perm)


class Cube:
    __slots__ = ("state",)

    def __init__(self, colors: str | bytes = SOLVED_COLORS):
        if isinstance(colors, str):
            colors = colors.encode("ascii")
        if len(colors) != 54:
            raise ValueError(f"Cần đúng 54 ô màu, nhận được {len(colors)}")
        self.state: bytes = bytes(colors)

    # ---- tạo khối ----
    @classmethod
    def solved(cls) -> "Cube":
        return cls()

    @classmethod
    def from_scramble(cls, scramble: str | Iterable[str]) -> "Cube":
        return cls().apply(scramble)

    # ---- thao tác ----
    def copy(self) -> "Cube":
        return Cube(self.state)

    def apply(self, moves: str | Iterable[str]) -> "Cube":
        """Áp dụng chuỗi bước (tại chỗ) và trả về chính nó."""
        if isinstance(moves, str):
            moves = notation.parse(moves)
        s = self.state
        for m in moves:
            s = apply_perm(s, move_perm(m))
        self.state = s
        return self

    def applied(self, moves: str | Iterable[str]) -> "Cube":
        return self.copy().apply(moves)

    # ---- truy vấn ----
    @property
    def colors(self) -> str:
        return self.state.decode("ascii")

    def __getitem__(self, i: int) -> str:
        return chr(self.state[i])

    def center(self, face: str) -> str:
        return self[CENTERS["URFDLB".index(face)]]

    def face(self, face: str) -> str:
        k = "URFDLB".index(face)
        return self.colors[9 * k: 9 * k + 9]

    def is_solved(self) -> bool:
        """Đã giải xong (không phụ thuộc hướng cầm khối)."""
        return all(len(set(self.state[9 * k: 9 * k + 9])) == 1 for k in range(6))

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Cube) and self.state == other.state

    def __hash__(self) -> int:
        return hash(self.state)

    def __repr__(self) -> str:
        return f"Cube('{self.colors}')"

    def net(self) -> str:
        """Hình khối trải phẳng dạng chữ thập (để in ra màn hình)."""
        f = {k: self.face(k) for k in "URFDLB"}
        rows = []
        for r in range(3):
            rows.append("      " + " ".join(f["U"][3 * r: 3 * r + 3]))
        for r in range(3):
            rows.append("  ".join(" ".join(f[k][3 * r: 3 * r + 3]) for k in "LFRB"))
        for r in range(3):
            rows.append("      " + " ".join(f["D"][3 * r: 3 * r + 3]))
        return "\n".join(rows)


# Biểu diễn lớp giữa / hai lớp bằng xoay mặt + xoay cả khối
_EXPAND = {
    "M": "R L' x'", "E": "U D' y'", "S": "F' B z",
    "r": "L x", "l": "R x'", "u": "D y", "d": "U y'", "f": "B z", "b": "F z'",
}


def without_rotations(moves: Iterable[str]) -> List[str]:
    """Viết lại chuỗi bước chỉ dùng 6 mặt U R F D L B (bỏ x y z, M E S, r l u d f b).

    Kết quả cho cùng trạng thái các mảnh (có thể khác hướng cầm khối) — dùng cho scramble.
    """
    expanded: List[str] = []
    for m in moves:
        base, cnt = notation.split(m)
        if base in _EXPAND:
            for _ in range(cnt):
                expanded += notation.parse(_EXPAND[base])
        else:
            expanded.append(m)
    labels = Cube("U" * 9 + "R" * 9 + "F" * 9 + "D" * 9 + "L" * 9 + "B" * 9)
    out: List[str] = []
    for m in expanded:
        base, cnt = notation.split(m)
        if base in notation.ROTATIONS:
            labels.apply([m])
        else:
            out.append(notation.join(labels.center(base), cnt))
    return notation.simplify(out)


# ---------------- soi gương (dùng để giải các khe F2L khác mà không xoay khối) ----------------
def mirror_cube(cube: "Cube", axis: int) -> "Cube":
    """Ảnh qua gương của khối: axis=0 lật trái↔phải, axis=2 lật trước↔sau."""
    from .rings import INDEX, STICKERS
    s = bytearray(54)
    for i, (p, n) in enumerate(STICKERS):
        p2 = tuple(-v if k == axis else v for k, v in enumerate(p))
        n2 = tuple(-v if k == axis else v for k, v in enumerate(n))
        s[INDEX[(p2, n2)]] = cube.state[i]
    return Cube(bytes(s))


def mirror_moves(moves: Iterable[str], axis: int) -> List[str]:
    """Công thức soi gương qua mặt phẳng vuông góc trục `axis` (0: trái↔phải, 2: trước↔sau).
    Ví dụ axis=0: R U R' → L' U' L."""
    by_def = {(a, tuple(sorted(ls))): (b, q) for b, (a, ls, q) in notation.MOVE_DEFS.items()}
    out = []
    for m in moves:
        base, cnt = notation.split(m)
        a, layers, q0 = notation.MOVE_DEFS[base]
        quarters = q0 * cnt
        if a == axis:
            layers = tuple(-l for l in layers)
        else:
            quarters = -quarters
        nb, nq = by_def[(a, tuple(sorted(layers)))]
        # nq * k ≡ quarters (mod 4), nq ∈ {1, 3} nên nghịch đảo của nq là chính nó
        out.append(notation.join(nb, (quarters * nq) % 4))
    return out
