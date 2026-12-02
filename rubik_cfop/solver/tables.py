"""Tiện ích dùng chung cho bộ giải: theo dõi vị trí ô, bảng tra khoảng cách cho Cross."""
from __future__ import annotations

from collections import deque
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Tuple

from ..core.cube import move_perm
from ..core.cubie import EDGE_FACELETS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

FACE_TURNS: Tuple[str, ...] = tuple(f + s for f in "URFDLB" for s in ("", "2", "'"))


@lru_cache(maxsize=None)
def sticker_dest(move: str) -> Tuple[int, ...]:
    """dest[i] = ô mà nội dung ở ô i chuyển tới sau bước `move`."""
    perm = move_perm(move)
    dest = [0] * 54
    for d, s in enumerate(perm):
        dest[s] = d
    return tuple(dest)


# ---------------- Cross ----------------
EDGE_STICKERS: Tuple[int, ...] = tuple(i for fs in EDGE_FACELETS for i in fs)  # 24 ô cạnh
_SLOT = {f: k for k, f in enumerate(EDGE_STICKERS)}
# vị trí đích của ô màu cross trên mặt D, theo thứ tự cạnh thuộc tâm F, R, B, L
CROSS_TARGET = (28, 32, 34, 30)
CROSS_SIDES = "FRBL"
_CROSS_FILE = DATA_DIR / "cross.bin"


def cross_key(locs) -> int:
    a, b, c, d = (_SLOT[x] for x in locs)
    return ((a * 24 + b) * 24 + c) * 24 + d


def _build_cross_table() -> bytearray:
    table = bytearray([255]) * (24 ** 4)
    start = CROSS_TARGET
    table[cross_key(start)] = 0
    dests = [sticker_dest(m) for m in FACE_TURNS]
    frontier = [start]
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        for st in frontier:
            for dest in dests:
                ns = (dest[st[0]], dest[st[1]], dest[st[2]], dest[st[3]])
                k = cross_key(ns)
                if table[k] == 255:
                    table[k] = depth
                    nxt.append(ns)
        frontier = nxt
    return table


@lru_cache(maxsize=1)
def cross_table() -> bytearray:
    """Khoảng cách tối ưu (số bước) tới cross cho mọi vị trí của 4 cạnh. Tạo một lần rồi lưu file."""
    if _CROSS_FILE.exists():
        data = bytearray(_CROSS_FILE.read_bytes())
        if len(data) == 24 ** 4:
            return data
    table = _build_cross_table()
    try:
        _CROSS_FILE.write_bytes(bytes(table))
    except OSError:
        pass
    return table
