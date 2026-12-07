import math
import time

import pytest

import q25_morph as pkg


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


def ones(g):
    return sum(v for row in g for v in row)


ONE = [[1]]
DOT = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
BLK = [[1, 1, 1], [1, 1, 1], [1, 1, 1]]
HOLE = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]
HOLE5 = [[1, 1, 1, 1, 1], [1, 1, 1, 1, 1], [1, 1, 0, 1, 1], [1, 1, 1, 1, 1], [1, 1, 1, 1, 1]]
FILL5 = [[0, 0, 0, 0, 0], [0, 1, 1, 1, 0], [0, 1, 1, 1, 0], [0, 1, 1, 1, 0], [0, 0, 0, 0, 0]]
NOISE = [[0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 0, 0]]
TWO = [[0, 1, 0], [0, 1, 0], [0, 0, 0]]
Z4 = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
KEEP = [[0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]


CASES = [
    ("十字膨胀单点", lambda: pkg.dilate(DOT) == [[0, 1, 0], [1, 1, 1], [0, 1, 0]] and ones(pkg.dilate(DOT)) == 5),
    ("方块膨胀单点", lambda: pkg.dilate(DOT, "square") == BLK and ones(pkg.dilate(DOT, "square")) == 9),
    ("腐蚀掉孤立点", lambda: pkg.erode(DOT) == [[0, 0, 0], [0, 0, 0], [0, 0, 0]] and ones(pkg.erode(DOT)) == 0),
    ("全一腐蚀与全零网格", lambda: pkg.erode(BLK) == [[0, 0, 0], [0, 1, 0], [0, 0, 0]] and pkg.erode(BLK, "square") == [[0, 0, 0], [0, 1, 0], [0, 0, 0]] and pkg.dilate(Z4) == Z4 and pkg.erode(Z4) == Z4),
    ("开运算去噪点", lambda: pkg.opening(NOISE) == Z4 and ones(pkg.opening(NOISE)) == 0),
    ("闭运算补洞", lambda: pkg.closing(NOISE) == KEEP and pkg.closing(HOLE) == [[0, 0, 0], [0, 1, 0], [0, 0, 0]] and pkg.closing(HOLE5) == FILL5 and ones(pkg.closing(HOLE5)) == 9),
    ("开运算是子集且尺寸不变", lambda: (lambda o: all(o[y][x] <= DOT[y][x] for y in range(3) for x in range(3)) and [len(r) for r in o] == [3, 3, 3] and [len(r) for r in pkg.dilate(NOISE)] == [4, 4, 4, 4] and len(pkg.dilate(NOISE)) == 4)(pkg.opening(DOT))),
    ("开运算幂等", lambda: pkg.opening(pkg.opening(HOLE)) == pkg.opening(HOLE) and pkg.opening(pkg.opening(BLK)) == pkg.opening(BLK) and pkg.opening(pkg.opening(NOISE, "square"), "square") == pkg.opening(NOISE, "square")),
    ("闭运算幂等", lambda: pkg.closing(pkg.closing(NOISE)) == pkg.closing(NOISE) and pkg.closing(pkg.closing(HOLE)) == pkg.closing(HOLE) and pkg.closing(pkg.closing(NOISE, "square"), "square") == pkg.closing(NOISE, "square")),
    ("贴角与单像素", lambda: pkg.dilate([[1, 0], [0, 0]]) == [[1, 1], [1, 0]] and ones(pkg.dilate([[1, 0], [0, 0]])) == 3 and pkg.dilate(ONE) == [[1]] and pkg.erode(ONE) == [[0]] and pkg.opening(ONE) == [[0]]),
    ("非方阵不转置", lambda: (lambda d: d == [[1, 1, 0, 1, 1], [1, 0, 0, 0, 1], [1, 1, 0, 1, 1]] and [len(r) for r in d] == [5, 5, 5] and ones(d) == 10 and pkg.erode([[1, 0, 0, 0, 1], [0, 0, 0, 0, 0], [1, 0, 0, 0, 1]]) == [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]])(pkg.dilate([[1, 0, 0, 0, 1], [0, 0, 0, 0, 0], [1, 0, 0, 0, 1]]))),
    ("腐蚀不大于原图膨胀不小于原图", lambda: all(pkg.erode(NOISE)[y][x] <= NOISE[y][x] <= pkg.dilate(NOISE)[y][x] for y in range(4) for x in range(4)) and all(pkg.erode(TWO, "square")[y][x] <= pkg.erode(TWO)[y][x] <= pkg.dilate(TWO)[y][x] <= pkg.dilate(TWO, "square")[y][x] for y in range(3) for x in range(3))),
    ("单次操作只读三行", lambda: pkg.dilate([[1, 0, 0] for _ in range(300)]) == [[1, 1, 0] for _ in range(300)] and pkg.rows_touched() == 3 and pkg.erode([[1, 0, 1]]) == [[0, 0, 0]] and pkg.rows_touched() == 3 and pkg.closing([[1, 1], [1, 1]], "square") == [[0, 0], [0, 0]] and pkg.rows_touched() == 3),
    ("九百网格方块腐蚀不超过 400 ms", lambda: (lambda g: bench(lambda: pkg.erode(g, "square"), 1) < 0.4)([[1] * 900 for _ in range(900)])),
    ("类型、取值与结构元各归其位", lambda: raises(lambda: pkg.dilate(5), TypeError) and raises(lambda: pkg.dilate([[0], 1]), TypeError) and raises(lambda: pkg.dilate([[True]]), TypeError) and raises(lambda: pkg.dilate([[2]]), ValueError) and raises(lambda: pkg.dilate([[1], [1, 0]]), ValueError) and raises(lambda: pkg.dilate([]), ValueError) and raises(lambda: pkg.dilate(DOT, "diamond"), KeyError)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
