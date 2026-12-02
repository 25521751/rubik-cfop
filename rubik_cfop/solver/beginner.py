"""Phương pháp cho người mới: giải từng tầng (Layer-by-layer), chỉ cần vài công thức ngắn.

  1. Dấu cộng trắng (mặt dưới)            — tự nghĩ, chương trình chia theo từng cạnh
  2. Góc tầng 1                           — đưa góc lên trên khe rồi lặp  R U R' U'
  3. Cạnh tầng 2                          — tạo chữ T rồi dùng công thức trái / phải
  4. Dấu cộng vàng                        — F R U R' U' F'  (chấm → chữ L → đường thẳng → dấu cộng)
  5. Lật góc vàng                         — Sune  R U R' U R U2 R'
  6. Đổi chỗ góc vàng                     — R' F R' B2 R F' R' B2 R2
  7. Đổi chỗ cạnh vàng                    — R U' R U R U R U' R' U' R2  (hoặc chiều ngược lại)
"""
from __future__ import annotations

from typing import Callable, List, Optional, Sequence, Tuple

from ..core import notation
from ..core.cube import COLOR_NAMES, Cube
from ..core.cubie import CORNER_FACELETS, EDGE_FACELETS
from .cfop.solver import (AUF, CFOPSolver, Solution, Step, _corners_with_auf, _solved_with_auf,
                          _u_edges_oriented, _u_face_done, locate_corner, locate_edge)

SLOT_ROT = ("", "y", "y2", "y'")
CORNER_UP = {5: "L' U' L", 6: "L U L'", 7: "R' U' R"}   # đưa góc kẹt ở khe khác lên tầng trên
RIGHT_ALG = "U R U' R' U' F' U F"
RIGHT_ALG_FROM_SIDE = "U' F' U F U R U' R'"
SEXY = "R U R' U'"
EDGE_FLIP = "F R U R' U' F'"
SUNE = "R U R' U R U2 R'"
A_PERM = "R' F R' B2 R F' R' B2 R2"
U_PERMS = (("Ua", "R U' R U R U R U' R' U' R2"), ("Ub", "R2 U R U R' U' R' U' R' U R'"))


def _cn(c: str) -> str:
    return COLOR_NAMES.get(c, c)


def _macro_search(c: Cube, macros: Sequence[Tuple[str, str]], goal: Callable[[Cube], bool],
                  depth: int = 4) -> Optional[List[Tuple[str, str, List[str]]]]:
    """Tìm số lần (chỉnh U + công thức) ít nhất để đạt mục tiêu. Trả về [(auf, tên, bước)]."""
    frontier = [(c, [])]
    seen = {c.state}
    for _ in range(depth):
        nxt = []
        for cube, path in frontier:
            for a in AUF:
                for name, alg in macros:
                    seq = notation.parse(a) + notation.parse(alg)
                    t = cube.applied(seq)
                    if goal(t):
                        return path + [(a, name, seq)]
                    if t.state not in seen:
                        seen.add(t.state)
                        nxt.append((t, path + [(a, name, seq)]))
        frontier = nxt
    return None


def _edges_pattern(c: Cube) -> str:
    u = c.center("U")
    f = c.face("U")
    up = [f[i] == u for i in (1, 5, 7, 3)]  # B R F L
    n = sum(up)
    if n == 0:
        return "chấm (không cạnh vàng nào hướng lên)"
    if n == 2:
        if up[0] == up[2]:
            return "đường thẳng — đặt nằm ngang rồi làm công thức"
        return "chữ L — đặt chữ L ở góc sau–trái rồi làm công thức"
    return "dấu cộng"


def _corner_count(c: Cube) -> int:
    u = c.center("U")
    f = c.face("U")
    return sum(f[i] == u for i in (0, 2, 6, 8))


class BeginnerSolver:
    def solve(self, cube: Cube) -> Solution:
        c = cube.copy()
        if c.is_solved():
            return Solution([], "Người mới (từng tầng)")
        cf = CFOPSolver("2-look", cross_color="W")
        steps: List[Step] = []
        steps += cf._orient(c)
        for st in cf._cross(c):
            st.stage = "Tầng 1: cross"
            steps.append(st)
        steps += self._first_corners(c)
        steps += self._middle_edges(c)
        steps += self._yellow_cross(c)
        steps += self._yellow_corners(c)
        steps += self._permute(c)
        if not c.is_solved():
            raise RuntimeError("Bộ giải người mới không hoàn thành.")
        return Solution(steps, "Người mới (từng tầng)")

    # ---------------- tầng 1: góc ----------------
    def _first_corners(self, c: Cube) -> List[Step]:
        steps = []
        for _ in range(4):
            best = None
            for rot in SLOT_ROT:
                t = c.applied(rot)
                d, f, r = t.center("D"), t.center("F"), t.center("R")
                pos, ori = locate_corner(t, (d, f, r))
                if (pos, ori) == (4, 0):
                    continue
                moves = notation.parse(rot)
                notes = []
                if pos in CORNER_UP:
                    up = notation.parse(CORNER_UP[pos])
                    notes.append(f"Góc đang nằm sai khe ở tầng dưới: đưa lên bằng {CORNER_UP[pos]}.")
                    t.apply(up)
                    moves += up
                    pos, ori = locate_corner(t, (d, f, r))
                if pos < 4:
                    for a in AUF:
                        if locate_corner(t.applied(a), (d, f, r))[0] == 0:
                            break
                    if a:
                        notes.append(f"Xoay mặt trên ({a}) để góc nằm ngay trên khe trước–phải.")
                    t.apply(a)
                    moves += notation.parse(a)
                reps = 0
                while locate_corner(t, (d, f, r)) != (4, 0):
                    t.apply(SEXY)
                    moves += notation.parse(SEXY)
                    reps += 1
                    if reps > 6:
                        raise RuntimeError("corner loop")
                cand = (notation.count_moves(moves), rot, moves, notes, reps, (d, f, r))
                if best is None or cand[0] < best[0]:
                    best = cand
            if best is None:
                break
            _, rot, moves, notes, reps, (d, f, r) = best
            hl_cube = c.applied(rot)
            pos, _ = locate_corner(hl_cube, (d, f, r))
            c.apply(moves)
            expl = ([f"Xoay cả khối ({rot}) để khe của góc này ở trước–phải."] if rot else []) + notes
            expl.append(f"Lặp {SEXY} {reps} lần cho tới khi góc vào đúng chỗ, màu {_cn(d)} ở dưới. "
                        "Mẹo: đếm số lần lặp không quan trọng — cứ lặp đến khi góc đúng (tối đa 5 lần).")
            hl = list(CORNER_FACELETS[pos])
            if rot:
                from .cfop.solver import _map_index
                hl = [_map_index(i, notation.invert(notation.parse(rot))) for i in hl]
            steps.append(Step("Tầng 1: góc", f"Góc {_cn(d)}–{_cn(f)}–{_cn(r)}", notation.simplify(moves),
                              " ".join(expl), hl))
        return steps

    # ---------------- tầng 2 ----------------
    def _middle_edges(self, c: Cube) -> List[Step]:
        steps = []
        u = c.center("U")
        for _ in range(8):
            best = None
            for rot in SLOT_ROT:
                t = c.applied(rot)
                f, r = t.center("F"), t.center("R")
                pos, ori = locate_edge(t, (f, r))
                if (pos, ori) == (8, 0):
                    continue
                # lấy ra: khe trước–phải của khung này đang chứa cạnh sai (dùng khi không còn cạnh nào ở trên)
                stuck_cand = (99, rot, notation.parse(rot + " " + RIGHT_ALG),
                              "Không còn cạnh tầng 2 nào ở tầng trên: dùng công thức phải để đẩy cạnh "
                              "đang nằm sai trong khe này lên tầng trên, rồi làm lại.", f, r, True)
                cand = None
                if pos < 4:
                    for a in AUF:
                        for alg, side in ((RIGHT_ALG, "phải"), (RIGHT_ALG_FROM_SIDE, "trái")):
                            seq = notation.parse(a) + notation.parse(alg)
                            tt = t.applied(seq)
                            if locate_edge(tt, (f, r)) == (8, 0):
                                txt = (f"Xoay mặt trên ({a}) để tạo chữ T: " if a else "Đã có chữ T: ") + (
                                    f"màu {_cn(f)} của cạnh nằm trên tâm {_cn(f)} (mặt trước), cạnh cần đi "
                                    f"sang phải → công thức phải {RIGHT_ALG}." if side == "phải" else
                                    f"màu {_cn(r)} của cạnh nằm trên tâm {_cn(r)} (mặt phải), cạnh cần đi "
                                    f"sang trái (vào khe trước) → {RIGHT_ALG_FROM_SIDE}.")
                                c2 = (notation.count_moves(seq), rot, notation.parse(rot) + seq, txt, f, r, False)
                                if cand is None or c2[0] < cand[0]:
                                    cand = c2
                cand = cand or stuck_cand
                if cand and (best is None or cand[0] < best[0]):
                    best = cand
            if best is None:
                break
            _, rot, seq, txt, f, r, stuck = best
            pos, _ = locate_edge(c.applied(rot), (f, r))
            hl = list(EDGE_FACELETS[pos])
            if rot:
                from .cfop.solver import _map_index
                hl = [_map_index(i, notation.invert(notation.parse(rot))) for i in hl]
            c.apply(seq)
            pre = f"Xoay cả khối ({rot}) để khe cần giải ở trước–phải. " if rot else ""
            steps.append(Step("Tầng 2", f"Cạnh {_cn(f)}–{_cn(r)}" + (" (lấy ra)" if stuck else ""),
                              seq, pre + txt, hl))  # không gộp bước, để khớp đúng lời giải thích
        return steps

    # ---------------- tầng 3 ----------------
    def _yellow_cross(self, c: Cube) -> List[Step]:
        if _u_edges_oriented(c):
            return []
        path = _macro_search(c, [("F R U R' U' F'", EDGE_FLIP)], _u_edges_oriented, 4)
        steps = []
        for a, _, seq in path:
            pat = _edges_pattern(c)
            c.apply(seq)
            name = {"c": "Chấm (dot)", "đ": "Đường thẳng"}.get(pat[0], "Chữ L")
            steps.append(Step("Dấu cộng vàng", name, seq,
                              f"Mặt trên đang là hình {pat}. Công thức {EDGE_FLIP} biến chấm → chữ L → "
                              "đường thẳng → dấu cộng." + (f" Chỉnh mặt trên ({a}) trước." if a else ""),
                              [1, 3, 5, 7]))
        return steps

    def _yellow_corners(self, c: Cube) -> List[Step]:
        if _u_face_done(c):
            return []
        path = _macro_search(c, [("Sune", SUNE)], _u_face_done, 4)
        steps = []
        for a, _, seq in path:
            n = _corner_count(c)
            rule = {0: "Không góc nào vàng hướng lên: xoay mặt trên sao cho góc trước–trái có màu vàng "
                       "quay sang trái.",
                    1: "Một góc vàng hướng lên (hình con cá): đặt góc đó ở trước–trái.",
                    2: "Hai góc vàng hướng lên: xoay sao cho góc trước–trái có màu vàng quay ra phía trước."}
            c.apply(seq)
            steps.append(Step("Lật góc vàng", f"{n} góc vàng hướng lên", seq,
                              f"{rule.get(n, '')} Làm Sune: {SUNE}. Lặp lại tới khi cả mặt trên vàng.",
                              [0, 2, 6, 8]))
        return steps

    def _permute(self, c: Cube) -> List[Step]:
        steps = []
        if _corners_with_auf(c) is None:
            path = _macro_search(c, [("A", A_PERM)], lambda x: _corners_with_auf(x) is not None, 3)
            for a, _, seq in path:
                c.apply(seq)
                steps.append(Step("Đổi chỗ góc vàng", "Góc tầng trên", seq,
                                  "Tìm hai góc cùng màu ở một mặt bên ('đèn pha') và đặt chúng ở mặt sau; "
                                  f"nếu không có thì làm từ hướng bất kỳ. Công thức: {A_PERM}."
                                  + (f" (Chỉnh mặt trên {a} trước.)" if a else "")))
        if _solved_with_auf(c) is None:
            path = _macro_search(c, U_PERMS, lambda x: _solved_with_auf(x) is not None, 3)
            for a, name, seq in path:
                c.apply(seq)
                steps.append(Step("Đổi chỗ cạnh vàng", f"{name}", seq,
                                  "Đặt mặt bên đã đúng hoàn toàn ở phía sau rồi làm công thức "
                                  f"(làm lại nếu cần). {dict(U_PERMS)[name]}."
                                  + (f" (Chỉnh mặt trên {a} trước.)" if a else "")))
        a = _solved_with_auf(c)
        if a:
            c.apply(a)
            steps.append(Step("AUF", "Hoàn thành", [a], "Xoay mặt trên lần cuối."))
        return steps
