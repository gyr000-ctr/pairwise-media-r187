import math
import time

import pytest

import q25_fieldmask as pkg


def raises(fn, exc):
    try:
        fn()
    except exc:
        return True
    except Exception:
        return False
    return False


def bench(fn, reps):
    fn()
    t0 = time.perf_counter()
    for _ in range(reps):
        fn()
    return time.perf_counter() - t0


FS = ["hp", "mp", "pos"]
A = {"hp": 10, "mp": 5, "pos": (1, 2)}
B = {"hp": 12, "mp": 5, "pos": (1, 3)}
WIDE = ["f%d" % i for i in range(16)]
WA = {"f%d" % i: i for i in range(16)}
WA.update({"x%d" % i: i for i in range(984)})
WB = dict(WA)
WB["f7"] = -1


CASES = [
    ("无变化三元一致", lambda: (lambda fm: fm.compare(A, dict(A)) == 0 and fm.changed(A, dict(A)) == [] and fm.apply(A, dict(A), 0) == A)(pkg.FieldMap(FS))),
    ("单字段变化精确位", lambda: (lambda fm: fm.compare(A, B) == 5 and fm.changed(A, B) == ["hp", "pos"] and fm.apply(A, B, 5) == B)(pkg.FieldMap(FS))),
    ("掩码与列表严格互逆", lambda: (lambda fm: fm.changed(A, B) == [f for i, f in enumerate(FS) if fm.compare(A, B) >> i & 1] and fm.compare(A, B) == sum(1 << i for i, f in enumerate(FS) if f in fm.changed(A, B)))(pkg.FieldMap(FS))),
    ("写回等于新状态", lambda: (lambda fm: fm.apply(A, B, 7) == B and fm.apply(A, B, fm.compare(A, B)) == B and fm.apply(A, B, 0) == A)(pkg.FieldMap(FS))),
    ("未置位保持旧值", lambda: (lambda fm: fm.apply(A, B, 1) == {"hp": 12, "mp": 5, "pos": (1, 2)} and fm.apply(A, B, 4) == {"hp": 10, "mp": 5, "pos": (1, 3)})(pkg.FieldMap(FS))),
    ("位序字典等于字段表顺序", lambda: (lambda fm: fm.bits() == {"hp": 0, "mp": 1, "pos": 2})(pkg.FieldMap(FS)) and pkg.FieldMap(["b", "a"]).compare({"b": 0, "a": 0}, {"b": 0, "a": 1}) == 2 and pkg.FieldMap(["a", "b"]).compare({"b": 0, "a": 0}, {"b": 0, "a": 1}) == 1),
    ("字段缺失算变化", lambda: (lambda fm: fm.compare({"hp": 1}, {"hp": 1}) == 6 and fm.changed({"hp": 1}, {"hp": 1}) == ["mp", "pos"] and fm.compare({"hp": 1, "mp": 2, "pos": (0, 0)}, {"hp": 1, "pos": (0, 0)}) == 2)(pkg.FieldMap(FS))),
    ("类型变化逐位相等", lambda: (lambda fm: fm.compare({"hp": 1}, {"hp": True}) == 1 and type(fm.apply({"hp": 1}, {"hp": True}, 1)["hp"]) is bool)(pkg.FieldMap(["hp"]))),
    ("比较次数恰好等于字段数", lambda: (lambda a: (lambda b: a.compare(A, B) == 5 and a.compared() == 3 and b.compare(WA, WB) == 128 and b.compared() == 16)(pkg.FieldMap(WIDE)))(pkg.FieldMap(FS))),
    ("掩码上界与空状态", lambda: (lambda fm: fm.compare({}, {}) == 7 and fm.compare(A, dict(A)) == 0 and pkg.FieldMap(["a", "b", "c", "d"]).compare({}, {}) == 15)(pkg.FieldMap(FS))),
    ("万次比较不超过 400 ms", lambda: (lambda fm: bench(lambda: fm.compare(WA, WB), 10000) < 0.4)(pkg.FieldMap(WIDE))),
    ("类型错报 TypeError", lambda: raises(lambda: pkg.FieldMap("hp"), TypeError) and raises(lambda: pkg.FieldMap([1]), TypeError) and raises(lambda: pkg.FieldMap([""]), TypeError) and raises(lambda: pkg.FieldMap(FS).compare([], B), TypeError) and raises(lambda: pkg.FieldMap(FS).apply(A, (), 1), TypeError) and raises(lambda: pkg.FieldMap(FS).apply(A, B, "1"), TypeError)),
    ("取值错报 ValueError", lambda: raises(lambda: pkg.FieldMap([]), ValueError) and raises(lambda: pkg.FieldMap(["hp", "hp"]), ValueError) and raises(lambda: pkg.FieldMap(FS).apply(A, B, 8), ValueError) and raises(lambda: pkg.FieldMap(FS).apply(A, B, -1), ValueError)),
    ("置位字段缺失报 KeyError", lambda: raises(lambda: pkg.FieldMap(["hp", "mp"]).apply({"hp": 1, "mp": 2}, {"hp": 1}, 2), KeyError)),
    ("大字段表逐位精确", lambda: (lambda fm: [fm.compare({}, WA), fm.compare(WA, WA), fm.compare(WA, WB)] == [(1 << 16) - 1, 0, 128] and fm.compared() == 16)(pkg.FieldMap(WIDE))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
