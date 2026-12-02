"""Phiên tự giải trên khối ảo: scramble → inspection → xoay → tự dừng khi giải xong.

Giao diện chỉ cần: gọi new_scramble(), gửi từng bước xoay vào move(), đọc timer/cube để vẽ.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from ..core import notation
from ..core.cube import Cube
from ..scramble import generator
from ..solver.cfop.solver import CFOPSolver, Step
from ..timer.stats import Solve
from ..timer.timer import State, Timer


@dataclass
class Replay:
    scramble: List[str]
    moves: List[str]
    time_ms: int
    times: List[int] = field(default_factory=list)

    @property
    def tps(self) -> float:
        n = notation.count_moves(self.moves)
        return n / (self.time_ms / 1000) if self.time_ms else 0.0

    def frames(self):
        """Lần lượt các trạng thái khối khi xem lại."""
        c = Cube.from_scramble(self.scramble)
        yield c.copy()
        for m in self.moves:
            c.apply([m])
            yield c.copy()


@dataclass
class VirtualSession:
    timer: Timer = field(default_factory=Timer)
    cube: Cube = field(default_factory=Cube)
    scramble: List[str] = field(default_factory=list)
    history: List[str] = field(default_factory=list)
    times: List[int] = field(default_factory=list)   # thời điểm (ms, tính từ lúc bắt đầu giờ) của từng bước
    used_hint: bool = False
    practice: bool = False  # chế độ luyện: cho phép hoàn tác, không tính giờ

    def new_scramble(self, kind: str = "state", scramble: Optional[str] = None) -> List[str]:
        self.scramble = notation.parse(scramble) if scramble else generator.generate(kind)
        self.cube = Cube.from_scramble(self.scramble)
        self.history, self.times, self.used_hint = [], [], False
        if not self.practice:
            self.timer.start_virtual(notation.to_str(self.scramble))
        return self.scramble

    def move(self, m: str) -> Optional[Solve]:
        """Áp một bước. Trả về Solve khi vừa giải xong (đã tính giờ)."""
        for mv in notation.parse(m):
            if mv[0] not in notation.ROTATIONS:  # xoay cả khối (x y z) không bắt đầu tính giờ
                self.timer.on_move()
            self.cube.apply([mv])
            self.history.append(mv)
            self.times.append(self.timer.elapsed_ms() if self.timer.state == State.RUNNING else 0)
        if self.cube.is_solved() and self.timer.state == State.RUNNING:
            self.timer.on_solved()
            s = self.timer.last
            s.moves = notation.to_str(self.history)
            s.move_times = " ".join(map(str, self.times))
            if self.used_hint:
                s.note = "dùng gợi ý"
            return s
        return None

    def undo(self) -> bool:
        if not self.practice or not self.history:
            return False
        last = self.history.pop()
        if self.times:
            self.times.pop()
        self.cube.apply(notation.invert([last]))
        return True

    def hint(self, level: str = "2-look") -> Optional[Step]:
        """Bước CFOP tiếp theo từ trạng thái hiện tại (đánh dấu lần giải là 'dùng gợi ý')."""
        if self.cube.is_solved():
            return None
        self.used_hint = True
        steps = CFOPSolver(level).solve(self.cube).steps
        return next((s for s in steps if s.moves), steps[0])

    def replay(self) -> Optional[Replay]:
        if self.timer.last is None:
            return None
        return Replay(self.scramble, list(self.history), self.timer.last.time_ms, list(self.times))
