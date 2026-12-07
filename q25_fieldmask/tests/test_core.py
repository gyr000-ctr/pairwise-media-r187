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


FS = ["hp", "mp", "pos"]
A = {"hp": 10, "mp": 5, "pos": (1, 2)}
B = {"hp": 12, "mp": 5, "pos": (1, 3)}


CASES = [
    ("无变化三元一致", lambda: pkg.mask(A, dict(A), FS) == 0 and pkg.changed(A, dict(A), FS) == [] and pkg.apply(A, dict(A), 0, FS) == A),
    ("单字段变化精确位", lambda: pkg.mask(A, B, FS) == 5 and pkg.changed(A, B, FS) == ["hp", "pos"] and pkg.apply(A, B, 5, FS) == B),
    ("掩码与列表严格互逆", lambda: pkg.changed(A, B, FS) == [f for i, f in enumerate(FS) if pkg.mask(A, B, FS) >> i & 1] and pkg.mask(A, B, FS) == sum(1 << i for i, f in enumerate(FS) if f in pkg.changed(A, B, FS))),
    ("写回等于新状态", lambda: pkg.apply(A, B, pkg.mask(A, B, FS), FS) == B and pkg.apply(A, B, 0, FS) == A),
    ("字段顺序决定位序", lambda: pkg.mask({"b": 0, "a": 0}, {"b": 0, "a": 1}, ["b", "a"]) == 2 and pkg.mask({"b": 0, "a": 0}, {"b": 0, "a": 1}, ["a", "b"]) == 1),
    ("字段缺失算变化", lambda: pkg.mask({"hp": 1}, {"hp": 1}, ["hp", "mp"]) == 2 and pkg.changed({"hp": 1}, {"hp": 1}, ["hp", "mp"]) == ["mp"] and pkg.mask({"hp": 1, "mp": 2}, {"hp": 1}, ["hp", "mp"]) == 2),
    ("类型变化逐位相等", lambda: pkg.mask({"hp": 1}, {"hp": True}, ["hp"]) == 1 and type(pkg.apply({"hp": 1}, {"hp": True}, 1, ["hp"])["hp"]) is bool),
    ("未置位保持旧值", lambda: pkg.apply(A, B, 1, FS) == {"hp": 12, "mp": 5, "pos": (1, 2)}),
    ("全量应用等于新状态", lambda: pkg.apply(A, B, 7, FS) == B),
    ("掩码上界逐位相等", lambda: pkg.mask({}, {}, ["a", "b", "c", "d"]) == 15 and pkg.mask({}, {}, FS) == 7 and pkg.mask(A, dict(A), FS) == 0),
    ("类型错报 TypeError", lambda: raises(lambda: pkg.mask(A, B, "hp"), TypeError) and raises(lambda: pkg.mask(A, B, [1]), TypeError) and raises(lambda: pkg.mask(A, B, [""]), TypeError)),
    ("字段表取值报 ValueError", lambda: raises(lambda: pkg.mask(A, B, []), ValueError) and raises(lambda: pkg.mask(A, B, ["hp", "hp"]), ValueError) and raises(lambda: pkg.apply(A, B, 1, []), ValueError)),
    ("状态类型错报 TypeError", lambda: raises(lambda: pkg.mask([], B, FS), TypeError) and raises(lambda: pkg.apply(A, (), 1, FS), TypeError)),
    ("掩码越界或非整数", lambda: raises(lambda: pkg.apply(A, B, 8, FS), ValueError) and raises(lambda: pkg.apply(A, B, -1, FS), ValueError) and raises(lambda: pkg.apply(A, B, "1", FS), TypeError)),
    ("置位字段缺失报 KeyError", lambda: raises(lambda: pkg.apply({"hp": 1, "mp": 2}, {"hp": 1}, 2, ["hp", "mp"]), KeyError)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
