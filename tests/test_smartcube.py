import os

import pytest

pytest.importorskip("cryptography")
from rubik_cfop.core.cube import Cube  # noqa: E402
from rubik_cfop.core.cubie import to_cubie  # noqa: E402
from rubik_cfop.smartcube import gan  # noqa: E402

MAC = "AB:12:CD:34:EF:56"


def bits_to_bytes(bits: str, n: int) -> bytes:
    bits = bits.ljust(n * 8, "0")
    return bytes(int(bits[i:i + 8], 2) for i in range(0, n * 8, 8))


def gen2_facelets_msg(cube: Cube, serial: int) -> bytes:
    letters = Cube(cube.colors.translate(str.maketrans("WRGYOB", "URFDLB")))
    cs = to_cubie(letters)
    b = f"{0x4:04b}{serial:08b}"
    b += "".join(f"{cs.cp[i]:03b}" for i in range(7)) + "".join(f"{cs.co[i]:02b}" for i in range(7))
    b += "".join(f"{cs.ep[i]:04b}" for i in range(11)) + "".join(f"{cs.eo[i]:01b}" for i in range(11))
    return bits_to_bytes(b, 20)


def gen2_move_msg(serial: int, face: int, prime: int) -> bytes:
    return bits_to_bytes(f"{0x2:04b}{serial:08b}{face:04b}{prime:01b}", 20)


def test_encrypt_roundtrip():
    enc = gan.Encrypter(*gan.KEYS["gan"], gan.mac_to_salt(MAC))
    msg = bytes(range(20))
    assert enc.encrypt(msg) != msg
    assert enc.decrypt(enc.encrypt(msg)) == msg


def test_gen2_parse_facelets_then_moves():
    enc = gan.Encrypter(*gan.KEYS["gan"], gan.mac_to_salt(MAC))
    drv = gan.Gen2()
    state = Cube.from_scramble("R U F' D2 L")
    # trước khi nhận trạng thái: bỏ qua bước xoay (giống thư viện gốc)
    assert drv.parse(enc.decrypt(enc.encrypt(gen2_move_msg(1, 1, 0)))) == []
    ev = drv.parse(enc.decrypt(enc.encrypt(gen2_facelets_msg(state, 5))))
    assert ev[0].kind == "facelets"
    assert gan.facelets_to_colors(ev[0].facelets) == state.colors
    ev = drv.parse(enc.decrypt(enc.encrypt(gen2_move_msg(6, 1, 1))))
    assert [e.move for e in ev] == ["R'"]


def test_mac_from_manufacturer_data():
    payload = bytes([0x00, 0x00, 0x00, 0x56, 0xEF, 0x34, 0xCD, 0x12, 0xAB])
    assert gan.mac_from_manufacturer_data({0x0101: payload}) == MAC


def test_play_tab_with_simulated_cube(tmp_path):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from rubik_cfop.smartcube.link import SimulatedLink
    from rubik_cfop.timer.storage import Storage
    from rubik_cfop.timer.timer import State
    from rubik_cfop.ui import settings, sound
    from rubik_cfop.ui.play_tab import PlayTab
    settings.use_memory_store()
    sound.enabled = False
    link = SimulatedLink()
    tab = PlayTab(Storage(tmp_path / "s.db"), link=link)
    tab.cube.ms_per_turn = 0
    link.connect_device("x", "00:00:00:00:00:01", "GAN-Sim")
    tab.session.new_scramble(scramble="R U2 F'")
    tab._smart_prepare()
    assert tab.smart_queue == ["R", "U", "U", "F'"]
    link.turn("R"); link.turn("L")          # xoay nhầm L → phải xoay L' lại
    assert tab.smart_queue[0] == "L'"
    for m in ("L'", "U", "U", "F'"):
        link.turn(m)
    assert tab.session.timer.state == State.INSPECTING
    for m in ("F", "U", "U", "R'"):
        link.turn(m)
    assert tab.session.cube.is_solved()
    assert len(tab.storage.solves("Khối ảo")) == 1
    app.processEvents()
