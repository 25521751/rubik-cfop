"""Mô hình 9 vòng tròn của khối Rubik 3x3x3.

Ý tưởng: mỗi trục (x: trái→phải, y: dưới→trên, z: sau→trước) có 3 lớp song song.
Mỗi lớp tạo thành một "vòng" (đai) gồm 12 ô màu chạy quanh khối. 3 trục × 3 lớp = 9 vòng.

* Hai vòng thuộc hai trục khác nhau cắt nhau tại đúng 2 điểm → 27 cặp × 2 = 54 giao điểm
  = 54 ô màu (kể cả 6 ô tâm).
* Xoay một lớp = dịch vòng của lớp đó đi 3 giao điểm.
* Nếu là lớp ngoài (R, U, F...), thêm: 9 ô của mặt đó (giao điểm của hai nhóm vòng còn lại)
  xoay như một lưới 3×3.

Toàn bộ 18 phép xoay cơ bản (và lớp giữa, xoay cả khối, xoay hai lớp) được SINH TỰ ĐỘNG
từ mô tả này — không có bảng hoán vị gõ tay.

Quy ước chỉ số ô (giống chuẩn Kociemba): mặt theo thứ tự U R F D L B, mỗi mặt 9 ô đọc theo
hàng từ trên xuống, trái sang phải:
    U: 0-8   R: 9-17   F: 18-26   D: 27-35   L: 36-44   B: 45-53
"""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

Vec = Tuple[int, int, int]

FACES = "URFDLB"
FACE_NORMAL: Dict[str, Vec] = {
    "U": (0, 1, 0), "R": (1, 0, 0), "F": (0, 0, 1),
    "D": (0, -1, 0), "L": (-1, 0, 0), "B": (0, 0, -1),
}


def _cubie_position(face: str, r: int, c: int) -> Vec:
    """Vị trí khối nhỏ (mỗi toạ độ ∈ {-1,0,1}) chứa ô hàng r, cột c của mặt `face`."""
    if face == "U":
        return (c - 1, 1, r - 1)
    if face == "R":
        return (1, 1 - r, 1 - c)
    if face == "F":
        return (c - 1, 1 - r, 1)
    if face == "D":
        return (c - 1, -1, 1 - r)
    if face == "L":
        return (-1, 1 - r, c - 1)
    if face == "B":
        return (1 - c, 1 - r, -1)
    raise ValueError(face)


# STICKERS[i] = (vị trí khối nhỏ p, pháp tuyến n) của ô thứ i
STICKERS: List[Tuple[Vec, Vec]] = []
for _f in FACES:
    for _r in range(3):
        for _c in range(3):
            STICKERS.append((_cubie_position(_f, _r, _c), FACE_NORMAL[_f]))
INDEX: Dict[Tuple[Vec, Vec], int] = {s: i for i, s in enumerate(STICKERS)}


def _axis_of(n: Vec) -> int:
    return next(k for k in range(3) if n[k] != 0)


class Ring:
    """Một vòng: các ô thuộc lớp `layer` của trục `axis`, sắp theo góc quanh trục."""

    def __init__(self, axis: int, layer: int):
        self.axis, self.layer = axis, layer
        b, c = (axis + 1) % 3, (axis + 2) % 3
        members = [i for i, (p, n) in enumerate(STICKERS) if p[axis] == layer and n[axis] == 0]

        def angle(i: int) -> float:
            p, n = STICKERS[i]
            s = [2 * p[k] + n[k] for k in range(3)]  # tâm của ô (nhân 2 để là số nguyên)
            return math.atan2(s[c], s[b])

        # Thứ tự tăng dần theo góc = chiều ngược kim đồng hồ khi nhìn từ đầu dương của trục.
        self.order: List[int] = sorted(members, key=angle)
        assert len(self.order) == 12

    def __repr__(self) -> str:
        return f"Ring(axis={'xyz'[self.axis]}, layer={self.layer})"


RINGS: Dict[Tuple[int, int], Ring] = {(a, l): Ring(a, l) for a in range(3) for l in (-1, 0, 1)}


def rings_of(sticker: int) -> List[Ring]:
    """Hai vòng đi qua một ô (ô đó chính là một giao điểm của hai vòng)."""
    return [r for r in RINGS.values() if sticker in r.order]


def face_patch(axis: int, layer: int) -> Dict[Tuple[int, int], int]:
    """9 ô của mặt ngoài vuông góc với `axis` ở phía `layer`.

    Mỗi ô được đánh "địa chỉ" bằng cặp lớp (lb, lc) của hai vòng (thuộc hai trục còn lại)
    cắt nhau tại ô đó.
    """
    b, c = (axis + 1) % 3, (axis + 2) % 3
    return {(p[b], p[c]): i for i, (p, n) in enumerate(STICKERS) if n[axis] == layer}


def layer_turn_cycle(axis: int, layer: int, quarters: int) -> Dict[int, int]:
    """Ánh xạ ô nguồn → ô đích khi xoay một lớp `quarters` lần 90° ngược kim đồng hồ
    (nhìn từ đầu dương của trục)."""
    q = quarters % 4
    moves: Dict[int, int] = {}
    if q == 0:
        return moves
    ring = RINGS[(axis, layer)].order
    for k, src in enumerate(ring):  # vòng: dịch 3 giao điểm mỗi 90°
        moves[src] = ring[(k + 3 * q) % 12]
    if layer != 0:  # lớp ngoài: lưới 3×3 của mặt xoay theo
        patch = face_patch(axis, layer)
        for (lb, lc), src in patch.items():
            for _ in range(q):
                lb, lc = -lc, lb  # quay 90° trong mặt phẳng (b, c)
            moves[src] = patch[(lb, lc)]
    return moves
