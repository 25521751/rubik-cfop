import itertools
import random

import pytest

from rubik_cfop.core import notation
from rubik_cfop.core.cube import Cube, compose, move_perm, without_rotations
from rubik_cfop.core.cubie import (CORNER_FACELETS, EDGE_FACELETS, CubieState, to_cubie)
from rubik_cfop.core.rings import INDEX, RINGS, STICKERS, rings_of
from rubik_cfop.scramble.generator import random_moves


# ---------- mô hình 9 vòng ----------
def test_nine_rings_twelve_points_each():
    assert len(RINGS) == 9
    assert all(len(r.order) == 12 for r in RINGS.values())


def test_every_sticker_is_intersection_of_exactly_two_rings_from_different_axes():
    for i in range(54):
        rs = rings_of(i)
        assert len(rs) == 2 and rs[0].axis != rs[1].axis


def test_two_rings_of_different_axes_meet_in_exactly_two_points():
    for r1, r2 in itertools.combinations(RINGS.values(), 2):
        common = set(r1.order) & set(r2.order)
        assert len(common) == (0 if r1.axis == r2.axis else 2)


def _rotate(v, axis, q):
    v = list(v)
    i, j = (axis + 1) % 3, (axis + 2) % 3
    for _ in range(q % 4):
        v[i], v[j] = -v[j], v[i]
    return tuple(v)


@pytest.mark.parametrize("move", list(notation.MOVE_DEFS))
def test_ring_generated_moves_match_3d_rotation(move):
    axis, layers, q = notation.MOVE_DEFS[move]
    expected = list(range(54))
    for src, (p, n) in enumerate(STICKERS):
        if p[axis] in layers:
            expected[INDEX[(_rotate(p, axis, q), _rotate(n, axis, q))]] = src
    assert move_perm(move) == tuple(expected)


def test_layer_move_is_ring_shift_by_three():
    for name in "RLUDFBMES":
        axis, (layer,), _ = notation.MOVE_DEFS[name]
        ring = RINGS[(axis, layer)].order
        perm = move_perm(name)
        dest = {s: d for d, s in enumerate(perm)}
        shifts = {(ring.index(dest[s]) - k) % 12 for k, s in enumerate(ring)}
        assert shifts in ({3}, {9})


@pytest.mark.parametrize("move", list(notation.MOVE_DEFS))
def test_four_quarter_turns_is_identity(move):
    assert Cube().apply([move] * 4).is_solved()
    assert Cube().apply([move] * 4) == Cube()


def test_sexy_move_order_6():
    assert Cube().apply("R U R' U'" * 6) == Cube()


def test_known_identities():
    eq = lambda a, b: compose(notation.parse(a)) == compose(notation.parse(b))
    assert eq("M", "R L' x'")
    assert eq("r", "L x")
    assert eq("x", "R M' L'")
    assert eq("y", "U E' D'")
    assert eq("z", "F S B'")


def test_without_rotations_gives_same_pieces():
    rng = random.Random(1)
    alphabet = list(notation.MOVE_DEFS)
    for _ in range(50):
        seq = [rng.choice(alphabet) + rng.choice(["", "'", "2"]) for _ in range(15)]
        a = Cube().apply(seq)
        b = Cube().apply(without_rotations(seq))
        assert all(m[0] in "URFDLB" for m in without_rotations(seq))
        # a có thể đang cầm lệch hướng: xoay cả khối cho tâm về chuẩn rồi so
        rots = [p + " " + q for p in ("", "x", "x2", "x'", "z", "z'") for q in ("", "y", "y2", "y'")]
        a2 = next(a.applied(r) for r in rots if a.applied(r).face("U")[4] == b.face("U")[4]
                  and a.applied(r).face("F")[4] == b.face("F")[4])
        assert a2 == b


# ---------- ký hiệu ----------
def test_parse_variants():
    assert notation.parse("R U R’ U2 Rw' (r2) [M] x2'") == ["R", "U", "R'", "U2", "r'", "r2", "M", "x2"]
    assert notation.parse("R3 U4") == ["R'"]
    with pytest.raises(ValueError):
        notation.parse("R Q")


def test_invert_and_simplify():
    seq = notation.parse("R U2 F' x")
    assert notation.invert(seq) == ["x'", "F", "U2", "R'"]
    assert notation.simplify(notation.parse("R R U U' F2 F2 L")) == ["R2", "L"]


# ---------- cubie ----------
def test_facelet_tables_match_geometry():
    for fs in CORNER_FACELETS:
        assert len({STICKERS[i][0] for i in fs}) == 1
    for fs in EDGE_FACELETS:
        assert len({STICKERS[i][0] for i in fs}) == 1


def test_cubie_roundtrip_and_invariants():
    rng = random.Random(7)
    for _ in range(100):
        c = Cube.from_scramble(random_moves(30, rng))
        cs = to_cubie(c)
        assert sum(cs.co) % 3 == 0 and sum(cs.eo) % 2 == 0
        assert cs.to_cube() == c


def test_kociemba_agrees_with_our_conventions():
    kociemba = pytest.importorskip("kociemba")
    from rubik_cfop.solver import kociemba_adapter
    rng = random.Random(3)
    for _ in range(20):
        c = Cube.from_scramble(random_moves(25, rng))
        assert c.applied(kociemba_adapter.solve(c)).is_solved()


def test_deduce_never_wrong():
    from rubik_cfop.core.cube import CENTERS
    from rubik_cfop.core.deduce import fill_unknowns
    rng = random.Random(4)
    for _ in range(200):
        full = Cube.from_scramble(random_moves(25, rng)).colors
        s = list(full)
        idx = [i for i in range(54) if i not in CENTERS]
        rng.shuffle(idx)
        for i in idx[: rng.randint(1, 25)]:
            s[i] = "?"
        out, filled = fill_unknowns("".join(s))
        assert all(out[i] == full[i] for i in filled)


def test_mirror_moves_roundtrip():
    from rubik_cfop.core.cube import mirror_cube, mirror_moves
    rng = random.Random(2)
    alphabet = list(notation.MOVE_DEFS)
    for axis in (0, 1, 2):
        for _ in range(30):
            seq = [rng.choice(alphabet) + rng.choice(["", "'", "2"]) for _ in range(10)]
            assert mirror_cube(Cube(), axis).apply(mirror_moves(seq, axis)) == \
                mirror_cube(Cube.from_scramble(seq), axis)
