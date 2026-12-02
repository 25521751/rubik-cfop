"""Kết quả giải và thống kê theo luật WCA.

* Penalty: None (OK), "+2", "DNF".
* average_of(n): bỏ ceil(5%) lần tốt nhất và tệ nhất mỗi bên (ao5, ao12: bỏ 1; ao100: bỏ 5),
  lấy trung bình phần còn lại. Nếu số DNF > số lần bị bỏ phía tệ → kết quả DNF.
* mean_of(n): trung bình không bỏ lần nào (mo3); có DNF → DNF.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Sequence

DNF = math.inf


@dataclass
class Solve:
    time_ms: int                       # thời gian đo được (chưa cộng phạt)
    penalty: Optional[str] = None      # None | "+2" | "DNF"
    scramble: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    note: str = ""
    moves: str = ""                    # chuỗi bước (khi giải trên khối ảo) để xem lại
    move_times: str = ""               # thời điểm (ms) của từng bước, cách nhau dấu cách
    id: Optional[int] = None

    @property
    def result_ms(self) -> float:
        """Thời gian tính điểm: +2 cộng 2000 ms, DNF = vô cực."""
        if self.penalty == "DNF":
            return DNF
        return self.time_ms + (2000 if self.penalty == "+2" else 0)


def fmt(ms: float) -> str:
    """12345 → '12.34', 75310 → '1:15.31', DNF → 'DNF'. Làm tròn xuống tới 1/100 giây như WCA."""
    if ms == DNF or ms is None:
        return "DNF"
    cs = int(ms // 10)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{m}:{s:02d}.{cs:02d}" if m else f"{s}.{cs:02d}"


def _results(solves: Sequence[Solve]) -> List[float]:
    return [s.result_ms for s in solves]


def best(solves: Sequence[Solve]) -> Optional[float]:
    r = _results(solves)
    return min(r) if r else None


def worst(solves: Sequence[Solve]) -> Optional[float]:
    r = _results(solves)
    return max(r) if r else None


def mean_of(solves: Sequence[Solve]) -> Optional[float]:
    r = _results(solves)
    if not r:
        return None
    return DNF if DNF in r else sum(r) / len(r)


def average_of(solves: Sequence[Solve]) -> Optional[float]:
    """Trung bình WCA của toàn bộ danh sách (thường truyền 5, 12, 100 lần gần nhất)."""
    n = len(solves)
    if n < 3:
        return None
    trim = math.ceil(n * 0.05)
    r = sorted(_results(solves))
    mid = r[trim: n - trim]
    if DNF in mid:
        return DNF
    return sum(mid) / len(mid)


def current_average(solves: Sequence[Solve], n: int) -> Optional[float]:
    """aoN của n lần gần nhất (None nếu chưa đủ)."""
    return average_of(solves[-n:]) if len(solves) >= n else None


def best_average(solves: Sequence[Solve], n: int) -> Optional[float]:
    """aoN tốt nhất trong cả phiên."""
    if len(solves) < n:
        return None
    return min(average_of(solves[i:i + n]) for i in range(len(solves) - n + 1))


def summary(solves: Sequence[Solve]) -> dict:
    return {
        "count": len(solves),
        "best": best(solves),
        "worst": worst(solves),
        "mean": mean_of([s for s in solves if s.penalty != "DNF"]),
        "ao5": current_average(solves, 5),
        "ao12": current_average(solves, 12),
        "ao100": current_average(solves, 100),
        "best_ao5": best_average(solves, 5),
        "best_ao12": best_average(solves, 12),
    }
