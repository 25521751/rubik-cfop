"""Âm báo inspection (mốc 8 giây và 12 giây theo WCA) — không cần thêm thư viện.

Windows: winsound phát file WAV tạo sẵn (không chặn giao diện). Hệ điều hành khác: tiếng bíp hệ thống.
"""
from __future__ import annotations

import math
import struct
import sys
import tempfile
import wave
from pathlib import Path

_FILES: dict = {}
enabled = True


def _make(name: str, tones) -> Path:
    path = Path(tempfile.gettempdir()) / f"rubik_cfop_{name}.wav"
    if not path.exists():
        rate = 22050
        frames = bytearray()
        for freq, dur, gap in tones:
            n = int(rate * dur)
            for i in range(n):
                env = min(1.0, i / 200, (n - i) / 400)  # tránh tiếng "tách"
                frames += struct.pack("<h", int(12000 * env * math.sin(2 * math.pi * freq * i / rate)))
            frames += b"\x00\x00" * int(rate * gap)
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(bytes(frames))
    return path


def play(kind: str) -> None:
    """kind: '8s' (một tiếng), '12s' (hai tiếng cao), 'start' (tiếng ngắn)."""
    if not enabled:
        return
    tones = {"8s": [(880, 0.15, 0)], "12s": [(1175, 0.12, 0.08), (1175, 0.12, 0)],
             "start": [(660, 0.06, 0)]}[kind]
    if sys.platform == "win32":
        try:
            import winsound
            if kind not in _FILES:
                _FILES[kind] = str(_make(kind, tones))
            winsound.PlaySound(_FILES[kind], winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            return
        except Exception:
            pass
    try:
        from PySide6.QtWidgets import QApplication
        QApplication.beep()
    except Exception:
        pass


class InspectionAlarm:
    """Gọi check(giây đã inspection) định kỳ; tự phát đúng một lần ở mỗi mốc."""

    def __init__(self):
        self.reset()

    def reset(self) -> None:
        self.done = set()

    def check(self, elapsed: float) -> None:
        for mark, kind in ((8.0, "8s"), (12.0, "12s")):
            if elapsed >= mark and mark not in self.done:
                self.done.add(mark)
                if elapsed < mark + 1.0:
                    play(kind)
