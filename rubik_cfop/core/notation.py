"""Đọc / ghi ký hiệu xoay chuẩn (WCA / Singmaster).

Hỗ trợ: R L U D F B (mặt), M E S (lớp giữa), x y z (xoay cả khối),
r l u d f b hoặc Rw Lw ... (xoay hai lớp), hậu tố  ' 2 2'. Dấu ngoặc ( ) [ ] bị bỏ qua.
"""
from __future__ import annotations

import re
from typing import Iterable, List, Tuple

# tên → (trục, các lớp, số lần 90° ngược chiều kim đồng hồ quanh đầu dương của trục cho 1 lần xoay)
MOVE_DEFS = {
    "R": (0, (1,), 3), "L": (0, (-1,), 1),
    "U": (1, (1,), 3), "D": (1, (-1,), 1),
    "F": (2, (1,), 3), "B": (2, (-1,), 1),
    "M": (0, (0,), 1), "E": (1, (0,), 1), "S": (2, (0,), 3),
    "x": (0, (-1, 0, 1), 3), "y": (1, (-1, 0, 1), 3), "z": (2, (-1, 0, 1), 3),
    "r": (0, (0, 1), 3), "l": (0, (-1, 0), 1),
    "u": (1, (0, 1), 3), "d": (1, (-1, 0), 1),
    "f": (2, (0, 1), 3), "b": (2, (-1, 0), 1),
}
FACE_MOVES = ("U", "R", "F", "D", "L", "B")
ROTATIONS = ("x", "y", "z")

_TOKEN = re.compile(r"([RLUDFBMESxyzrludfb])(w?)(\d)?('?)(\d?)")


def parse(text: str | Iterable[str]) -> List[str]:
    """'R U R’ U2 Rw' → ['R', 'U', "R'", 'U2', 'r']."""
    if not isinstance(text, str):
        text = " ".join(text)
    text = text.replace("’", "'").replace("′", "'").replace("`", "'")
    text = re.sub(r"[()\[\],]", " ", text)
    out: List[str] = []
    pos = 0
    text = text.strip()
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        m = _TOKEN.match(text, pos)
        if not m:
            raise ValueError(f"Ký hiệu không hợp lệ tại vị trí {pos}: '{text[pos:pos + 6]}'")
        base, wide, n1, prime, n2 = m.groups()
        if wide:
            if base not in "RLUDFB":
                raise ValueError(f"'{base}w' không hợp lệ")
            base = base.lower()
        count = int(n1 or n2 or 1)
        if prime:
            count = -count
        count %= 4
        if count:
            out.append(base + {1: "", 2: "2", 3: "'"}[count])
        pos = m.end()
    return out


def split(move: str) -> Tuple[str, int]:
    """"R'" → ('R', 3); 'U2' → ('U', 2)."""
    base = move[0]
    suf = move[1:]
    return base, {"": 1, "2": 2, "'": 3}[suf]


def join(base: str, count: int) -> str | None:
    count %= 4
    return None if count == 0 else base + {1: "", 2: "2", 3: "'"}[count]


def invert(moves: Iterable[str]) -> List[str]:
    out = []
    for m in reversed(list(moves)):
        b, c = split(m)
        out.append(join(b, -c))
    return out


def simplify(moves: Iterable[str]) -> List[str]:
    """Gộp các bước liên tiếp cùng mặt: R R → R2, R R' → (bỏ)."""
    stack: List[str] = []
    for m in moves:
        b, c = split(m)
        if stack and stack[-1][0] == b:
            pb, pc = split(stack.pop())
            j = join(b, pc + c)
            if j:
                stack.append(j)
        else:
            stack.append(m)
    return stack


def to_str(moves: Iterable[str]) -> str:
    return " ".join(moves)


def count_moves(moves: Iterable[str]) -> int:
    """Số bước kiểu STM: mỗi lần xoay lớp (kể cả lớp giữa, R2) tính 1; xoay cả khối không tính."""
    return sum(1 for m in moves if m[0] not in ROTATIONS)
