from rubik_cfop.core.cube import Cube
from rubik_cfop.core.validate import validate


def codes(colors):
    return [i.code for i in validate(colors).issues]


def swap(s, i, j):
    s = list(s); s[i], s[j] = s[j], s[i]; return "".join(s)


def test_solved_and_scrambled_are_valid():
    assert validate(Cube()).ok
    assert validate(Cube.from_scramble("R U F' D2 L B' R2 U' F L2 D B")).ok


def test_wrong_length():
    assert codes("W" * 53) == ["length"]


def test_color_count():
    s = Cube().colors
    s = "R" + s[1:]  # một ô trắng thành đỏ
    res = validate(s)
    assert {i.code for i in res.issues} == {"color_count"}
    assert any("trắng" in i.message for i in res.issues)


def test_impossible_corner_and_edge():
    s = Cube().colors
    # đổi màu ô góc U (0) với ô góc D (27): góc trắng–cam–xanh dương thành vàng–cam–xanh dương ...
    bad = swap(s, 0, 27)
    c = codes(bad)
    assert "corner" in c
    bad = swap(s, 46, 28)  # cạnh UB thành trắng–vàng (không tồn tại)
    assert "edge" in codes(bad)


def test_twisted_corner():
    s = Cube().colors
    # xoắn góc URF: (8, 9, 20) quay vòng màu
    t = list(s); t[8], t[9], t[20] = s[20], s[8], s[9]
    assert codes("".join(t)) == ["twist"]


def test_flipped_edge():
    s = Cube().colors
    assert codes(swap(s, 5, 10)) == ["flip"]  # lật cạnh UR


def test_swapped_pieces_parity():
    c = Cube()
    s = c.colors
    # đổi chỗ hai cạnh UR và UF (cả 2 ô)
    t = swap(swap(s, 5, 7), 10, 19)
    assert codes(t) == ["parity"]


def test_mirrored_corner_message():
    s = Cube().colors
    t = swap(s, 9, 20)  # đảo thứ tự 2 màu bên của góc URF
    res = validate(t)
    assert res.issues[0].code == "corner"
    assert set(res.issues[0].facelets) == {8, 9, 20}


def test_duplicate_piece():
    s = list(Cube().colors)
    # biến cạnh UL (3,37: W,O) thành bản sao của UF (W,G) và UF... => trùng + đếm màu sai
    s[37] = "G"
    assert "color_count" in codes("".join(s))
