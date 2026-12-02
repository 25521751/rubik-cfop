"""Tự suy ra các ô còn thiếu khi nhập màu.

Một ô được điền nếu mọi cách đặt mảnh còn hợp lệ đều cho cùng một màu, ví dụ:
góc đã biết 2 màu đỏ–xanh lá theo đúng chiều thì màu thứ ba chỉ có thể là trắng (hoặc vàng),
và nếu góc kia đã xuất hiện ở chỗ khác thì chỉ còn một khả năng.
"""
from __future__ import annotations

from collections import Counter
from typing import List, Set, Tuple

from .cube import CENTERS, Cube
from .cubie import CORNER_FACELETS, EDGE_FACELETS, piece_colors

UNKNOWN = "?"


def _assignments(cols, ref_list, used, n):
    """Mọi cách (mảnh, hướng) khớp với các màu đã biết → danh sách bộ màu đầy đủ."""
    out = []
    for j, ref in enumerate(ref_list):
        if j in used:
            continue
        for o in range(n):
            full = [None] * n
            for k in range(n):
                full[(k + o) % n] = ref[k]
            if all(c == UNKNOWN or c == f for c, f in zip(cols, full)):
                out.append((j, tuple(full)))
    return out


def fill_unknowns(colors: str) -> Tuple[str, List[int]]:
    s = list(colors)
    filled: List[int] = []
    if any(s[i] == UNKNOWN for i in CENTERS):
        return colors, filled
    ref_c, ref_e = piece_colors(Cube("".join(c if c != UNKNOWN else "X" for c in s)))
    changed = True
    while changed:
        changed = False
        for table, refs, n in ((CORNER_FACELETS, ref_c, 3), (EDGE_FACELETS, ref_e, 2)):
            # mảnh đã đủ màu → đánh dấu đã dùng
            used: Set[int] = set()
            for fs in table:
                cols = [s[i] for i in fs]
                if UNKNOWN not in cols:
                    for j, full in _assignments(cols, refs, set(), n):
                        used.add(j)
            for fs in table:
                cols = [s[i] for i in fs]
                if UNKNOWN not in cols:
                    continue
                opts = _assignments(cols, refs, used, n)
                if not opts or cols.count(UNKNOWN) == n:
                    continue
                fulls = {full for _, full in opts}
                if len(fulls) == 1:
                    full = fulls.pop()
                    for k, i in enumerate(fs):
                        if s[i] == UNKNOWN:
                            s[i] = full[k]
                            filled.append(i)
                            changed = True
        # đếm màu: nếu số ô trống đúng bằng số ô còn thiếu của MỘT màu duy nhất
        cnt = Counter(c for c in s if c != UNKNOWN)
        missing = [i for i, c in enumerate(s) if c == UNKNOWN]
        lacking = {c: 9 - cnt[c] for c in set(s[i] for i in CENTERS) if cnt[c] < 9}
        if missing and len(lacking) == 1:
            c, k = next(iter(lacking.items()))
            if k == len(missing):
                for i in missing:
                    s[i] = c
                    filled.append(i)
                changed = True
    return "".join(s), filled
