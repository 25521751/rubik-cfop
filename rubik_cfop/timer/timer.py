"""Đồng hồ bấm giờ kiểu WCA (không phụ thuộc giao diện — giao diện chỉ gọi press/release/tick).

Khối thật (phím Space):
    IDLE --nhấn+thả--> INSPECTING (15 s) --giữ ≥ hold_s--> READY --thả--> RUNNING --nhấn--> STOPPED
    (tắt inspection: IDLE --giữ--> READY --thả--> RUNNING)
Khối ảo:
    start_virtual() → INSPECTING; bước xoay đầu tiên → RUNNING; khối được giải → STOPPED.

Phạt inspection: bắt đầu sau 15 s → +2; sau 17 s → DNF.
"""
from __future__ import annotations

import time
from enum import Enum
from typing import Callable, List, Optional

from .stats import Solve


class State(Enum):
    IDLE = "idle"
    INSPECTING = "inspecting"
    HOLDING = "holding"      # đang giữ phím, chưa đủ lâu
    READY = "ready"          # số chuyển xanh: thả ra để bắt đầu
    RUNNING = "running"
    STOPPED = "stopped"


class Timer:
    def __init__(self, inspection: bool = True, inspection_s: float = 15.0, hold_s: float = 0.3,
                 clock: Callable[[], float] = time.perf_counter):
        self.inspection = inspection
        self.inspection_s = inspection_s
        self.hold_s = hold_s
        self.clock = clock
        self.state = State.IDLE
        self.scramble = ""
        self._insp_start = 0.0
        self._hold_start = 0.0
        self._run_start = 0.0
        self._penalty: Optional[str] = None
        self._prev_state = State.IDLE
        self.last: Optional[Solve] = None
        self.on_finish: List[Callable[[Solve], None]] = []

    # ---------------- thông tin hiển thị ----------------
    def elapsed_ms(self) -> int:
        if self.state == State.RUNNING:
            return round((self.clock() - self._run_start) * 1000)
        if self.state == State.STOPPED and self.last:
            return self.last.time_ms
        return 0

    def inspection_elapsed(self) -> float:
        if self.state in (State.INSPECTING, State.HOLDING, State.READY) and self._insp_start:
            return self.clock() - self._insp_start
        return 0.0

    def inspection_display(self) -> str:
        """'15', '8', ..., '+2', 'DNF' — giá trị hiển thị khi đang inspection."""
        t = self.inspection_elapsed()
        if t > self.inspection_s + 2:
            return "DNF"
        if t > self.inspection_s:
            return "+2"
        return str(max(0, int(self.inspection_s - t + 0.999)))

    def inspection_warning(self) -> Optional[str]:
        """'8s' / '12s' khi tới mốc cảnh báo (WCA: giám khảo hô 8 và 12 giây)."""
        t = self.inspection_elapsed()
        if 12 <= t < 12.5:
            return "12s"
        if 8 <= t < 8.5:
            return "8s"
        return None

    # ---------------- phím Space (khối thật) ----------------
    def press(self) -> None:
        now = self.clock()
        if self.state == State.RUNNING:
            self._finish(now)
        elif self.state == State.IDLE and not self.inspection:
            self._prev_state = State.IDLE
            self.state, self._hold_start = State.HOLDING, now
        elif self.state == State.INSPECTING:
            self._prev_state = State.INSPECTING
            self.state, self._hold_start = State.HOLDING, now

    def release(self) -> None:
        now = self.clock()
        if self.state == State.IDLE and self.inspection:
            self.state, self._insp_start = State.INSPECTING, now
        elif self.state == State.HOLDING:
            self.tick()
            if self.state != State.READY:
                self.state = self._prev_state  # thả sớm: quay lại
        if self.state == State.READY:
            self._start_running(now)
        elif self.state == State.STOPPED:
            self.state = State.IDLE

    def tick(self) -> None:
        """Gọi định kỳ (vd. mỗi 10 ms) để cập nhật HOLDING → READY."""
        if self.state == State.HOLDING and self.clock() - self._hold_start >= self.hold_s:
            self.state = State.READY

    # ---------------- khối ảo ----------------
    def start_virtual(self, scramble: str = "") -> None:
        self.scramble = scramble
        self.state = State.INSPECTING if self.inspection else State.READY
        self._insp_start = self.clock()

    def on_move(self) -> None:
        if self.state in (State.INSPECTING, State.READY):
            self._start_running(self.clock())

    def on_solved(self) -> None:
        if self.state == State.RUNNING:
            self._finish(self.clock())

    # ---------------- nội bộ ----------------
    def _start_running(self, now: float) -> None:
        self._penalty = None
        if self.inspection and self._insp_start:
            used = now - self._insp_start
            if used > self.inspection_s + 2:
                self._penalty = "DNF"
            elif used > self.inspection_s:
                self._penalty = "+2"
        self.state, self._run_start = State.RUNNING, now

    def _finish(self, now: float) -> None:
        ms = round((now - self._run_start) * 1000)
        self.last = Solve(ms, self._penalty, self.scramble)
        self.state = State.STOPPED
        self._insp_start = 0.0
        for cb in self.on_finish:
            cb(self.last)

    def reset(self) -> None:
        self.state = State.IDLE
        self._insp_start = 0.0
