import math
import time

import pytest

import q25_fieldmask as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


FS = ["hp", "mp", "pos"]
A = {"hp": 10, "mp": 5, "pos": (1, 2)}
B = {"hp": 12, "mp": 5, "pos": (1, 3)}


CASES = [
    ("无变化", lambda: pkg.mask(A, dict(A), FS) == 0),
    ("单字段变化", lambda: pkg.mask(A, B, FS) == 0b101),
    ("变化列表", lambda: pkg.changed(A, B, FS) == ["hp", "pos"]),
    ("顺序与字段表一致", lambda: pkg.changed({"a": 1, "b": 2}, {"a": 2, "b": 3}, ["b", "a"]) == ["b", "a"]),
    ("字段缺失算变化", lambda: pkg.mask({"hp": 1}, {"hp": 1}, ["hp", "mp"]) == 0b10),
    ("类型变化算变化", lambda: pkg.mask({"hp": 1}, {"hp": True}, ["hp"]) == 1),
    ("局部应用", lambda: pkg.apply(A, B, 0b001, FS) == {"hp": 12, "mp": 5, "pos": (1, 2)}),
    ("全量应用", lambda: pkg.apply(A, B, 0b111, FS) == B),
    ("删除字段", lambda: pkg.apply({"hp": 1, "mp": 2}, {"hp": 1}, 0b010, ["hp", "mp"]) == {"hp": 1}),
    ("字段表为空", lambda: bad(lambda: pkg.mask(A, B, []))),
    ("字段重复", lambda: bad(lambda: pkg.mask(A, B, ["hp", "hp"]))),
    ("非法状态", lambda: bad(lambda: pkg.mask([], B, FS))),
    ("掩码越界", lambda: bad(lambda: pkg.apply(A, B, 8, FS)) and bad(lambda: pkg.apply(A, B, -1, FS))),
    ("空字典状态", lambda: pkg.mask({}, {}, ["hp"]) == 1),
    ("单字段表", lambda: pkg.mask({"hp": 1}, {"hp": 2}, ["hp"]) == 1),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
