import math
import time

import pytest

import q25_fieldmask as pkg


def raises(exc, prefix, fn):
    try:
        fn()
    except exc as e:
        return str(e).startswith(prefix)
    except Exception:
        return False
    return False


def bench(fn, reps):
    fn()
    t0 = time.perf_counter()
    for _ in range(reps):
        fn()
    return time.perf_counter() - t0


def order_of(sync, mask):
    bits = sync.bits()
    return [f for f in sorted(bits, key=lambda k: bits[k]) if mask >> bits[f] & 1]


def ordered(sync, prev, cur):
    base, mask, vals = sync.delta(0, prev, cur)
    want = order_of(sync, mask)
    return (base == 0 and mask >= 0 and len(vals) == len(want)
            and vals == [cur[f] for f in want]
            and mask == sum(1 << sync.bits()[f] for f in want))


def rt(sync, seq, prev, cur):
    base, mask, vals = sync.delta(seq, prev, cur)
    ok = base == seq and type(mask) is int and type(vals) is list
    ok = ok and len(vals) == bin(mask).count("1")
    snap = sync.apply((seq, prev), (base, mask, vals))
    return ok and snap == (seq + 1, cur)


def chain_sync(sync, frames):
    snap = frames[0]
    for k in range(1, len(frames)):
        d = sync.delta(k - 1, snap[1], frames[k][1])
        snap = sync.apply(snap, d)
        if snap != frames[k]:
            return False
    return True


FS = ["hp", "mp", "pos", "team"]
A = {"hp": 10, "mp": 5, "pos": (1, 2), "team": 3}
B = {"hp": 12, "mp": 5, "pos": (1, 3), "team": 3}
C = {"hp": 12, "mp": 5, "pos": (1, 3), "team": 4}
WIDE = ["f%d" % i for i in range(16)]
WA = {"f%d" % i: i for i in range(16)}
WB = dict(WA)
WB["f7"] = -1
WC = {"f%d" % i: i + 100 for i in range(16)}


CASES = [
    ("无变化掩码为零", lambda: (lambda s: s.delta(0, A, dict(A)) == (0, 0, []) and s.apply((0, A), (0, 0, [])) == (1, dict(A)) and s.delta(9, A, dict(A)) == (9, 0, []))(pkg.SnapshotSync(FS))),
    ("单字段位序与值列表", lambda: (lambda s: s.delta(3, A, B) == (3, 5, [12, (1, 3)]) and s.delta(0, A, dict(A, hp=11)) == (0, 1, [11]) and s.delta(0, A, dict(A, pos=(5, 6))) == (0, 4, [(5, 6)]))(pkg.SnapshotSync(FS))),
    ("多字段按位序打包", lambda: (lambda s: s.delta(0, A, C) == (0, 13, [12, (1, 3), 4]) and s.delta(0, A, {"hp": 10, "mp": 5, "pos": (1, 2), "team": 4}) == (0, 8, [4]) and ordered(s, A, C) and ordered(s, A, B))(pkg.SnapshotSync(FS))),
    ("写回等于新快照", lambda: (lambda s: rt(s, 0, A, B) and rt(s, 7, A, C) and rt(s, 4, B, A))(pkg.SnapshotSync(FS)) and (lambda w: rt(w, 2, WA, WB) and rt(w, 0, WA, WC))(pkg.SnapshotSync(WIDE))),
    ("未置位保持旧值", lambda: (lambda s: s.apply((0, A), (0, 1, [12])) == (1, {"hp": 12, "mp": 5, "pos": (1, 2), "team": 3}) and s.apply((5, A), (5, 4, [(7, 8)]))[1]["pos"] == (7, 8) and s.apply((5, A), (5, 0, []))[0] == 6)(pkg.SnapshotSync(FS))),
    ("基线不匹配报 StaleBaseline", lambda: issubclass(pkg.StaleBaseline, ValueError) and raises(pkg.StaleBaseline, "基线不匹配", lambda: pkg.SnapshotSync(FS).apply((5, A), (4, 1, [12]))) and raises(ValueError, "基线不匹配", lambda: pkg.SnapshotSync(FS).apply((0, A), (9, 0, []))) and pkg.SnapshotSync(FS).apply((2, A), (2, 0, [])) == (3, dict(A))),
    ("逐帧链式同步", lambda: chain_sync(pkg.SnapshotSync(FS), [(0, A), (1, B), (2, C), (3, A)]) and chain_sync(pkg.SnapshotSync(WIDE), [(0, WA), (1, WB), (2, WC)])),
    ("类型变化算变化", lambda: (lambda s: s.delta(0, {"hp": 1}, {"hp": True}) == (0, 1, [True]) and type(s.delta(0, {"hp": 1}, {"hp": True})[2][0]) is bool and s.delta(0, {"hp": 1}, {"hp": 1.0}) == (0, 1, [1.0]))(pkg.SnapshotSync(["hp"]))),
    ("缺字段可区分报错", lambda: raises(ValueError, "字段缺失", lambda: pkg.SnapshotSync(FS).delta(0, {"hp": 1}, A)) and raises(ValueError, "字段缺失", lambda: pkg.SnapshotSync(FS).delta(0, A, {"hp": 1})) and raises(ValueError, "字段缺失", lambda: pkg.SnapshotSync(FS).apply((0, {"hp": 1}), (0, 0, [])))),
    ("字段表决定位序", lambda: (lambda a: (lambda b: a.bits() == {"hp": 0, "mp": 1, "pos": 2, "team": 3} and b.bits() == {"team": 0, "pos": 1, "mp": 2, "hp": 3} and a.delta(0, A, dict(A, team=9)) == (0, 8, [9]) and b.delta(0, A, dict(A, team=9)) == (0, 1, [9]))(pkg.SnapshotSync(["team", "pos", "mp", "hp"])))(pkg.SnapshotSync(FS))),
    ("掩码越界与值列表长度", lambda: raises(ValueError, "掩码", lambda: pkg.SnapshotSync(FS).apply((0, A), (0, 16, []))) and raises(ValueError, "掩码", lambda: pkg.SnapshotSync(FS).apply((0, A), (0, -1, []))) and raises(ValueError, "值列表", lambda: pkg.SnapshotSync(FS).apply((0, A), (0, 5, [12]))) and raises(ValueError, "值列表", lambda: pkg.SnapshotSync(FS).apply((0, A), (0, 0, [1]))) and raises(TypeError, "掩码类型", lambda: pkg.SnapshotSync(FS).apply((0, A), (0, "1", [])))),
    ("增量结构错", lambda: raises(TypeError, "增量类型", lambda: pkg.SnapshotSync(FS).apply((0, A), 5)) and raises(ValueError, "增量", lambda: pkg.SnapshotSync(FS).apply((0, A), (0, 1))) and raises(TypeError, "快照类型", lambda: pkg.SnapshotSync(FS).apply([], (0, 0, []))) and raises(TypeError, "快照类型", lambda: pkg.SnapshotSync(FS).apply((0, A, 1), (0, 0, []))) and raises(TypeError, "值列表类型", lambda: pkg.SnapshotSync(FS).apply((0, A), (0, 1, "x")))),
    ("字段表非法", lambda: raises(TypeError, "字段表类型", lambda: pkg.SnapshotSync("hp")) and raises(ValueError, "字段表", lambda: pkg.SnapshotSync([])) and raises(ValueError, "字段名", lambda: pkg.SnapshotSync(["hp", "hp"])) and raises(TypeError, "字段名类型", lambda: pkg.SnapshotSync([1])) and raises(TypeError, "字段名类型", lambda: pkg.SnapshotSync([""]))),
    ("万次增量与写回性能", lambda: (lambda s: bench(lambda: s.apply((0, WA), s.delta(0, WA, WB)), 10000) < 0.4)(pkg.SnapshotSync(WIDE))),
    ("全字段变化逐位精确", lambda: (lambda s: (lambda d: d[1] == (1 << 16) - 1 and len(d[2]) == 16 and d[2] == [WC[f] for f in WIDE] and s.delta(4, WA, WA) == (4, 0, []) and s.delta(4, WA, WB) == (4, 128, [-1]))(s.delta(4, WA, WC)))(pkg.SnapshotSync(WIDE))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
