"""Chế độ "Giải nhanh": thuật toán Two-Phase của Kociemba (khoảng 20 bước, vài mili-giây).

Lời giải ngắn nhưng KHÔNG theo quy tắc để học — chỉ để xem / kiểm chứng / tạo scramble.
"""
from __future__ import annotations

from typing import List

from ..core import notation
from ..core.cube import Cube


_OK: bool | None = None


def available() -> bool:
    """Có dùng được kociemba không (thử giải một lần, nhớ kết quả)."""
    global _OK
    if _OK is None:
        try:
            import kociemba
            kociemba.solve("DRLUUBFBRBLURRLRUBLRDDFDLFUFUFFDBRDUBRUFLLFDDBFLUBLRBD")
            _OK = True
        except Exception:
            _OK = False
    return _OK


def solve(cube: Cube) -> List[str]:
    import kociemba
    if cube.is_solved():
        return []
    letter = {cube.center(f): f for f in "URFDLB"}
    return notation.parse(kociemba.solve("".join(letter[c] for c in cube.colors)))
