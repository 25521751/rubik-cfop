"""Lưu phiên luyện tập và kết quả giải vào SQLite (một file .db, không cần cài gì thêm)."""
from __future__ import annotations

import csv
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .stats import Solve, fmt

_SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS solves (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    time_ms INTEGER NOT NULL,
    penalty TEXT,
    scramble TEXT NOT NULL DEFAULT '',
    moves TEXT NOT NULL DEFAULT '',
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_solves_session ON solves(session_id, id);
CREATE TABLE IF NOT EXISTS trainer (
    case_set TEXT NOT NULL,
    name TEXT NOT NULL,
    box INTEGER NOT NULL DEFAULT 0,      -- mức thuộc 0..5 (hộp Leitner)
    right_count INTEGER NOT NULL DEFAULT 0,
    wrong_count INTEGER NOT NULL DEFAULT 0,
    best_ms INTEGER,
    last_seen TEXT,
    PRIMARY KEY (case_set, name)
);
"""


class Storage:
    def __init__(self, path: str | Path = ":memory:"):
        self.db = sqlite3.connect(str(path))
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(_SCHEMA)
        cols = {r[1] for r in self.db.execute("PRAGMA table_info(solves)")}
        if "move_times" not in cols:  # nâng cấp file dữ liệu của bản cũ
            self.db.execute("ALTER TABLE solves ADD COLUMN move_times TEXT NOT NULL DEFAULT ''")
            self.db.commit()

    def close(self) -> None:
        self.db.close()

    # ---- phiên ----
    def session(self, name: str) -> int:
        """Lấy id phiên theo tên, tạo mới nếu chưa có."""
        row = self.db.execute("SELECT id FROM sessions WHERE name = ?", (name,)).fetchone()
        if row:
            return row[0]
        cur = self.db.execute("INSERT INTO sessions(name, created_at) VALUES (?, ?)",
                              (name, datetime.now().isoformat()))
        self.db.commit()
        return cur.lastrowid

    def sessions(self) -> List[str]:
        return [r[0] for r in self.db.execute("SELECT name FROM sessions ORDER BY id")]

    def delete_session(self, name: str) -> None:
        self.db.execute("DELETE FROM sessions WHERE name = ?", (name,))
        self.db.commit()

    # ---- lần giải ----
    def add(self, session: str, s: Solve) -> int:
        sid = self.session(session)
        cur = self.db.execute(
            "INSERT INTO solves(session_id, time_ms, penalty, scramble, moves, note, created_at, move_times) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (sid, s.time_ms, s.penalty, s.scramble, s.moves, s.note, s.created_at.isoformat(), s.move_times))
        self.db.commit()
        s.id = cur.lastrowid
        return s.id

    def set_penalty(self, solve_id: int, penalty: Optional[str]) -> None:
        self.db.execute("UPDATE solves SET penalty = ? WHERE id = ?", (penalty, solve_id))
        self.db.commit()

    def set_note(self, solve_id: int, note: str) -> None:
        self.db.execute("UPDATE solves SET note = ? WHERE id = ?", (note, solve_id))
        self.db.commit()

    def delete(self, solve_id: int) -> None:
        self.db.execute("DELETE FROM solves WHERE id = ?", (solve_id,))
        self.db.commit()

    def solves(self, session: str) -> List[Solve]:
        sid = self.session(session)
        rows = self.db.execute(
            "SELECT id, time_ms, penalty, scramble, moves, note, created_at, move_times FROM solves "
            "WHERE session_id = ? ORDER BY id", (sid,))
        return [Solve(time_ms=r[1], penalty=r[2], scramble=r[3], moves=r[4], note=r[5],
                      created_at=datetime.fromisoformat(r[6]), id=r[0], move_times=r[7] or "") for r in rows]

    def export_csv(self, session: str, path: str | Path) -> None:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["#", "Thời gian", "Phạt", "Kết quả", "Scramble", "Ghi chú", "Ngày"])
            for i, s in enumerate(self.solves(session), 1):
                w.writerow([i, fmt(s.time_ms), s.penalty or "", fmt(s.result_ms), s.scramble,
                            s.note, s.created_at.strftime("%Y-%m-%d %H:%M:%S")])

    # ---- luyện công thức (OLL/PLL trainer) ----
    def trainer_progress(self, case_set: str) -> dict:
        rows = self.db.execute(
            "SELECT name, box, right_count, wrong_count, best_ms, last_seen FROM trainer WHERE case_set = ?",
            (case_set,))
        return {r[0]: {"box": r[1], "right": r[2], "wrong": r[3], "best_ms": r[4], "last_seen": r[5]}
                for r in rows}

    def trainer_record(self, case_set: str, name: str, correct: bool, time_ms: int | None = None) -> dict:
        cur = self.trainer_progress(case_set).get(name, {"box": 0, "right": 0, "wrong": 0, "best_ms": None})
        box = min(5, cur["box"] + 1) if correct else 0
        best = cur["best_ms"]
        if correct and time_ms and (best is None or time_ms < best):
            best = time_ms
        self.db.execute(
            "INSERT INTO trainer(case_set, name, box, right_count, wrong_count, best_ms, last_seen) "
            "VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(case_set, name) DO UPDATE SET box=excluded.box, "
            "right_count=excluded.right_count, wrong_count=excluded.wrong_count, best_ms=excluded.best_ms, "
            "last_seen=excluded.last_seen",
            (case_set, name, box, cur["right"] + correct, cur["wrong"] + (not correct), best,
             datetime.now().isoformat()))
        self.db.commit()
        return self.trainer_progress(case_set)[name]

    def trainer_reset(self, case_set: str) -> None:
        self.db.execute("DELETE FROM trainer WHERE case_set = ?", (case_set,))
        self.db.commit()
