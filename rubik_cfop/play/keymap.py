"""Ánh xạ phím → bước xoay cho khối ảo (giao diện đọc bảng này)."""

# Kiểu đơn giản: chữ cái = mặt, Shift = ngược chiều
SIMPLE = {
    "r": "R", "R": "R'", "l": "L", "L": "L'", "u": "U", "U": "U'",
    "d": "D", "D": "D'", "f": "F", "F": "F'", "b": "B", "B": "B'",
    "m": "M", "M": "M'", "e": "E", "E": "E'", "s": "S", "S": "S'",
    "x": "x", "X": "x'", "y": "y", "Y": "y'", "z": "z", "Z": "z'",
}

# Kiểu csTimer / qqTimer (hai tay trên bàn phím) — quen thuộc với speedcuber
CSTIMER = {
    "i": "R", "k": "R'", "d": "L", "e": "L'", "j": "U", "f": "U'",
    "s": "D", "l": "D'", "h": "F", "g": "F'", "w": "B", "o": "B'",
    "u": "r", "m": "r'", "v": "l", "r": "l'", "5": "M", "6": "M",
    "x": "M'", ".": "M'", "t": "x", "y": "x", "b": "x'", "n": "x'",
    ";": "y", "a": "y'", "p": "z", "q": "z'",
}

LAYOUTS = {"simple": SIMPLE, "cstimer": CSTIMER}
