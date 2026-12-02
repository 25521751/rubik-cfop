"""Giao thức khối Rubik thông minh GAN (Gen2 / Gen3 / Gen4) và MoYu AI 2023.

Chuyển thể sang Python từ thư viện gan-web-bluetooth của Andy Fedotov (giấy phép MIT):
https://github.com/afedotov/gan-web-bluetooth — phần mã hóa, mã lệnh và cách đọc gói tin.

Phần này không phụ thuộc Bluetooth: chỉ mã hóa / giải mã và phân tích gói tin, nên kiểm thử được.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence

GEN2_SERVICE = "6e400001-b5a3-f393-e0a9-e50e24dc4179"
GEN2_COMMAND = "28be4a4a-cd67-11e9-a32f-2a2ae2dbcce4"
GEN2_STATE = "28be4cb6-cd67-11e9-a32f-2a2ae2dbcce4"
GEN3_SERVICE = "8653000a-43e6-47b7-9cb0-5fc21d4ae340"
GEN3_COMMAND = "8653000c-43e6-47b7-9cb0-5fc21d4ae340"
GEN3_STATE = "8653000b-43e6-47b7-9cb0-5fc21d4ae340"
GEN4_SERVICE = "00000010-0000-fff7-fff6-fff5fff4fff0"
GEN4_COMMAND = "0000fff5-0000-1000-8000-00805f9b34fb"
GEN4_STATE = "0000fff6-0000-1000-8000-00805f9b34fb"

KEYS = {
    "gan": (bytes([0x01, 0x02, 0x42, 0x28, 0x31, 0x91, 0x16, 0x07, 0x20, 0x05, 0x18, 0x54, 0x42, 0x11, 0x12, 0x53]),
            bytes([0x11, 0x03, 0x32, 0x28, 0x21, 0x01, 0x76, 0x27, 0x20, 0x95, 0x78, 0x14, 0x32, 0x12, 0x02, 0x43])),
    "moyu_ai2023": (bytes([0x05, 0x12, 0x02, 0x45, 0x02, 0x01, 0x29, 0x56, 0x12, 0x78, 0x12, 0x76, 0x81, 0x01, 0x08, 0x03]),
                    bytes([0x01, 0x44, 0x28, 0x06, 0x86, 0x21, 0x22, 0x28, 0x51, 0x05, 0x08, 0x31, 0x82, 0x02, 0x21, 0x06])),
}

FACES = "URFDLB"


def mac_to_salt(mac: str) -> bytes:
    """Muối mã hóa = 6 byte MAC theo thứ tự ngược."""
    parts = [int(x, 16) for x in mac.replace("-", ":").split(":") if x]
    if len(parts) != 6:
        raise ValueError("Địa chỉ MAC phải có dạng AB:CD:EF:12:34:56")
    return bytes(reversed(parts))


def mac_from_manufacturer_data(data: dict) -> Optional[str]:
    """Đọc MAC từ dữ liệu quảng bá (Manufacturer Specific Data) của khối GAN."""
    for cic, payload in data.items():
        if (cic & 0xFF) == 0x01 and len(payload) >= 6:
            d = bytes(payload[:9])
            return ":".join(f"{d[len(d) - i]:02X}" for i in range(1, 7))
    return None


class Encrypter:
    """AES-128-CBC trên khối 16 byte đầu và 16 byte cuối gói tin, khóa/IV được "muối" bằng MAC."""

    def __init__(self, key: bytes, iv: bytes, salt: bytes):
        k, v = bytearray(key), bytearray(iv)
        for i in range(6):
            k[i] = (key[i] + salt[i]) % 0xFF
            v[i] = (iv[i] + salt[i]) % 0xFF
        self.key, self.iv = bytes(k), bytes(v)

    def _chunk(self, buf: bytearray, off: int, encrypt: bool) -> None:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        c = Cipher(algorithms.AES(self.key), modes.CBC(self.iv))
        op = c.encryptor() if encrypt else c.decryptor()
        buf[off:off + 16] = op.update(bytes(buf[off:off + 16])) + op.finalize()

    def encrypt(self, data: bytes) -> bytes:
        if len(data) < 16:
            raise ValueError("Gói tin phải dài ít nhất 16 byte")
        b = bytearray(data)
        self._chunk(b, 0, True)
        if len(b) > 16:
            self._chunk(b, len(b) - 16, True)
        return bytes(b)

    def decrypt(self, data: bytes) -> bytes:
        if len(data) < 16:
            raise ValueError("Gói tin phải dài ít nhất 16 byte")
        b = bytearray(data)
        if len(b) > 16:
            self._chunk(b, len(b) - 16, False)
        self._chunk(b, 0, False)
        return bytes(b)


class Bits:
    def __init__(self, msg: bytes):
        self.bits = "".join(f"{b:08b}" for b in msg)

    def get(self, start: int, length: int, little: bool = False) -> int:
        if length <= 8:
            return int(self.bits[start:start + length] or "0", 2)
        n = length // 8
        bs = bytes(int(self.bits[start + 8 * i: start + 8 * i + 8], 2) for i in range(n))
        return int.from_bytes(bs, "little" if little else "big")


@dataclass
class Event:
    kind: str                 # "move" | "facelets" | "battery" | "disconnect"
    move: str = ""
    serial: int = 0
    facelets: str = ""        # chuỗi kiểu Kociemba (U R F D L B)
    battery: int = 0


def _facelets(b: Bits, cp_off: int, co_off: int, ep_off: int, eo_off: int) -> str:
    from ..core.cubie import CubieState
    from ..core.cube import Cube
    cp = [b.get(cp_off + i * 3, 3) for i in range(7)]
    co = [b.get(co_off + i * 2, 2) for i in range(7)]
    cp.append(28 - sum(cp))
    co.append((3 - sum(co) % 3) % 3)
    ep = [b.get(ep_off + i * 4, 4) for i in range(11)]
    eo = [b.get(eo_off + i, 1) for i in range(11)]
    ep.append(66 - sum(ep))
    eo.append((2 - sum(eo) % 2) % 2)
    ref = Cube("".join(f * 9 for f in FACES))
    return CubieState(cp, co, ep, eo).to_cube(ref).colors


_FACE_BITS = [2, 32, 8, 1, 16, 4]


class Gen2:
    service, command_uuid, state_uuid, msg_len = GEN2_SERVICE, GEN2_COMMAND, GEN2_STATE, 20

    def __init__(self):
        self.last_serial = -1

    def cmd_facelets(self) -> bytes:
        return bytes([0x04]) + bytes(19)

    def cmd_battery(self) -> bytes:
        return bytes([0x09]) + bytes(19)

    def parse(self, msg: bytes) -> List[Event]:
        b = Bits(msg)
        t = b.get(0, 4)
        out: List[Event] = []
        if t == 0x02 and self.last_serial != -1:
            serial = b.get(4, 8)
            diff = min((serial - self.last_serial) & 0xFF, 7)
            self.last_serial = serial
            for i in range(diff - 1, -1, -1):
                face = b.get(12 + 5 * i, 4)
                direction = b.get(16 + 5 * i, 1)
                if 0 <= face < 6:
                    out.append(Event("move", FACES[face] + ("'" if direction else ""), (serial - i) & 0xFF))
        elif t == 0x04:
            serial = b.get(4, 8)
            if self.last_serial == -1:
                self.last_serial = serial
            out.append(Event("facelets", serial=serial, facelets=_facelets(b, 12, 33, 47, 91)))
        elif t == 0x09:
            out.append(Event("battery", battery=min(b.get(8, 8), 100)))
        elif t == 0x0D:
            out.append(Event("disconnect"))
        return out


class Gen3:
    service, command_uuid, state_uuid, msg_len = GEN3_SERVICE, GEN3_COMMAND, GEN3_STATE, 16

    def __init__(self):
        self.last_serial = -1

    def cmd_facelets(self) -> bytes:
        return bytes([0x68, 0x01]) + bytes(14)

    def cmd_battery(self) -> bytes:
        return bytes([0x68, 0x07]) + bytes(14)

    def parse(self, msg: bytes) -> List[Event]:
        b = Bits(msg)
        if b.get(0, 8) != 0x55 or b.get(16, 8) == 0:
            return []
        t = b.get(8, 8)
        if t == 0x01 and self.last_serial != -1:
            serial = b.get(56, 16, True)
            direction = b.get(72, 2)
            fb = b.get(74, 6)
            self.last_serial = serial & 0xFF
            if fb in _FACE_BITS:
                return [Event("move", FACES[_FACE_BITS.index(fb)] + ("'" if direction else ""), serial)]
        elif t == 0x02:
            serial = b.get(24, 16, True)
            if self.last_serial == -1:
                self.last_serial = serial & 0xFF
            return [Event("facelets", serial=serial, facelets=_facelets(b, 40, 61, 77, 121))]
        elif t == 0x10:
            return [Event("battery", battery=min(b.get(24, 8), 100))]
        elif t == 0x11:
            return [Event("disconnect")]
        return []


class Gen4:
    service, command_uuid, state_uuid, msg_len = GEN4_SERVICE, GEN4_COMMAND, GEN4_STATE, 20

    def __init__(self):
        self.last_serial = -1

    def cmd_facelets(self) -> bytes:
        return bytes([0xDD, 0x04, 0x00, 0xED, 0x00, 0x00]) + bytes(14)

    def cmd_battery(self) -> bytes:
        return bytes([0xDD, 0x04, 0x00, 0xEF, 0x00, 0x00]) + bytes(14)

    def parse(self, msg: bytes) -> List[Event]:
        b = Bits(msg)
        t = b.get(0, 8)
        if t == 0x01 and self.last_serial != -1:
            serial = b.get(48, 16, True)
            direction = b.get(64, 2)
            fb = b.get(66, 6)
            self.last_serial = serial & 0xFF
            if fb in _FACE_BITS:
                return [Event("move", FACES[_FACE_BITS.index(fb)] + ("'" if direction else ""), serial)]
        elif t == 0xED:
            serial = b.get(16, 16, True)
            if self.last_serial == -1:
                self.last_serial = serial & 0xFF
            return [Event("facelets", serial=serial, facelets=_facelets(b, 32, 53, 69, 113))]
        elif t == 0xEF:
            n = b.get(8, 8)
            return [Event("battery", battery=min(b.get(8 + n * 8, 8), 100))]
        elif t == 0xEA:
            return [Event("disconnect")]
        return []


def driver_for_service(uuid: str):
    uuid = uuid.lower()
    return {GEN2_SERVICE: Gen2, GEN3_SERVICE: Gen3, GEN4_SERVICE: Gen4}.get(uuid)


def key_for_name(name: str) -> tuple:
    return KEYS["moyu_ai2023"] if (name or "").startswith("AiCube") else KEYS["gan"]


def facelets_to_colors(facelets: str) -> str:
    """Chuỗi URFDLB → màu theo bảng màu chuẩn của GAN (trắng trên, xanh lá trước)."""
    return facelets.translate(str.maketrans("URFDLB", "WRGYOB"))
