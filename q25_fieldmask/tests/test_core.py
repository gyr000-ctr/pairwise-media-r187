import math
import time

import pytest

import q25_fieldmask as pkg


import struct

FMT = {"u8": (">B", 1), "u16": (">H", 2), "u32": (">I", 4), "i32": (">i", 4), "f64": (">d", 8)}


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


def blob(sync, mask, values):
    bits = sync.bits()
    types = sync.types()
    nb = (len(bits) + 7) // 8
    out = bytearray((mask >> (8 * i)) & 0xFF for i in range(nb))
    k = 0
    for f in sorted(bits, key=lambda n: bits[n]):
        if mask >> bits[f] & 1:
            out += struct.pack(FMT[types[f]][0], values[k])
            k += 1
    return bytes(out)


def flen(sync, mask):
    bits = sync.bits()
    types = sync.types()
    nb = (len(bits) + 7) // 8
    return nb + sum(FMT[types[f]][1] for f in bits if mask >> bits[f] & 1)


def warm(sync, client, n):
    for _ in range(n):
        sync.delta(client, A, B)
    sync.ack(client, n)
    return sync


def length_ok(sync, pairs):
    for p, q in pairs:
        d = sync.delta("c", p, q)
        if d is None:
            return False
        if not (len(sync.pack(d)) == sync.packed_len(d[1]) == flen(sync, d[1])):
            return False
    return True


def rt(sync, prev, cur):
    d = sync.delta("c", prev, cur)
    if d is None:
        return False
    mask, vals = sync.unpack(sync.pack(d))
    snap = sync.apply((d[0], prev), (d[0], mask, vals))
    return snap == (d[0] + 1, cur)


FS = [("hp", "u8"), ("mp", "u16"), ("pos", "i32"), ("team", "u8")]
KINDS = ["u8", "u16", "u32", "i32", "f64"]
WIDE = [("f%d" % i, KINDS[i % 5]) for i in range(16)]
A = {"hp": 10, "mp": 300, "pos": -5, "team": 3}
B = {"hp": 12, "mp": 300, "pos": -5, "team": 3}
C = {"hp": 12, "mp": 300, "pos": -7, "team": 4}
PAIRS = [(A, dict(A)), (A, B), (A, dict(A, mp=301)), (A, dict(A, pos=0)),
         (A, dict(A, team=9)), (A, C), (B, C), (A, {"hp": 1, "mp": 2, "pos": 3, "team": 4})]
WA = {"f%d" % i: 1 for i in range(16)}
WB = {"f%d" % i: (2.5 if KINDS[i % 5] == "f64" else 2) for i in range(16)}


CASES = [
    ("无变化零长位流", lambda: (lambda s: (lambda d: d == (0, 0, []) and type(s.pack(d)) is bytes and s.pack(d) == b"\x00" and s.packed_len(0) == 1 and s.unpack(b"\x00") == (0, []))(s.delta("a", A, dict(A))))(pkg.SnapshotSync(FS))),
    ("位序与逐字节打包", lambda: (lambda s: s.bits() == {"hp": 0, "mp": 1, "pos": 2, "team": 3} and s.types() == {"hp": "u8", "mp": "u16", "pos": "i32", "team": "u8"} and s.delta("a", A, B) == (0, 1, [12]) and s.delta("a", A, dict(A, pos=-7)) == (0, 4, [-7]) and s.delta("a", A, dict(A, mp=301)) == (0, 2, [301]) and (lambda d: d[1] == 13 and d[2] == [12, -7, 4] and s.pack(d) == blob(s, 13, [12, -7, 4]) and s.pack(d)[:1] == b"\r" and len(s.pack(d)) == 7 and s.packed_len(13) == 7)(s.delta("a", A, C)))(pkg.SnapshotSync(FS))),
    ("打包长度等于解析式", lambda: (lambda s: length_ok(s, PAIRS) and all(s.packed_len(m) == flen(s, m) for m in (0, 1, 2, 4, 8, 9, 13, 15)))(pkg.SnapshotSync(FS, 99))),
    ("解包逐位还原", lambda: (lambda s: all(s.unpack(s.pack(d)) == (d[1], d[2]) for d in [s.delta("c", p, q) for p, q in PAIRS]))(pkg.SnapshotSync(FS, 99))),
    ("十六字段全变位流", lambda: (lambda s: (lambda d: d[1] == (1 << 16) - 1 and len(d[2]) == 16 and s.pack(d) == blob(s, d[1], d[2]) and len(s.pack(d)) == s.packed_len(d[1]) and s.unpack(s.pack(d)) == (d[1], d[2]))(s.delta("w", WA, WB)))(pkg.SnapshotSync(WIDE, 99))),
    ("多客户端基线独立", lambda: (lambda s: (lambda a: (lambda b: a[0] == 0 and b[0] == 3 and a[1] == b[1] == 13 and a[2] == b[2] and s.lag("a") == 1 and s.lag("b") == 1)(s.delta("b", A, C)))(s.delta("a", A, C)))(warm(pkg.SnapshotSync(FS), "b", 3))),
    ("确认推进基线", lambda: (lambda s: (lambda d1: (lambda d2: (lambda d3: d1[0] == 0 and d2[0] == 0 and d3[0] == 0 and s.lag("k") == 3 and s.ack("k", 2) == 2 and s.lag("k") == 1 and s.delta("k", A, B)[0] == 2 and s.lag("k") == 2)(s.delta("k", A, B)))(s.delta("k", A, B)))(s.delta("k", A, B)))(pkg.SnapshotSync(FS, 4))),
    ("落后超窗返回全量重发", lambda: (lambda s: (lambda ds: all(d is not None for d in ds) and s.lag("w") == 2 and s.delta("w", A, B) is None and s.delta("w", A, B) is None and s.lag("w") == 2 and s.ack("w", 1) == 1 and s.delta("w", A, B) is not None)([s.delta("w", A, B), s.delta("w", A, B)]))(pkg.SnapshotSync(FS, 2))),
    ("确认序号非法", lambda: raises(ValueError, "确认序号", lambda: pkg.SnapshotSync(FS).ack("k", 1)) and raises(TypeError, "确认序号类型", lambda: pkg.SnapshotSync(FS).ack("k", "1")) and raises(TypeError, "客户端类型", lambda: pkg.SnapshotSync(FS).ack(1, 0)) and (lambda s: s.delta("k", A, B) is not None and s.ack("k", 1) == 1 and raises(ValueError, "确认序号", lambda: s.ack("k", 0)) and raises(ValueError, "确认序号", lambda: s.ack("k", 5)))(pkg.SnapshotSync(FS))),
    ("位流闭环写回", lambda: (lambda s: all(rt(s, p, q) for p, q in PAIRS))(pkg.SnapshotSync(FS, 99))),
    ("跨基线同长同字节", lambda: (lambda s: (lambda a: (lambda b: a[0] == 0 and b[0] == 4 and a[2] == b[2] and s.pack(a) == s.pack(b) and len(s.pack(a)) == len(s.pack(b)) and s.unpack(s.pack(b)) == (13, [12, -7, 4]))(s.delta("q", A, C)))(s.delta("p", A, C)))(warm(pkg.SnapshotSync(FS, 8), "q", 4))),
    ("基线不符抛 StaleBaseline", lambda: issubclass(pkg.StaleBaseline, ValueError) and raises(pkg.StaleBaseline, "基线不匹配", lambda: pkg.SnapshotSync(FS).apply((5, A), (4, 1, [12]))) and raises(pkg.StaleBaseline, "基线不匹配", lambda: pkg.SnapshotSync(FS).apply((0, A), (9, 0, []))) and pkg.SnapshotSync(FS).apply((2, A), (2, 0, [])) == (3, dict(A))),
    ("字段表与缺字段非法", lambda: raises(ValueError, "字段缺失", lambda: pkg.SnapshotSync(FS).delta("k", {}, A)) and raises(ValueError, "字段缺失", lambda: pkg.SnapshotSync(FS).delta("k", A, {"hp": 1})) and raises(ValueError, "字段缺失", lambda: pkg.SnapshotSync(FS).apply((0, {"hp": 1}), (0, 0, []))) and raises(ValueError, "字段表", lambda: pkg.SnapshotSync([])) and raises(TypeError, "字段表类型", lambda: pkg.SnapshotSync("hp")) and raises(ValueError, "字段名", lambda: pkg.SnapshotSync([("hp", "u8"), ("hp", "u8")])) and raises(TypeError, "字段名类型", lambda: pkg.SnapshotSync([(1, "u8")])) and raises(ValueError, "字段类型", lambda: pkg.SnapshotSync([("hp", "u64")])) and raises(ValueError, "窗口", lambda: pkg.SnapshotSync(FS, 0))),
    ("取值与掩码值表非法", lambda: raises(TypeError, "取值类型", lambda: pkg.SnapshotSync(FS).delta("k", A, dict(A, hp=True))) and raises(ValueError, "取值越界", lambda: pkg.SnapshotSync(FS).delta("k", A, dict(A, hp=256))) and raises(ValueError, "取值越界", lambda: pkg.SnapshotSync(FS).delta("k", A, dict(A, mp=-1))) and raises(TypeError, "取值类型", lambda: pkg.SnapshotSync(FS).delta("k", A, dict(A, pos=1.0))) and raises(ValueError, "掩码", lambda: pkg.SnapshotSync(FS).apply((0, A), (0, 16, []))) and raises(TypeError, "掩码类型", lambda: pkg.SnapshotSync(FS).pack((0, "1", []))) and raises(ValueError, "值列表", lambda: pkg.SnapshotSync(FS).pack((0, 13, [12, -7]))) and raises(TypeError, "值列表类型", lambda: pkg.SnapshotSync(FS).pack((0, 1, "x"))) and raises(TypeError, "增量类型", lambda: pkg.SnapshotSync(FS).pack(5)) and raises(ValueError, "增量", lambda: pkg.SnapshotSync(FS).pack((0, 1))) and raises(TypeError, "数据类型", lambda: pkg.SnapshotSync(FS).unpack("x")) and raises(ValueError, "数据长度", lambda: pkg.SnapshotSync(FS).unpack(b"\x01")) and raises(ValueError, "掩码", lambda: pkg.SnapshotSync(FS).unpack(b"\x10"))),
    ("万次闭环性能", lambda: (lambda s: bench(lambda: s.unpack(s.pack(s.delta("z", WA, WB))), 10000) < 0.4)(pkg.SnapshotSync(WIDE, 100000))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
