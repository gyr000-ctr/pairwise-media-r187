import math
import time

import pytest

import q25_morph as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


ONE = [[1]]
DOT = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]


CASES = [
    ("十字膨胀单点", lambda: pkg.dilate(DOT) == [[0, 1, 0], [1, 1, 1], [0, 1, 0]]),
    ("方块膨胀单点", lambda: pkg.dilate(DOT, "square") == [[1, 1, 1], [1, 1, 1], [1, 1, 1]]),
    ("腐蚀掉孤立点", lambda: pkg.erode(DOT) == [[0, 0, 0], [0, 0, 0], [0, 0, 0]]),
    ("全一腐蚀后剩中心", lambda: pkg.erode([[1, 1, 1], [1, 1, 1], [1, 1, 1]]) == [[0, 0, 0], [0, 1, 0], [0, 0, 0]]),
    ("全零膨胀仍全零", lambda: pkg.dilate([[0, 0], [0, 0]]) == [[0, 0], [0, 0]]),
    ("开运算去噪点", lambda: pkg.opening([[0, 0, 0], [0, 1, 0], [0, 0, 0]]) == [[0, 0, 0], [0, 0, 0], [0, 0, 0]]),
    ("开运算保留块", lambda: pkg.opening([[1, 1], [1, 1]]) == [[0, 0], [0, 0]]),
    ("闭运算填空洞", lambda: pkg.closing([[1, 1, 1], [1, 0, 1], [1, 1, 1]]) == [[0, 0, 0], [0, 1, 0], [0, 0, 0]]),
    ("尺寸不变", lambda: len(pkg.dilate([[0, 0, 0], [0, 0, 0]])) == 2 and len(pkg.dilate([[0, 0, 0], [0, 0, 0]])[0]) == 3),
    ("贴角膨胀", lambda: pkg.dilate([[1, 0], [0, 0]]) == [[1, 1], [1, 0]]),
    ("单像素网格", lambda: pkg.dilate(ONE) == [[1]] and pkg.erode(ONE) == [[0]]),
    ("方块腐蚀", lambda: pkg.erode([[1, 1, 1], [1, 1, 1], [1, 1, 1]], "square") == [[0, 0, 0], [0, 1, 0], [0, 0, 0]]),
    ("非法结构元", lambda: bad(lambda: pkg.dilate(DOT, "diamond"))),
    ("非法网格", lambda: bad(lambda: pkg.dilate([])) and bad(lambda: pkg.dilate([[2]])) and bad(lambda: pkg.dilate([[1], [1, 0]]))),
    ("闭运算不变形", lambda: pkg.closing([[0, 0, 0], [0, 0, 0], [0, 0, 0]]) == [[0, 0, 0], [0, 0, 0], [0, 0, 0]]),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
