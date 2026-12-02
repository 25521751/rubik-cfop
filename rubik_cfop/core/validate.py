"""Kiểm tra trạng thái người chơi nhập vào có giải được không, kèm thông báo lỗi cụ thể.

Thứ tự kiểm tra (dừng ở nhóm lỗi đầu tiên vì các bước sau phụ thuộc bước trước):
  1. Đủ 54 ô, mỗi màu đúng 9 ô
  2. 6 ô tâm khác màu nhau
  3. Mỗi góc là bộ 3 màu có thật (và đúng chiều)
  4. Mỗi cạnh là cặp màu có thật
  5. Không có mảnh nào xuất hiện 2 lần
  6. Tổng độ xoắn góc chia hết cho 3
  7. Tổng độ lật cạnh chia hết cho 2
  8. Chẵn lẻ hoán vị góc = chẵn lẻ hoán vị cạnh
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import List

from .cube import CENTERS, COLOR_NAMES, Cube
from .cubie import (CORNER_FACELETS, EDGE_FACELETS, CubieState, permutation_parity,
                    piece_colors)


@dataclass
class Issue:
    code: str
    message: str
    facelets: List[int] = field(default_factory=list)  # các ô nên tô sáng trên giao diện


@dataclass
class ValidationResult:
    issues: List[Issue]
    cubie: CubieState | None = None

    @property
    def ok(self) -> bool:
        return not self.issues

    def __str__(self) -> str:
        if self.ok:
            return "Hợp lệ: khối Rubik này giải được."
        return "\n".join(f"- {i.message}" for i in self.issues)


def _name(c: str) -> str:
    return COLOR_NAMES.get(c, f"'{c}'")


def _names(cols) -> str:
    return "–".join(_name(c) for c in cols)


def validate(colors: str | Cube) -> ValidationResult:
    if isinstance(colors, Cube):
        colors = colors.colors
    colors = colors.strip().replace(" ", "").replace("\n", "")
    issues: List[Issue] = []

    # 1. số ô và số lượng mỗi màu
    if len(colors) != 54:
        return ValidationResult([Issue("length", f"Cần đúng 54 ô màu, hiện có {len(colors)} ô.")])
    count = Counter(colors)
    center_cols = [colors[i] for i in CENTERS]
    for c in sorted(count, key=lambda c: -count[c]):
        if count[c] != 9:
            issues.append(Issue(
                "color_count", f"Màu {_name(c)} có {count[c]} ô (cần 9).",
                [i for i, ch in enumerate(colors) if ch == c] if count[c] > 9 else []))
    if issues or len(count) != 6:
        if len(count) != 6 and not issues:
            issues.append(Issue("color_count", f"Cần đúng 6 màu, hiện có {len(count)} màu."))
        return ValidationResult(issues)

    # 2. tâm
    if len(set(center_cols)) != 6:
        dup = [i for i in CENTERS if center_cols.count(colors[i]) > 1]
        return ValidationResult([Issue("centers", "Các ô tâm phải có 6 màu khác nhau.", dup)])

    cube = Cube(colors)
    corners, edges = piece_colors(cube)

    # 3. góc
    found_c: List[int | None] = []
    for pos, fs in enumerate(CORNER_FACELETS):
        cols = tuple(colors[i] for i in fs)
        match = None
        mirrored = False
        for j, ref in enumerate(corners):
            if set(cols) == set(ref):
                if any(all(cols[(k + o) % 3] == ref[k] for k in range(3)) for o in range(3)):
                    match = j
                else:
                    mirrored = True
        found_c.append(match)
        if match is None:
            if mirrored:
                msg = (f"Góc có các màu {_names(cols)} bị sai thứ tự màu — "
                       "góc thật không thể có thứ tự này, hãy kiểm tra lại 3 ô của góc.")
            else:
                msg = f"Góc có các màu {_names(cols)} không tồn tại trên khối Rubik."
            issues.append(Issue("corner", msg, list(fs)))

    # 4. cạnh
    found_e: List[int | None] = []
    for pos, fs in enumerate(EDGE_FACELETS):
        cols = tuple(colors[i] for i in fs)
        match = None
        for j, ref in enumerate(edges):
            if cols == ref or cols == ref[::-1]:
                match = j
        found_e.append(match)
        if match is None:
            issues.append(Issue("edge", f"Cạnh có các màu {_names(cols)} không tồn tại trên khối Rubik.",
                                list(fs)))

    # 5. trùng mảnh
    for kind, found, table, refs in (("góc", found_c, CORNER_FACELETS, corners),
                                     ("cạnh", found_e, EDGE_FACELETS, edges)):
        for j in set(x for x in found if x is not None):
            where = [p for p, x in enumerate(found) if x == j]
            if len(where) > 1:
                issues.append(Issue(
                    "duplicate", f"Mảnh {kind} {_names(refs[j])} xuất hiện {len(where)} lần.",
                    [i for p in where for i in table[p]]))
    if issues:
        return ValidationResult(issues)

    # Đến đây mỗi mảnh xuất hiện đúng 1 lần → tính hướng
    cp = [x for x in found_c]  # type: ignore[misc]
    co = []
    for pos, fs in enumerate(CORNER_FACELETS):
        ref = corners[cp[pos]]
        cols = tuple(colors[i] for i in fs)
        co.append(next(o for o in range(3) if all(cols[(k + o) % 3] == ref[k] for k in range(3))))
    ep = [x for x in found_e]  # type: ignore[misc]
    eo = [0 if tuple(colors[i] for i in fs) == edges[ep[pos]] else 1
          for pos, fs in enumerate(EDGE_FACELETS)]
    state = CubieState(cp, co, ep, eo)  # type: ignore[arg-type]

    if sum(co) % 3:
        issues.append(Issue(
            "twist", "Có một góc bị xoắn (tổng độ xoắn góc không chia hết cho 3). "
                     "Có thể bạn nhập nhầm thứ tự màu ở một góc, hoặc góc đã bị vặn lệch trên khối thật."))
    if sum(eo) % 2:
        issues.append(Issue(
            "flip", "Có một cạnh bị lật (tổng độ lật cạnh lẻ). "
                    "Có thể bạn nhập ngược 2 màu của một cạnh."))
    if permutation_parity(cp) != permutation_parity(ep):
        issues.append(Issue(
            "parity", "Hai mảnh bị đổi chỗ cho nhau (sai chẵn lẻ hoán vị). "
                      "Hãy kiểm tra lại các mặt — có thể nhập nhầm hai ô cùng loại."))
    return ValidationResult(issues, state if not issues else None)
