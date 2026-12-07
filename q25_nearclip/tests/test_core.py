import math
import time

import pytest

import q25_nearclip as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


SQ = [(0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 2.0, 0.0), (0.0, 2.0, 0.0)]


CASES = [
    ("全部在内", lambda: len(pkg.clip(SQ, (0.0, 0.0, 1.0, 1.0))) == 4),
    ("全部在外", lambda: pkg.clip([(-2.0, -2.0, 0.0), (-1.0, -2.0, 0.0), (-1.0, -1.0, 0.0)], (0.0, 0.0, -1.0, -1.0)) == []),
    ("切掉一角", lambda: len(pkg.clip(SQ, (1.0, 1.0, 0.0, -1.0))) == 5),
    ("面积亏掉三角形", lambda: abs(pkg.area(pkg.clip(SQ, (1.0, 1.0, 0.0, -1.0))) - 3.5) <= 1e-9),
    ("贴平面在内", lambda: len(pkg.clip([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0)], (0.0, 0.0, -1.0, 0.0))) == 3),
    ("可见性", lambda: pkg.visible(SQ, (0.0, 0.0, 1.0, 1.0)) and not pkg.visible([(-1.0, 0.0, -5.0), (-2.0, 0.0, -5.0), (-2.0, -1.0, -5.0)], (0.0, 0.0, 1.0, 1.0))),
    ("多边形面积", lambda: abs(pkg.area(SQ) - 4.0) <= 1e-9),
    ("退化面积为零", lambda: pkg.area([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)]) == 0.0),
    ("空多边形", lambda: pkg.clip([], (0.0, 0.0, 1.0, 1.0)) == []),
    ("非法平面", lambda: bad(lambda: pkg.clip(SQ, (0.0, 0.0, 0.0, 1.0))) and bad(lambda: pkg.clip(SQ, (0.0, 0.0, 1.0)))),
    ("非法顶点", lambda: bad(lambda: pkg.clip([(0.0, 0.0)], (0.0, 0.0, 1.0, 1.0)))),
    ("顶点数不变", lambda: len(pkg.clip(SQ, (1.0, 0.0, 0.0, 100.0))) == 4),
    ("输出顺序同向", lambda: pkg.clip(SQ, (0.0, 0.0, 1.0, 1.0))[0] == (0.0, 0.0, 0.0)),
    ("半个多边形", lambda: abs(pkg.area(pkg.clip(SQ, (1.0, 0.0, 0.0, -1.0))) - 2.0) <= 1e-9),
    ("斜平面", lambda: len(pkg.clip(SQ, (1.0, 1.0, 0.0, -2.0))) == 3),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
