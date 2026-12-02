"""Sinh bảng công thức F2L bằng tìm kiếm (chạy một lần lúc phát triển → data/f2l.json).

Với khe phía trước–phải (FR): đặt cặp góc + cạnh vào mọi vị trí có thể ở tầng trên / trong khe,
tìm chuỗi ngắn nhất chỉ dùng R, U, F đưa cặp vào khe mà KHÔNG phá cross và 3 khe còn lại.
Kỹ thuật: gặp nhau ở giữa (meet-in-the-middle) trên trạng thái đã "che" tầng trên.

Chạy:  python -m rubik_cfop.solver.cfop.build_f2l
"""
from __future__ import annotations

import json
import time
from typing import Dict, List, Tuple

from ...core import notation
from ...core.cube import Cube, apply_perm, move_perm
from ...core.cubie import CORNER_FACELETS, EDGE_FACELETS
from ..tables import DATA_DIR

MOVES = tuple(f + s for f in "URF" for s in ("", "2", "'"))
X = ord("X")
U_CORNERS, U_EDGES = (0, 1, 2, 3), (0, 1, 2, 3)
SLOT_CORNER, SLOT_EDGE = 4, 8  # DFR, FR


def _masked_target() -> bytes:
    s = bytearray(Cube().state)
    for c in U_CORNERS:
        for i in CORNER_FACELETS[c]:
            s[i] = X
    for e in U_EDGES:
        for i in EDGE_FACELETS[e]:
            s[i] = X
    return bytes(s)


def case_state(cpos: int, cori: int, epos: int, eori: int) -> bytes:
    solved = Cube().state
    s = bytearray(_masked_target())
    ccol = [solved[i] for i in CORNER_FACELETS[SLOT_CORNER]]
    ecol = [solved[i] for i in EDGE_FACELETS[SLOT_EDGE]]
    for i in CORNER_FACELETS[SLOT_CORNER] + EDGE_FACELETS[SLOT_EDGE]:
        s[i] = X
    for k in range(3):
        s[CORNER_FACELETS[cpos][(k + cori) % 3]] = ccol[k]
    for k in range(2):
        s[EDGE_FACELETS[epos][(k + eori) % 2]] = ecol[k]
    return bytes(s)


def _bfs(start: bytes, depth: int) -> Dict[bytes, Tuple[str, ...]]:
    perms = {m: move_perm(m) for m in MOVES}
    seen: Dict[bytes, Tuple[str, ...]] = {start: ()}
    frontier = [(start, ())]
    for _ in range(depth):
        nxt = []
        for st, seq in frontier:
            last = seq[-1][0] if seq else None
            for m in MOVES:
                if m[0] == last:
                    continue
                ns = apply_perm(st, perms[m])
                if ns not in seen:
                    seen[ns] = seq + (m,)
                    nxt.append((ns, seq + (m,)))
        frontier = nxt
    return seen


def _score(seq: List[str]) -> tuple:
    """Ưu tiên công thức dễ thực hiện bằng tay: ngắn, ít F, ít R2/F2."""
    cost = len(seq) + 0.8 * sum(m[0] == "F" for m in seq) \
        + 0.5 * sum(m in ("R2", "F2") for m in seq)
    return (cost, len(seq), seq)


def build(back_depth: int = 6, fwd_depth: int = 6) -> Dict[str, List[str]]:
    t0 = time.time()
    back = _bfs(_masked_target(), back_depth)
    print(f"backward: {len(back)} trạng thái, {time.time() - t0:.1f}s")
    table: Dict[str, List[str]] = {}
    for cp in (0, 1, 2, 3, SLOT_CORNER):
        for co in range(3):
            for ep in (0, 1, 2, 3, SLOT_EDGE):
                for eo in range(2):
                    if (cp, co, ep, eo) == (SLOT_CORNER, 0, SLOT_EDGE, 0):
                        continue
                    start = case_state(cp, co, ep, eo)
                    fwd = _bfs(start, fwd_depth)
                    best = None
                    for st, fseq in fwd.items():
                        b = back.get(st)
                        if b is None:
                            continue
                        sol = notation.simplify(list(fseq) + notation.invert(b))
                        if best is None or _score(sol) < _score(best):
                            best = sol
                    if best is None:
                        raise RuntimeError(f"Không tìm thấy lời giải cho {(cp, co, ep, eo)}")
                    assert apply_perm(start, _compose(best)) == _masked_target()
                    table[f"{cp},{co},{ep},{eo}"] = best
    print(f"xong {len(table)} tình huống, dài nhất {max(map(len, table.values()))} bước, "
          f"{time.time() - t0:.1f}s")
    return table


def _compose(seq):
    from ...core.cube import compose
    return compose(seq)


def human_candidates():
    """Đọc data/f2l_human.txt → [(dòng gốc, công thức không xoay khối)] hợp lệ."""
    from ...core.cube import without_rotations
    out = []
    for line in (DATA_DIR / "f2l_human.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append((line, without_rotations(notation.parse(line))))
    return out


def combine(search: Dict[str, List[str]]) -> Dict[str, dict]:
    """Ưu tiên công thức người chơi hay dùng (kèm chỉnh U trước), thiếu thì dùng kết quả tìm kiếm."""
    target = _masked_target()
    from ...core.cube import compose
    by_state = {}
    for orig, rf in human_candidates():
        st = apply_perm(target, compose(notation.invert(rf)))
        by_state.setdefault(st, []).append((orig, rf))
    table = {}
    for key, found in search.items():
        st = case_state(*map(int, key.split(",")))
        best = None
        for auf in ("", "U", "U2", "U'"):
            pre = notation.parse(auf)
            for orig, rf in by_state.get(apply_perm(st, compose(pre)), []):
                seq = notation.simplify(pre + rf)
                if best is None or _score(seq) < _score(best[1]):
                    best = ((auf + " " + orig).strip(), seq)
        if best:
            assert apply_perm(st, compose(best[1])) == target
            table[key] = {"alg": " ".join(best[1]), "orig": best[0], "src": "human"}
        else:
            table[key] = {"alg": " ".join(found), "orig": " ".join(found), "src": "search"}
    return table


if __name__ == "__main__":
    tbl = combine({k: v for k, v in build(7, 5).items()})
    (DATA_DIR / "f2l.json").write_text(json.dumps(dict(sorted(tbl.items())), indent=1,
                                                  ensure_ascii=False), encoding="utf-8")
    print(sum(v["src"] == "human" for v in tbl.values()), "tình huống dùng công thức quen thuộc")
