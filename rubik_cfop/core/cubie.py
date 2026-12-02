"""Chuyển đổi giữa 54 ô màu và dạng khối nhỏ (8 góc + 12 cạnh).

cp[i] = góc nào đang ở vị trí i, co[i] = độ xoắn (0,1,2)
ep[i] = cạnh nào đang ở vị trí i, eo[i] = độ lật (0,1)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

from .cube import CENTERS, Cube

# Ô của từng vị trí góc, ô đầu tiên luôn thuộc mặt U hoặc D, rồi theo chiều kim đồng hồ.
CORNER_NAMES = ("URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DBL", "DRB")
CORNER_FACELETS: Tuple[Tuple[int, int, int], ...] = (
    (8, 9, 20), (6, 18, 38), (0, 36, 47), (2, 45, 11),
    (29, 26, 15), (27, 44, 24), (33, 53, 42), (35, 17, 51),
)
EDGE_NAMES = ("UR", "UF", "UL", "UB", "DR", "DF", "DL", "DB", "FR", "FL", "BL", "BR")
EDGE_FACELETS: Tuple[Tuple[int, int], ...] = (
    (5, 10), (7, 19), (3, 37), (1, 46), (32, 16), (28, 25),
    (30, 43), (34, 52), (23, 12), (21, 41), (50, 39), (48, 14),
)
# mặt (theo chữ cái) của từng ô trong bảng trên — dùng để biết màu "đúng" của mỗi khối
_FACE_OF = "URFDLB"


def face_of(idx: int) -> str:
    return _FACE_OF[idx // 9]


def piece_colors(cube: Cube) -> Tuple[List[Tuple[str, ...]], List[Tuple[str, ...]]]:
    """Màu đúng của từng góc/cạnh, suy ra từ màu các ô tâm hiện tại."""
    center = {f: cube[CENTERS[k]] for k, f in enumerate(_FACE_OF)}
    corners = [tuple(center[face_of(i)] for i in fs) for fs in CORNER_FACELETS]
    edges = [tuple(center[face_of(i)] for i in fs) for fs in EDGE_FACELETS]
    return corners, edges


@dataclass
class CubieState:
    cp: List[int]
    co: List[int]
    ep: List[int]
    eo: List[int]

    @staticmethod
    def solved() -> "CubieState":
        return CubieState(list(range(8)), [0] * 8, list(range(12)), [0] * 12)

    def to_cube(self, reference: Optional[Cube] = None) -> Cube:
        """Dựng 54 ô màu. Màu lấy theo các tâm của `reference` (mặc định: bảng màu chuẩn)."""
        ref = reference or Cube()
        corners, edges = piece_colors(ref)
        s = bytearray(ref.state)
        for i, (j, o) in enumerate(zip(self.cp, self.co)):
            for k in range(3):
                s[CORNER_FACELETS[i][(k + o) % 3]] = ord(corners[j][k])
        for i, (j, o) in enumerate(zip(self.ep, self.eo)):
            for k in range(2):
                s[EDGE_FACELETS[i][(k + o) % 2]] = ord(edges[j][k])
        return Cube(bytes(s))


def permutation_parity(p: Sequence[int]) -> int:
    seen = [False] * len(p)
    parity = 0
    for i in range(len(p)):
        if not seen[i]:
            j, length = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                length += 1
            parity ^= (length - 1) & 1
    return parity


def to_cubie(cube: Cube) -> CubieState:
    """Chuyển sang dạng khối nhỏ. Ném ValueError nếu có mảnh không tồn tại.
    (Dùng validate() để có thông báo lỗi chi tiết.)"""
    corners, edges = piece_colors(cube)
    cp, co, ep, eo = [], [], [], []
    for fs in CORNER_FACELETS:
        cols = tuple(cube[i] for i in fs)
        for j, ref in enumerate(corners):
            hit = None
            for o in range(3):
                if all(cols[(k + o) % 3] == ref[k] for k in range(3)):
                    hit = o
            if hit is not None:
                cp.append(j)
                co.append(hit)
                break
        else:
            raise ValueError(f"Góc không hợp lệ: {cols}")
    for fs in EDGE_FACELETS:
        cols = tuple(cube[i] for i in fs)
        for j, ref in enumerate(edges):
            if cols == ref:
                ep.append(j); eo.append(0); break
            if cols == ref[::-1]:
                ep.append(j); eo.append(1); break
        else:
            raise ValueError(f"Cạnh không hợp lệ: {cols}")
    return CubieState(cp, co, ep, eo)
