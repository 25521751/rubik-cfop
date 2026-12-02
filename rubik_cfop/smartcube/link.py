"""Kết nối khối Rubik thông minh qua Bluetooth LE (thư viện bleak), chạy nền, báo về giao diện bằng tín hiệu Qt.

Cần cài thêm:  pip install bleak cryptography
"""
from __future__ import annotations

import asyncio
import re
import threading
from typing import Optional

from PySide6.QtCore import QObject, Signal

from . import gan

NAME_PREFIXES = ("GAN", "MG", "AiCube")
_MAC_RE = re.compile(r"^[0-9A-Fa-f]{2}([:-][0-9A-Fa-f]{2}){5}$")


def available() -> Optional[str]:
    """None nếu đủ thư viện, ngược lại trả về thông báo cần cài gì."""
    missing = []
    try:
        import bleak  # noqa: F401
    except Exception:
        missing.append("bleak")
    try:
        import cryptography  # noqa: F401
    except Exception:
        missing.append("cryptography")
    return None if not missing else "Cần cài thêm: pip install " + " ".join(missing)


class SmartCubeLink(QObject):
    devicesFound = Signal(list)      # [(tên, địa chỉ, MAC hoặc "")]
    moved = Signal(str)              # một bước xoay, vd. "R'"
    faceletsReceived = Signal(str)   # trạng thái đầy đủ (màu W R G Y O B)
    battery = Signal(int)
    status = Signal(str)
    connectedChanged = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._client = None
        self.connected = False
        self.device_name = ""

    # ---------------- vòng lặp nền ----------------
    def _ensure_loop(self) -> asyncio.AbstractEventLoop:
        if self._loop is None:
            self._loop = asyncio.new_event_loop()
            threading.Thread(target=self._loop.run_forever, daemon=True).start()
        return self._loop

    def _run(self, coro) -> None:
        fut = asyncio.run_coroutine_threadsafe(coro, self._ensure_loop())
        fut.add_done_callback(self._report_error)

    def _report_error(self, fut) -> None:
        exc = fut.exception()
        if exc:
            self.status.emit(f"Lỗi Bluetooth: {exc}")

    # ---------------- API ----------------
    def scan(self, timeout: float = 6.0) -> None:
        self._run(self._scan(timeout))

    def connect_device(self, address: str, mac: str, name: str) -> None:
        self._run(self._connect(address, mac, name))

    def disconnect_device(self) -> None:
        if self._client is not None:
            self._run(self._client.disconnect())

    # ---------------- nội bộ ----------------
    async def _scan(self, timeout: float) -> None:
        from bleak import BleakScanner
        self.status.emit("Đang tìm khối Rubik… (bật khối và để gần máy)")
        found = await BleakScanner.discover(timeout=timeout, return_adv=True)
        out = []
        for addr, (dev, adv) in found.items():
            name = adv.local_name or dev.name or ""
            uuids = [u.lower() for u in (adv.service_uuids or [])]
            if name.startswith(NAME_PREFIXES) or any(gan.driver_for_service(u) for u in uuids):
                mac = gan.mac_from_manufacturer_data(adv.manufacturer_data or {}) or (
                    addr if _MAC_RE.match(addr) else "")
                out.append((name or "(không tên)", addr, mac))
        self.devicesFound.emit(out)
        self.status.emit(f"Tìm thấy {len(out)} khối." if out else
                         "Không thấy khối nào. Hãy xoay khối vài lần để đánh thức rồi tìm lại.")

    async def _connect(self, address: str, mac: str, name: str) -> None:
        from bleak import BleakClient
        if not _MAC_RE.match(mac or ""):
            raise ValueError("Cần địa chỉ MAC của khối (dạng AB:CD:EF:12:34:56) để giải mã dữ liệu.")
        self.status.emit(f"Đang kết nối {name}…")
        client = BleakClient(address, disconnected_callback=lambda _c: self._on_disconnect())
        await client.connect()
        driver_cls = None
        for svc in client.services:
            driver_cls = gan.driver_for_service(svc.uuid)
            if driver_cls:
                break
        if driver_cls is None:
            await client.disconnect()
            raise RuntimeError("Khối này không dùng giao thức GAN Gen2/Gen3/Gen4 — chưa được hỗ trợ.")
        drv = driver_cls()
        enc = gan.Encrypter(*gan.key_for_name(name), gan.mac_to_salt(mac))

        def on_data(_char, data: bytearray) -> None:
            if len(data) < 16:
                return
            try:
                for ev in drv.parse(enc.decrypt(bytes(data))):
                    if ev.kind == "move":
                        self.moved.emit(ev.move)
                    elif ev.kind == "facelets":
                        self.faceletsReceived.emit(gan.facelets_to_colors(ev.facelets))
                    elif ev.kind == "battery":
                        self.battery.emit(ev.battery)
                    elif ev.kind == "disconnect":
                        asyncio.ensure_future(client.disconnect())
            except Exception as ex:  # gói tin lạ: bỏ qua
                self.status.emit(f"Bỏ qua gói tin không đọc được ({ex})")

        await client.start_notify(drv.state_uuid, on_data)
        self._client = client
        self.connected = True
        self.device_name = name
        self.connectedChanged.emit(True)
        self.status.emit(f"Đã kết nối {name} ({driver_cls.__name__}).")
        await client.write_gatt_char(drv.command_uuid, enc.encrypt(drv.cmd_facelets()), response=False)
        await asyncio.sleep(0.3)
        await client.write_gatt_char(drv.command_uuid, enc.encrypt(drv.cmd_battery()), response=False)

    def _on_disconnect(self) -> None:
        self.connected = False
        self._client = None
        self.connectedChanged.emit(False)
        self.status.emit("Khối đã ngắt kết nối.")


class SimulatedLink(SmartCubeLink):
    """Khối giả lập (dùng để kiểm thử / thử giao diện khi không có khối thật)."""

    def scan(self, timeout: float = 0) -> None:
        self.devicesFound.emit([("GAN-Simulator", "00:00:00:00:00:01", "00:00:00:00:00:01")])

    def connect_device(self, address: str, mac: str, name: str) -> None:
        self.connected = True
        self.device_name = name
        self.connectedChanged.emit(True)
        self.faceletsReceived.emit("W" * 9 + "R" * 9 + "G" * 9 + "Y" * 9 + "O" * 9 + "B" * 9)
        self.battery.emit(87)

    def disconnect_device(self) -> None:
        self.connected = False
        self.connectedChanged.emit(False)

    def turn(self, move: str) -> None:
        self.moved.emit(move)
