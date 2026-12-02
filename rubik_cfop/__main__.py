"""Dòng lệnh để thử phần lõi (chưa có giao diện).

  python -m rubik_cfop scramble [--moves]
  python -m rubik_cfop solve "R U R' U' F2 ..."      [--level full] [--fast]
  python -m rubik_cfop solve --colors <54 ký tự màu>  (thứ tự mặt U R F D L B)
  python -m rubik_cfop validate <54 ký tự màu>
  python -m rubik_cfop practice pll T
  python -m rubik_cfop bench [-n 200]
"""
from __future__ import annotations

import argparse
import random
import sys
import time

from .core import notation
from .core.cube import Cube
from .core.validate import validate
from .scramble import generator, practice
from .solver import kociemba_adapter
from .solver.cfop.solver import CFOPSolver


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="rubik_cfop", description="Lõi chương trình giải Rubik 3x3x3 (CFOP)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("scramble", help="tạo scramble ngẫu nhiên")
    s.add_argument("--moves", action="store_true", help="dùng 25 bước ngẫu nhiên thay vì random-state")
    s.add_argument("-n", type=int, default=1)

    s = sub.add_parser("solve", help="giải từ scramble hoặc từ màu nhập vào")
    s.add_argument("scramble", nargs="?")
    s.add_argument("--colors", help="54 ký tự màu theo thứ tự U R F D L B (W Y R O G B)")
    s.add_argument("--level", choices=["2-look", "full"], default="2-look")
    s.add_argument("--fast", action="store_true", help="giải nhanh bằng Kociemba (~20 bước)")

    s = sub.add_parser("validate", help="kiểm tra 54 ô màu có giải được không")
    s.add_argument("colors")

    s = sub.add_parser("practice", help="scramble cho một tình huống OLL/PLL cụ thể")
    s.add_argument("stage", choices=["oll", "pll", "ll"])
    s.add_argument("name", nargs="?")

    s = sub.add_parser("bench", help="giải thử nhiều scramble ngẫu nhiên")
    s.add_argument("-n", type=int, default=100)
    s.add_argument("--level", choices=["2-look", "full"], default="2-look")

    a = p.parse_args(argv)

    if a.cmd == "scramble":
        for _ in range(a.n):
            print(notation.to_str(generator.generate("moves" if a.moves else "state")))
    elif a.cmd == "solve":
        if a.colors:
            res = validate(a.colors)
            if not res.ok:
                print("Trạng thái không hợp lệ:\n" + str(res))
                return 1
            cube = Cube(a.colors)
        elif a.scramble:
            cube = Cube.from_scramble(a.scramble)
        else:
            p.error("cần scramble hoặc --colors")
        print(cube.net(), "\n")
        if a.fast:
            if not kociemba_adapter.available():
                print("Chưa cài thư viện kociemba (pip install kociemba).")
                return 1
            sol = kociemba_adapter.solve(cube)
            print(f"Kociemba ({len(sol)} bước): {notation.to_str(sol)}")
        else:
            print(CFOPSolver(a.level).solve(cube))
    elif a.cmd == "validate":
        print(validate(a.colors))
    elif a.cmd == "practice":
        if a.stage == "ll":
            print(notation.to_str(practice.last_layer_scramble()))
        elif not a.name:
            print(", ".join(practice.case_names(a.stage)))
        else:
            print(notation.to_str(practice.case_scramble(a.stage, a.name)))
    elif a.cmd == "bench":
        rng = random.Random(0)
        solver = CFOPSolver(a.level)
        counts, t0 = [], time.perf_counter()
        for _ in range(a.n):
            c = Cube.from_scramble(generator.random_moves(30, rng))
            sol = solver.solve(c)
            assert c.applied(sol.all_moves()).is_solved()
            counts.append(sol.move_count)
        dt = (time.perf_counter() - t0) / a.n
        print(f"{a.n} lần giải CFOP {a.level}: trung bình {sum(counts)/len(counts):.1f} bước, "
              f"tối đa {max(counts)}, {dt*1000:.0f} ms/lần")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
