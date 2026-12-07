import math
import time

import pytest

import q25_nearclip as pkg


def raises(fn, exc):
    try:
        fn()
    except exc:
        return True
    except Exception:
        return False
    return False


def signed2(pts):
    n = len(pts)
    return sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1]
               for i in range(n)) / 2.0


SQ = [(0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 2.0, 0.0), (0.0, 2.0, 0.0)]
TILT = [(0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (1.0, 2.0, 0.0), (0.0, 2.0, 1.0)]
OUT = [(-2.0, -2.0, 0.0), (-1.0, -2.0, 0.0), (-1.0, -1.0, 0.0)]
TRI = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0)]
PLA = (0.0, 0.0, -1.0, 0.0)


CASES = [
    ("全部在内", lambda: len(pkg.clip(SQ, (0.0, 0.0, 1.0, 1.0))) == 4 and abs(pkg.area(pkg.clip(SQ, (0.0, 0.0, 1.0, 1.0))) - 4.0) <= 1e-12),
    ("全部在外", lambda: pkg.clip(OUT, (0.0, 0.0, -1.0, -1.0)) == [] and not pkg.visible(OUT, (0.0, 0.0, -1.0, -1.0))),
    ("切掉一角", lambda: len(pkg.clip(SQ, (1.0, 1.0, 0.0, -1.0))) == 5 and abs(pkg.area(pkg.clip(SQ, (1.0, 1.0, 0.0, -1.0))) - 3.5) <= 1e-12),
    ("贴平面按在内", lambda: len(pkg.clip(TRI, PLA)) == 3 and abs(pkg.area(pkg.clip(TRI, PLA)) - 0.5) <= 1e-12 and pkg.visible(TRI, PLA)),
    ("可见性两边", lambda: pkg.visible(SQ, (0.0, 0.0, 1.0, 1.0)) and pkg.visible(TILT, (0.0, 0.0, 1.0, 0.0)) and not pkg.visible(OUT, (0.0, 0.0, -1.0, -1.0))),
    ("多边形面积精确", lambda: abs(pkg.area(SQ) - 4.0) <= 1e-12),
    ("退化顶点为空表", lambda: pkg.clip([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)], (0.0, 0.0, 1.0, 1.0)) == [] and pkg.area([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)]) == 0.0),
    ("空多边形", lambda: pkg.clip([], (0.0, 0.0, 1.0, 1.0)) == [] and pkg.area([]) == 0.0),
    ("类型错报 TypeError", lambda: raises(lambda: pkg.clip(SQ, (0.0, 0.0, 1.0)), TypeError) and raises(lambda: pkg.clip(SQ, 5), TypeError) and raises(lambda: pkg.clip(5, (0.0, 0.0, 1.0, 0.0)), TypeError)),
    ("退化平面报 ZeroDivisionError", lambda: raises(lambda: pkg.clip(SQ, (0.0, 0.0, 0.0, 1.0)), ZeroDivisionError)),
    ("顶点畸形报 ValueError", lambda: raises(lambda: pkg.clip([(0.0, 0.0)], (0.0, 0.0, 1.0, 1.0)), ValueError) and raises(lambda: pkg.clip([(0.0, 0.0, float("nan"))], (0.0, 0.0, 1.0, 1.0)), ValueError) and raises(lambda: pkg.area([(0.0, "a", 0.0)]), ValueError)),
    ("内缩平面顶点数不变", lambda: len(pkg.clip(SQ, (1.0, 0.0, 0.0, 100.0))) == 4 and abs(pkg.area(pkg.clip(SQ, (1.0, 0.0, 0.0, 100.0))) - 4.0) <= 1e-12),
    ("环向不翻转且面积不增", lambda: (lambda c: len(c) == 5 and signed2(c) > 0 and signed2(SQ) > 0 and pkg.area(c) <= pkg.area(SQ) + 1e-12)(pkg.clip(SQ, (1.0, 1.0, 0.0, -1.0)))),
    ("倾斜方形真三维面积", lambda: abs(pkg.area(TILT) - 2.0 * math.sqrt(2.0)) <= 1e-12),
    ("斜平面切角", lambda: (lambda c: len(c) == 3 and abs(pkg.area(c) - 2.0) <= 1e-12 and signed2(c) > 0)(pkg.clip(SQ, (1.0, 1.0, 0.0, -2.0)))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
