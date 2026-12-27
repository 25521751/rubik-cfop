"""Khối Rubik 3D vẽ bằng QPainter (không cần OpenGL → chạy ổn trên mọi máy, đóng gói nhẹ).

* Kéo chuột trên một ô màu → xoay lớp đó (phát tín hiệu userMove).
* Kéo chuột ở vùng trống → xoay góc nhìn.
* play(moves) → hoạt hình từng bước, rồi cập nhật trạng thái.
"""
from __future__ import annotations

import math
from collections import deque
from typing import Deque, Iterable, List, Optional, Sequence, Set, Tuple

from PySide6.QtCore import QPointF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF, QRadialGradient
from PySide6.QtWidgets import QWidget

from ..core import notation
from ..core.cube import Cube
from ..core.rings import INDEX
from . import theme

Vec = Tuple[float, float, float]
_DIRS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def _rot_axis(v: Vec, axis: int, ang: float) -> Vec:
    if not ang:
        return v
    i, j = (axis + 1) % 3, (axis + 2) % 3
    c, s = math.cos(ang), math.sin(ang)
    out = list(v)
    out[i] = c * v[i] - s * v[j]
    out[j] = s * v[i] + c * v[j]
    return tuple(out)  # type: ignore[return-value]


def _face_quad(center: Vec, n: Tuple[int, int, int], half: float) -> List[Vec]:
    a = next(k for k in range(3) if n[k])
    b, c = (a + 1) % 3, (a + 2) % 3
    pts = []
    for sb, sc in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p = list(center)
        p[b] += sb * half
        p[c] += sc * half
        pts.append(tuple(p))
    return pts  # type: ignore[return-value]


def _rounded(pts: List[QPointF], k: float) -> QPainterPath:
    """Đa giác bo góc: cắt mỗi góc một đoạn bằng k lần cạnh rồi nối bằng đường cong."""
    path = QPainterPath()
    n = len(pts)
    for i, c in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        p1, p2 = c + (a - c) * k, c + (b - c) * k
        if i == 0:
            path.moveTo(p1)
        else:
            path.lineTo(p1)
        path.quadTo(c, p2)
    path.closeSubpath()
    return path


def move_for_drag(axis: int, layer: int, ccw: bool) -> Optional[str]:
    """Tên bước xoay một lớp theo trục/lớp/chiều (ccw = ngược kim đồng hồ nhìn từ đầu dương trục)."""
    for base, (a, layers, q0) in notation.MOVE_DEFS.items():
        if a == axis and layers == (layer,):
            want = 1 if ccw else 3
            return base if want == q0 else base + "'"
    return None


class Cube3DWidget(QWidget):
    userMove = Signal(str)      # người dùng kéo chuột để xoay một lớp
    moveApplied = Signal(str)   # một bước hoạt hình vừa xong
    idle = Signal()             # hết hàng đợi hoạt hình

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cube = Cube()
        self.yaw, self.pitch = -35.0, 28.0
        self.ms_per_turn = 160
        self.highlight: Set[int] = set()
        self.interactive = True
        self._queue: Deque[str] = deque()
        self._anim: Optional[dict] = None
        self._timer = QTimer(self)
        self._timer.setInterval(15)
        self._timer.timeout.connect(self._step_anim)
        self._hit: List[Tuple[QPolygonF, int]] = []
        self._press = None
        self.setMinimumSize(300, 300)
        self.setMouseTracking(False)

    # ---------------- API ----------------
    def set_cube(self, cube: Cube) -> None:
        self._queue.clear()
        self._anim = None
        self._timer.stop()
        self.cube = cube.copy()
        self.update()

    def set_highlight(self, idx: Iterable[int]) -> None:
        self.highlight = set(idx)
        self.update()

    def play(self, moves: Sequence[str] | str, instant: bool = False) -> None:
        if isinstance(moves, str):
            moves = notation.parse(moves)
        if instant:
            self.finish()
            for m in moves:
                self.cube.apply([m])
                self.moveApplied.emit(m)
            self.update()
            self.idle.emit()
            return
        self._queue.extend(moves)
        if self._anim is None:
            self._next()

    def busy(self) -> bool:
        return self._anim is not None or bool(self._queue)

    def finish(self) -> None:
        """Kết thúc ngay mọi hoạt hình đang chờ."""
        pending = ([self._anim["move"]] if self._anim else []) + list(self._queue)
        self._anim = None
        self._queue.clear()
        self._timer.stop()
        for m in pending:
            self.cube.apply([m])
            self.moveApplied.emit(m)
        self.update()

    def reset_view(self) -> None:
        self.set_view(-35.0, 28.0)

    def set_view(self, yaw: float, pitch: float, animate: bool = True) -> None:
        """Đổi góc nhìn (mượt) — vd. nhìn từ dưới lên khi hướng dẫn cross."""
        if not animate:
            self.yaw, self.pitch = yaw, pitch
            self.update()
            return
        self._view_from = (self.yaw, self.pitch)
        self._view_to = (yaw, pitch)
        self._view_t = 0.0
        if not hasattr(self, "_view_timer"):
            self._view_timer = QTimer(self)
            self._view_timer.setInterval(15)
            self._view_timer.timeout.connect(self._view_step)
        self._view_timer.start()

    def _view_step(self) -> None:
        self._view_t = min(1.0, self._view_t + 15 / 350)
        e = self._view_t * self._view_t * (3 - 2 * self._view_t)
        (y0, p0), (y1, p1) = self._view_from, self._view_to
        self.yaw, self.pitch = y0 + (y1 - y0) * e, p0 + (p1 - p0) * e
        self.update()
        if self._view_t >= 1.0:
            self._view_timer.stop()

    # ---------------- hoạt hình ----------------
    def _next(self) -> None:
        if not self._queue:
            self._anim = None
            self._timer.stop()
            self.idle.emit()
            return
        m = self._queue.popleft()
        base, cnt = notation.split(m)
        axis, layers, q = notation.MOVE_DEFS[base]
        quarters = (q * cnt) % 4
        angle = {1: 90, 2: 180, 3: -90}[quarters]
        dur = self.ms_per_turn * (1.5 if quarters == 2 else 1.0)
        if dur <= 0:
            self.cube.apply([m])
            self.moveApplied.emit(m)
            self.update()
            self._next()
            return
        self._anim = {"move": m, "axis": axis, "layers": layers, "angle": angle, "t": 0.0, "dur": dur}
        self._timer.start()

    def _step_anim(self) -> None:
        a = self._anim
        if a is None:
            self._timer.stop()
            return
        a["t"] += self._timer.interval()
        if a["t"] >= a["dur"]:
            self.cube.apply([a["move"]])
            self._anim = None
            self.update()
            self.moveApplied.emit(a["move"])
            self._next()
            return
        self.update()

    def _current_rotation(self):
        a = self._anim
        if not a:
            return None
        x = min(1.0, a["t"] / a["dur"])
        ease = x * x * (3 - 2 * x)
        return a["axis"], a["layers"], math.radians(a["angle"] * ease)

    # ---------------- vẽ ----------------
    def _view(self, v: Vec) -> Vec:
        x, y, z = v
        cy, sy = math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw))
        x, z = cy * x + sy * z, -sy * x + cy * z
        cp, sp = math.cos(math.radians(self.pitch)), math.sin(math.radians(self.pitch))
        y, z = cp * y - sp * z, sp * y + cp * z
        return x, y, z

    def _project(self, v: Vec) -> QPointF:
        x, y, z = v
        size = min(self.width(), self.height()) / 6.2
        persp = 9.0 / (9.0 - z)
        return QPointF(self.width() / 2 + x * size * persp, self.height() / 2 - y * size * persp)

    def paintEvent(self, _e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cx, base = self.width() / 2, self.height() / 2 + min(self.width(), self.height()) * 0.40
        rad = min(self.width(), self.height()) * 0.40
        p.save()                                    # bóng đổ mềm dưới khối
        p.translate(cx, base)
        p.scale(1.0, 0.22)
        g = QRadialGradient(0, 0, rad)
        g.setColorAt(0.0, QColor(0, 0, 0, 120))
        g.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(g)
        p.drawEllipse(QPointF(0, 0), rad, rad)
        p.restore()
        rot = self._current_rotation()
        faces = []  # (độ sâu, đa giác, màu, chỉ số ô)
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    pos = (x, y, z)
                    moving = rot is not None and pos[rot[0]] in rot[1]
                    for n in _DIRS:
                        nb = (x + n[0], y + n[1], z + n[2])
                        outer = not all(-1 <= k <= 1 for k in nb)
                        if not outer:
                            nb_moving = rot is not None and nb[rot[0]] in rot[1]
                            if nb_moving == moving:
                                continue  # mặt trong bị che
                        center = (x + n[0] * 0.5, y + n[1] * 0.5, z + n[2] * 0.5)
                        nrm: Vec = n  # type: ignore[assignment]
                        body = _face_quad(center, n, 0.5)
                        sticker = None
                        if outer:
                            sc = (x + n[0] * 0.502, y + n[1] * 0.502, z + n[2] * 0.502)
                            sticker = (_face_quad(sc, n, 0.42), INDEX[(pos, n)])
                        if moving:
                            ax, _, ang = rot
                            body = [_rot_axis(q, ax, ang) for q in body]
                            nrm = _rot_axis(nrm, ax, ang)
                            center = _rot_axis(center, ax, ang)
                            if sticker:
                                sticker = ([_rot_axis(q, ax, ang) for q in sticker[0]], sticker[1])
                        vn = self._view(nrm)
                        if vn[2] <= 0.02:
                            continue
                        depth = self._view(center)[2]
                        slab = pos[rot[0]] if rot is not None else 0
                        faces.append((depth, body, sticker, slab, vn))
        # Khi đang xoay một lớp: vẽ theo từng "lát" (lớp) từ xa đến gần, trong mỗi lát vẽ theo độ sâu.
        # Tránh lỗi mặt của lớp đang xoay bị vẽ đè sai lên lớp đứng yên.
        slab_depth = {}
        if rot is not None:
            ax, layers, ang = rot
            for L in (-1, 0, 1):
                ctr = [0.0, 0.0, 0.0]
                ctr[ax] = float(L)
                if L in layers:
                    ctr = list(_rot_axis(tuple(ctr), ax, ang))
                slab_depth[L] = self._view(tuple(ctr))[2]
        faces.sort(key=lambda f: (slab_depth.get(f[3], 0.0), f[0]))
        self._hit = []
        pen_body = QPen(theme.BODY, 1)
        letters = theme.SETTINGS["letters"]
        for depth, body, sticker, _slab, vn in faces:
            poly = QPolygonF([self._project(self._view(q)) for q in body])
            p.setPen(pen_body)
            p.setBrush(theme.BODY)
            p.drawPolygon(poly)
            if sticker:
                pts, idx = sticker
                sp = QPolygonF([self._project(self._view(q)) for q in pts])
                col = theme.STICKER.get(self.cube[idx], theme.STICKER["?"])
                if idx in self.highlight:
                    p.setPen(QPen(theme.HIGHLIGHT, 3.5))
                else:
                    p.setPen(Qt.NoPen)
                # sáng từ trên–trái: mỗi mặt lệch sắc độ rất nhẹ để thấy khối mà không sai màu
                light = max(0.0, 0.62 * vn[1] - 0.28 * vn[0] + 0.55 * vn[2])
                p.setBrush(col.darker(int(122 - 22 * min(1.0, light * 1.15))))
                p.drawPath(_rounded([self._project(self._view(q)) for q in pts], 0.16))
                self._hit.append((sp, idx))
                if letters:
                    br = sp.boundingRect()
                    ch = self.cube[idx]
                    p.setPen(QPen(Qt.black if ch in "WYO" else Qt.white))
                    f = p.font()
                    f.setPixelSize(max(8, int(min(br.width(), br.height()) * 0.45)))
                    f.setBold(True)
                    p.setFont(f)
                    p.drawText(br, Qt.AlignCenter, ch)
        p.end()

    # ---------------- chuột ----------------
    def _sticker_at(self, pt: QPointF) -> Optional[int]:
        for poly, idx in reversed(self._hit):
            if poly.containsPoint(pt, Qt.OddEvenFill):
                return idx
        return None

    def mousePressEvent(self, e) -> None:
        pt = e.position()
        idx = self._sticker_at(pt) if self.interactive else None
        self._press = {"pos": pt, "last": pt, "idx": idx, "done": False}

    def mouseMoveEvent(self, e) -> None:
        if not self._press:
            return
        pt = e.position()
        st = self._press
        if st["idx"] is None or e.buttons() & Qt.RightButton:
            d = pt - st["last"]
            self.yaw += d.x() * 0.5
            self.pitch = max(-85.0, min(85.0, self.pitch + d.y() * 0.5))
            st["last"] = pt
            self.update()
            return
        if st["done"]:
            return
        drag = pt - st["pos"]
        if math.hypot(drag.x(), drag.y()) < 14:
            return
        st["done"] = True
        mv = self._drag_to_move(st["idx"], drag.x(), drag.y())
        if mv:
            self.userMove.emit(mv)

    def mouseReleaseEvent(self, _e) -> None:
        self._press = None

    def mouseDoubleClickEvent(self, _e) -> None:
        self.reset_view()

    def _drag_to_move(self, idx: int, dx: float, dy: float) -> Optional[str]:
        from ..core.rings import STICKERS
        pos, n = STICKERS[idx]
        c = tuple(pos[k] + n[k] * 0.5 for k in range(3))
        na = next(k for k in range(3) if n[k])
        best = None
        length = math.hypot(dx, dy)
        for axis in range(3):
            if axis == na:
                continue
            e = [0, 0, 0]
            e[axis] = 1
            vel = (e[1] * c[2] - e[2] * c[1], e[2] * c[0] - e[0] * c[2], e[0] * c[1] - e[1] * c[0])
            p0 = self._project(self._view(c))
            p1 = self._project(self._view(tuple(c[k] + 0.3 * vel[k] for k in range(3))))
            sx, sy = p1.x() - p0.x(), p1.y() - p0.y()
            norm = math.hypot(sx, sy) or 1
            dot = (sx * dx + sy * dy) / (norm * length)
            if best is None or abs(dot) > abs(best[0]):
                best = (dot, axis)
        if best is None or abs(best[0]) < 0.25:
            return None
        dot, axis = best
        return move_for_drag(axis, pos[axis], dot > 0)
