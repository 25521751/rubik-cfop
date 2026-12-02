"""Bộ giải CFOP theo quy tắc, có lời giải thích cho từng bước.

Các giai đoạn:
  0. Cầm khối: xoay cả khối để màu cross (mặc định trắng) nằm ở mặt dưới.
  1. Cross: 4 cạnh trắng về mặt dưới, khớp tâm bên (tìm lời giải tối ưu, ≤ 8 bước).
  2. F2L: 4 cặp góc–cạnh vào 4 khe. Mỗi lần chọn cặp "rẻ" nhất, nhận diện tình huống,
     áp công thức trong bảng (data/f2l.json).
  3. OLL: mặt trên cùng màu (2-look: 3 + 7 công thức; full: 57).
  4. PLL: hoán vị tầng cuối (2-look: 2 + 4 công thức; full: 21), rồi chỉnh U (AUF).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

from ...core import notation
from ...core.cube import COLOR_NAMES, Cube
from ...core.cubie import CORNER_FACELETS, EDGE_FACELETS
from ..tables import (CROSS_SIDES, CROSS_TARGET, DATA_DIR, FACE_TURNS, cross_key, cross_table,
                      sticker_dest)

AUF = ("", "U", "U2", "U'")
ORIENTATIONS = sorted(
    (a + (" " if a and b else "") + b for a in ("", "z2", "x2", "x", "x'", "z", "z'")
     for b in ("", "y", "y2", "y'")), key=lambda s: len(s.split()))
SLOT_ROTATION = {"FR": "", "BR": "y", "BL": "y2", "FL": "y'"}
# Lấy cặp ra khỏi khe khác (không cần xoay cả khối)
EXTRACT_BY_CORNER = {5: "L' U' L", 6: "L U L'", 7: "R' U' R"}   # DLF, DBL, DRB
EXTRACT_BY_EDGE = {9: "L' U' L", 10: "L U L'", 11: "R' U' R"}   # FL, BL, BR
SLOT_NAME_VI = {5: "trước–trái", 6: "sau–trái", 7: "sau–phải", 9: "trước–trái", 10: "sau–trái", 11: "sau–phải"}
_MOVE_ORDER = {m: i for i, m in enumerate(
    ["R", "R'", "U", "U'", "F", "F'", "L", "L'", "R2", "U2", "F2", "L2",
     "D", "D'", "D2", "B", "B'", "B2"])}


def _cn(c: str) -> str:
    return COLOR_NAMES.get(c, c)


@dataclass
class Step:
    stage: str               # "Cầm khối" | "Cross" | "F2L" | "OLL" | "PLL" | "AUF"
    case: str                # tên tình huống
    moves: List[str]
    explanation: str
    highlight: List[int] = field(default_factory=list)  # ô nên tô sáng (trạng thái trước bước)

    def __str__(self) -> str:
        mv = notation.to_str(self.moves) or "(không cần xoay)"
        return f"[{self.stage}] {self.case}: {mv}\n    {self.explanation}"


@dataclass
class Solution:
    steps: List[Step]
    method: str

    def all_moves(self) -> List[str]:
        out: List[str] = []
        for s in self.steps:
            out += s.moves
        return out

    @property
    def move_count(self) -> int:
        return notation.count_moves(self.all_moves())

    def __str__(self) -> str:
        body = "\n".join(str(s) for s in self.steps)
        return f"{body}\n=> Tổng: {self.move_count} bước ({self.method})"


@lru_cache(maxsize=None)
def _load(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def _f2l_table() -> Dict[Tuple[int, int, int, int], dict]:
    raw = _load("f2l.json")
    out = {}
    for k, v in raw.items():
        if isinstance(v, str):
            v = {"alg": v, "orig": v, "src": "search"}
        out[tuple(map(int, k.split(",")))] = {**v, "alg": notation.parse(v["alg"])}
    return out


# ---------------- tìm mảnh ----------------
def locate_corner(cube: Cube, colors: Sequence[str]) -> Tuple[int, int]:
    """(vị trí, độ xoắn) của góc có các màu `colors` (theo thứ tự U/D trước, chiều kim đồng hồ)."""
    for pos, fs in enumerate(CORNER_FACELETS):
        cols = [cube[i] for i in fs]
        for o in range(3):
            if all(cols[(k + o) % 3] == colors[k] for k in range(3)):
                return pos, o
    raise ValueError(f"Không tìm thấy góc {colors}")


def locate_edge(cube: Cube, colors: Sequence[str]) -> Tuple[int, int]:
    for pos, fs in enumerate(EDGE_FACELETS):
        cols = (cube[fs[0]], cube[fs[1]])
        if cols == tuple(colors):
            return pos, 0
        if cols == tuple(colors)[::-1]:
            return pos, 1
    raise ValueError(f"Không tìm thấy cạnh {colors}")


def _u_face_done(c: Cube) -> bool:
    u = c.center("U")
    return all(ch == u for ch in c.face("U"))


def _u_edges_oriented(c: Cube) -> bool:
    u = c.center("U")
    f = c.face("U")
    return all(f[i] == u for i in (1, 3, 5, 7))


def _corners_placed(c: Cube) -> bool:
    """4 góc tầng trên đúng vị trí (chưa cần chỉnh U)."""
    cen = {f: c.center(f) for f in "URFDLB"}
    for pos in range(4):
        fs = CORNER_FACELETS[pos]
        want = {cen["URFDLB"[i // 9]] for i in fs}
        if {c[i] for i in fs} != want:
            return False
    return True


def _solved_with_auf(c: Cube) -> Optional[str]:
    for a in AUF:
        if c.applied(a).is_solved():
            return a
    return None


def _corners_with_auf(c: Cube) -> Optional[str]:
    for a in AUF:
        if _corners_placed(c.applied(a)):
            return a
    return None


MIRROR_AXES = {"FR": (), "FL": (0,), "BR": (2,), "BL": (0, 2)}
SLOT_VI = {"FR": "trước–phải", "FL": "trước–trái", "BR": "sau–phải", "BL": "sau–trái"}
FACE_VI = {"U": "lên trên", "D": "xuống dưới", "F": "ra phía trước", "B": "ra phía sau",
           "R": "sang phải", "L": "sang trái"}


def _mirror_all(c: Cube, axes) -> Cube:
    from ...core.cube import mirror_cube
    c = c.copy()
    for a in axes:
        c = mirror_cube(c, a)
    return c


def _mirror_seq(seq, axes):
    from ...core.cube import mirror_moves
    for a in axes:
        seq = mirror_moves(seq, a)
    return seq


@lru_cache(maxsize=None)
def _mirror_index(axes: tuple) -> Tuple[int, ...]:
    """Ô i của khối soi gương ứng với ô nào của khối thật."""
    from ...core.rings import INDEX, STICKERS
    out = []
    for p, n in STICKERS:
        for a in axes:
            p = tuple(-v if k == a else v for k, v in enumerate(p))
            n = tuple(-v if k == a else v for k, v in enumerate(n))
        out.append(INDEX[(p, n)])
    return tuple(out)


class CFOPSolver:
    """Bộ giải CFOP.

    level:       '2-look' (16 công thức OLL/PLL, dễ học) hoặc 'full' (57 OLL + 21 PLL)
    cross_color: màu làm cross ('W', 'Y', ...) hoặc 'auto' (chọn màu có cross ngắn nhất)
    f2l_mode:    'mirror' — giải mọi khe không cần xoay khối (khe trái/sau dùng công thức soi gương)
                 'rotate' — xoay khối (y) để khe cần giải luôn ở trước–phải
    """

    def __init__(self, level: str = "2-look", cross_color: str = "W", f2l_mode: str = "mirror"):
        if level not in ("2-look", "full"):
            raise ValueError("level phải là '2-look' hoặc 'full'")
        if f2l_mode not in ("mirror", "rotate"):
            raise ValueError("f2l_mode phải là 'mirror' hoặc 'rotate'")
        self.level = level
        self.cross_color = cross_color
        self.f2l_mode = f2l_mode
        self._f2l = _f2l_table()

    # ------------------------------------------------------------------
    def solve(self, cube: Cube) -> Solution:
        c = cube.copy()
        if c.is_solved():
            return Solution([], f"CFOP {self.level}")
        steps: List[Step] = []
        steps += self._orient(c)
        steps += self._cross(c)
        steps += self._f2l_all(c)
        steps += self._oll(c)
        steps += self._pll(c)
        if not c.is_solved():  # không bao giờ nên xảy ra với khối hợp lệ
            raise RuntimeError("Bộ giải CFOP không hoàn thành — trạng thái có thể không hợp lệ.")
        return Solution(steps, f"CFOP {self.level}")

    # ------------------------------------------------------------------
    @staticmethod
    def _cross_locs(c: Cube) -> Tuple[int, ...]:
        cc = c.center("D")
        locs = []
        for side in CROSS_SIDES:
            pos, o = locate_edge(c, (cc, c.center(side)))
            locs.append(EDGE_FACELETS[pos][o])
        return tuple(locs)

    def cross_lengths(self, cube: Cube) -> Dict[str, int]:
        """Số bước cross tối ưu cho từng màu (dùng cho chọn màu tự động / hiển thị)."""
        out = {}
        for rot in ORIENTATIONS:
            t = cube.applied(rot)
            col = t.center("D")
            if col not in out:
                out[col] = cross_table()[cross_key(self._cross_locs(t))]
        return out

    def _orient(self, c: Cube) -> List[Step]:
        cc = self.cross_color
        note = ""
        if cc == "auto":
            lens = self.cross_lengths(c)
            best = min(lens.values())
            cc = "W" if lens.get("W") == best else min((k for k in lens if lens[k] == best))
            note = (" Chọn tự động màu có cross ngắn nhất (" +
                    ", ".join(f"{_cn(k)} {v}" for k, v in sorted(lens.items(), key=lambda x: x[1])) +
                    " bước).")
        elif cc not in c.colors:
            cc = c.center("D")
        self._cc = cc
        for rot in ORIENTATIONS:
            if c.applied(rot).center("D") == cc:
                if not rot:
                    return [Step("Cầm khối", "Giữ nguyên", [], f"Tâm {_cn(cc)} đã ở mặt dưới.{note}")] \
                        if note else []
                c.apply(rot)
                return [Step("Cầm khối", "Đặt mặt cross xuống dưới", notation.parse(rot),
                             f"Xoay cả khối để tâm {_cn(cc)} nằm ở mặt dưới "
                             f"(mặt trước là {_cn(c.center('F'))}).{note}")]
        raise RuntimeError("unreachable")

    # ------------------------------------------------------------------
    def _cross(self, c: Cube) -> List[Step]:
        cc = c.center("D")
        start = c.copy()
        locs = self._cross_locs(c)
        table = cross_table()
        dist = table[cross_key(locs)]
        if dist == 0:
            hl = [i for p in self._cross_pieces(c) for i in EDGE_FACELETS[p]]
            return [Step("Cross", "Đã có sẵn", [], f"Dấu cộng {_cn(cc)} đã đúng sẵn.", hl)]
        moves: List[str] = []
        cur = locs
        history = [cur]
        while dist:
            for m in sorted(FACE_TURNS, key=lambda m: _MOVE_ORDER[m]):
                if moves and m[0] == moves[-1][0]:
                    continue
                d = sticker_dest(m)
                nxt = tuple(d[x] for x in cur)
                if table[cross_key(nxt)] == dist - 1:
                    break
            moves.append(m)
            cur = nxt
            history.append(cur)
            dist -= 1
        # Tách lời giải thành từng đoạn: mỗi đoạn "khóa" thêm một (hoặc vài) cạnh vào đúng chỗ.
        # Một cạnh coi là đã xong nếu nó nằm ở mặt dưới, đúng vị trí so với các cạnh khác
        # (chỉ còn lệch đúng bằng các bước D phía sau).
        d1 = sticker_dest("D")

        def offset(loc, target):
            for k in range(4):
                if loc == target:
                    return k
                loc = d1[loc]
            return None

        n = len(moves)
        dleft = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            b, cnt = notation.split(moves[i])
            dleft[i] = (dleft[i + 1] + (cnt if b == "D" else 0)) % 4
        done_at = []
        for e in range(4):
            t = n
            while t > 0 and offset(history[t - 1][e], CROSS_TARGET[e]) == dleft[t - 1]:
                t -= 1
            done_at.append(t)
        steps: List[Step] = []
        prev = 0
        names = {e: f"{_cn(cc)}–{_cn(start.center(CROSS_SIDES[e]))}" for e in range(4)}
        already = [names[e] for e in range(4) if done_at[e] == 0]
        for t in sorted(set(done_at) - {0}):
            edges = [e for e in range(4) if done_at[e] == t]
            seg = moves[prev:t]
            cube_now = start.applied(moves[:prev])
            hl = []
            for e in edges:
                pos, _ = locate_edge(cube_now, (cc, cube_now.center(CROSS_SIDES[e])))
                hl += list(EDGE_FACELETS[pos])
            label = " và ".join(names[e] for e in edges)
            expl = (f"Đưa cạnh {label} xuống mặt dưới, đúng vị trí giữa tâm {_cn(cc)} và tâm "
                    + " / ".join(_cn(start.center(CROSS_SIDES[e])) for e in edges) + ".")
            if not steps:
                expl = (f"Cross tối ưu {len(moves)} bước, chia theo từng cạnh. "
                        + (f"Cạnh {', '.join(already)} đã đúng sẵn. " if already else "") + expl
                        + " Mẹo: người chơi thường tự nghĩ cross (không học công thức) và để ý "
                          "đừng làm hỏng những cạnh đã xong.")
            steps.append(Step("Cross", f"Cạnh {label}", seg, expl, hl))
            prev = t
        if prev < n:  # các bước D cuối: xoay mặt dưới cho cả dấu cộng khớp tâm
            tail = moves[prev:]
            if steps:
                steps[-1].moves = steps[-1].moves + tail
                steps[-1].explanation += (f" Cuối cùng xoay mặt dưới ({notation.to_str(tail)}) "
                                          "để cả dấu cộng khớp với các tâm.")
            else:
                steps.append(Step("Cross", "Khớp mặt dưới", tail,
                                  "Các cạnh đã đúng thứ tự, chỉ cần xoay mặt dưới cho khớp tâm."))
        c.apply(moves)
        return steps

    @staticmethod
    def _cross_pieces(c: Cube):
        cc = c.center("D")
        return [locate_edge(c, (cc, c.center(s)))[0] for s in CROSS_SIDES]

    # ------------------------------------------------------------------
    def _plan_slot(self, c: Cube, slot: str):
        """Kế hoạch giải cặp của khe `slot`. Trả về None nếu khe đã xong."""
        if self.f2l_mode == "rotate":
            rot, axes = SLOT_ROTATION[slot], ()
            t = c.applied(rot)
        else:
            rot, axes = "", MIRROR_AXES[slot]
            t = _mirror_all(c, axes)
        d, f, r = t.center("D"), t.center("F"), t.center("R")
        corner = locate_corner(t, (d, f, r))
        edge = locate_edge(t, (f, r))
        if (corner[0], corner[1], edge[0], edge[1]) == (4, 0, 8, 0):
            return None
        hl = list(CORNER_FACELETS[corner[0]]) + list(EDGE_FACELETS[edge[0]])
        moves: List[str] = []
        notes: List[str] = []

        def stuck(cp, ep):
            return (cp[0] in EXTRACT_BY_CORNER) + (ep[0] in EXTRACT_BY_EDGE)

        for _guard in range(6):  # lấy cặp ra khỏi khe khác nếu cần
            if not stuck(corner, edge):
                break
            what = "Góc" if corner[0] in EXTRACT_BY_CORNER else "Cạnh"
            ex = EXTRACT_BY_CORNER[corner[0]] if what == "Góc" else EXTRACT_BY_EDGE[edge[0]]
            for a in AUF:  # chỉnh U trước để không đẩy mảnh còn lại vào khe khác
                seq = notation.parse(a + " " + ex)
                tt = t.applied(seq)
                c2, e2 = locate_corner(tt, (d, f, r)), locate_edge(tt, (f, r))
                if stuck(c2, e2) < stuck(corner, edge):
                    break
            shown = _mirror_seq(seq, axes)
            notes.append(f"{what} của cặp đang kẹt ở khe khác: lấy ra bằng {notation.to_str(shown)}.")
            t.apply(seq)
            moves += seq
            corner, edge = c2, e2
        key = (corner[0], corner[1], edge[0], edge[1])
        entry = self._f2l[key]
        desc = _describe_f2l(t, key)
        moves += entry["alg"]
        real_moves = notation.parse(rot) + _mirror_seq(moves, axes)
        alg_real = _mirror_seq(entry["alg"], axes)
        orig = entry["orig"] if not axes else None
        if axes:
            mi = _mirror_index(axes)
            hl = [mi[i] for i in hl]
        elif rot:
            inv = notation.invert(notation.parse(rot))
            hl = [_map_index(i, inv) for i in hl]
        return {"cost": notation.count_moves(real_moves) + (1 if rot else 0), "moves": real_moves,
                "pair": (d, f, r), "desc": desc, "notes": notes, "alg": alg_real, "orig": orig,
                "rot": rot, "hl": hl, "mirrored": bool(axes)}

    def _f2l_all(self, c: Cube) -> List[Step]:
        steps = []
        for _ in range(4):
            plans = [(p["cost"], slot, p) for slot in SLOT_ROTATION
                     if (p := self._plan_slot(c, slot)) is not None]
            if not plans:
                break
            _, slot, p = min(plans, key=lambda x: x[0])
            c.apply(p["moves"])
            d, f, r = p["pair"]
            expl = []
            if p["rot"]:
                expl.append(f"Xoay cả khối ({p['rot']}) để khe cần giải nằm ở trước–phải.")
            elif slot != "FR":
                expl.append(f"Khe {SLOT_VI[slot]}: dùng công thức soi gương của khe trước–phải, "
                            "không cần xoay khối.")
            expl += p["notes"]
            expl.append(f"Tình huống: {p['desc']}")
            alg_txt = notation.to_str(p["alg"])
            line = f"Công thức: {alg_txt}."
            if p["orig"] and p["orig"].split() != p["alg"]:
                line += f" (Trong các bảng F2L thường viết: {p['orig']}.)"
            expl.append(line)
            slot_name = f"{_cn(c.center('F'))}–{_cn(c.center('R'))}" if p["rot"] or slot == "FR" \
                else SLOT_VI[slot]
            steps.append(Step("F2L", f"Cặp {_cn(d)}–{_cn(f)}–{_cn(r)} vào khe {slot_name}",
                              notation.simplify(p["moves"]), " ".join(expl), p["hl"]))
        return steps

    # ------------------------------------------------------------------
    def _best_alg(self, c: Cube, entries, goal) -> Optional[Tuple[str, dict, List[str]]]:
        best = None
        for e in entries:
            alg = notation.parse(e["alg"])
            for a in AUF:
                seq = notation.parse(a) + alg
                if goal(c.applied(seq)):
                    if best is None or notation.count_moves(seq) < notation.count_moves(best[2]):
                        best = (a, e, seq)
        return best

    def _oll(self, c: Cube) -> List[Step]:
        if _u_face_done(c):
            return [Step("OLL", "OLL skip", [], "Mặt trên đã cùng màu sẵn — bỏ qua OLL.")]
        data = _load("oll.json")
        hl = list(range(0, 9)) + [9, 10, 11, 18, 19, 20, 36, 37, 38, 45, 46, 47]
        if self.level == "full":
            hit = self._best_alg(c, data["full"], _u_face_done)
            if hit:
                a, e, seq = hit
                c.apply(seq)
                pre = f"Chỉnh U ({a}) để đặt đúng tình huống, rồi " if a else ""
                return [Step("OLL", e["name"], seq,
                             f"{pre}áp công thức OLL để cả mặt trên thành màu {_cn(c.center('U'))}.", hl)]
        steps = []
        u = _cn(c.center("U"))
        if not _u_edges_oriented(c):
            a, e, seq = self._best_alg(c, data["two_look_edges"], _u_edges_oriented)
            c.apply(seq)
            steps.append(Step("OLL", f"Cạnh: {e['name']}", seq,
                              f"Tạo dấu cộng {u} trên mặt trên. {e['hint']}", hl))
        if not _u_face_done(c):
            a, e, seq = self._best_alg(c, data["two_look_corners"], _u_face_done)
            c.apply(seq)
            steps.append(Step("OLL", f"Góc: {e['name']}", seq,
                              f"Lật các góc để cả mặt trên thành màu {u}. {e['hint']}", hl))
        return steps

    def _pll(self, c: Cube) -> List[Step]:
        data = _load("pll.json")
        hl = [9, 10, 11, 18, 19, 20, 36, 37, 38, 45, 46, 47]
        steps: List[Step] = []
        auf = _solved_with_auf(c)
        if auf is not None:
            if auf:
                c.apply(auf)
                steps.append(Step("AUF", "Chỉnh tầng trên", [auf], "PLL skip — chỉ cần xoay mặt trên."))
            return steps
        if self.level == "full":
            hit = self._best_alg(c, data["full"], lambda x: _solved_with_auf(x) is not None)
            if hit:
                a, e, seq = hit
                c.apply(seq)
                steps.append(Step("PLL", f"{e['name']}-perm", seq,
                                  "Hoán vị các mảnh tầng trên về đúng chỗ.", hl))
        else:
            if _corners_with_auf(c) is None:
                a, e, seq = self._best_alg(c, data["two_look_corners"], lambda x: _corners_with_auf(x) is not None)
                c.apply(seq)
                steps.append(Step("PLL", f"Góc: {e['name']}", seq, f"Đưa 4 góc về đúng vị trí. {e['hint']}", hl))
            # không tách bước "khớp góc": cách chỉnh U được gộp vào đầu công thức cạnh
            if _solved_with_auf(c) is None:
                a, e, seq = self._best_alg(c, data["two_look_edges"], lambda x: _solved_with_auf(x) is not None)
                c.apply(seq)
                steps.append(Step("PLL", f"Cạnh: {e['name']}-perm", seq, f"Đưa 4 cạnh về đúng vị trí. {e['hint']}", hl))
        auf = _solved_with_auf(c)
        if auf:
            c.apply(auf)
            steps.append(Step("AUF", "Chỉnh tầng trên", [auf], "Xoay mặt trên lần cuối để hoàn thành."))
        return steps


def _map_index(i: int, moves: Sequence[str]) -> int:
    for m in moves:
        i = sticker_dest(m)[i]
    return i


def _describe_f2l(t: Cube, key: Tuple[int, int, int, int]) -> str:
    """Mô tả tình huống F2L (trong khung khe trước–phải) và hướng làm, bằng lời."""
    cp, co, ep, eo = key
    from ...core.cubie import face_of
    csticker = CORNER_FACELETS[cp][co]          # ô đang chứa màu cross của góc
    cross_dir = FACE_VI[face_of(csticker)]
    if cp == 4:
        cpart = "góc đã nằm dưới khe" + (", đúng hướng" if co == 0 else f", màu cross quay {cross_dir}")
    else:
        cpart = f"góc ở tầng trên, màu cross hướng {cross_dir}"
    if ep == 8:
        epart = "cạnh đã nằm trong khe" + (" nhưng bị lật" if eo else ", đúng hướng")
    else:
        epart = "cạnh ở tầng trên"
    text = f"{cpart}; {epart}."
    if cp < 4 and ep < 4:
        cfaces = {face_of(i): t[i] for i in CORNER_FACELETS[cp]}
        efaces = {face_of(i): t[i] for i in EDGE_FACELETS[ep]}
        if set(efaces) <= set(cfaces):
            if all(cfaces[k] == v for k, v in efaces.items()):
                return text + " Góc và cạnh đã dính thành cặp — chỉ cần đưa cả cặp vào khe."
            hint = " Góc và cạnh nằm cạnh nhau nhưng chưa khớp màu — tách ra rồi ghép lại đúng."
        else:
            hint = " Ghép góc với cạnh thành một cặp ở tầng trên, rồi đưa cặp vào khe."
        if co == 0:
            hint = (" Màu cross hướng lên là nhóm khó hơn: thường phải đưa góc xuống/tách khỏi cạnh,"
                    " tạo cặp, rồi mới đưa vào khe.")
        return text + hint
    if cp == 4 and ep < 4:
        return text + " Góc đã ở dưới khe: đưa cạnh vào, nếu góc sai hướng thì nhấc góc lên ghép cùng cạnh."
    if ep == 8 and cp < 4:
        return text + " Cạnh đã ở trong khe: nhấc cạnh ra ghép với góc rồi đưa cả cặp vào."
    return text + " Cả hai đã ở trong khe nhưng sai: lấy cả cặp ra rồi đưa vào lại cho đúng."
