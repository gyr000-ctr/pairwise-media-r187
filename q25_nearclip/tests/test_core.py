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


def bench(fn, reps):
    fn()
    t0 = time.perf_counter()
    for _ in range(reps):
        fn()
    return time.perf_counter() - t0


def signed2(pts):
    n = len(pts)
    return sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1]
               for i in range(n)) / 2.0


def comb(teeth, top=1.0, base=0.6, tip=0.2, w=10.0):
    step = w / teeth
    pts = [(0.0, top, 0.0), (w, top, 0.0), (w, base, 0.0)]
    for i in reversed(range(teeth)):
        xl = i * step
        pts += [(xl + step, tip, 0.0), (xl, tip, 0.0), (xl, base, 0.0)]
    return pts


def cut(ring, pl):
    pts = ring.clip(pl)
    return (pts, ring.rewrites())


SQ = [(0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 2.0, 0.0), (0.0, 2.0, 0.0)]
TILT = [(0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (1.0, 2.0, 0.0), (0.0, 2.0, 1.0)]
OUT = [(-2.0, -2.0, 0.0), (-1.0, -2.0, 0.0), (-1.0, -1.0, 0.0)]
TRI = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0)]
PLA = (0.0, 0.0, -1.0, 0.0)
DIAG = (1.0, 1.0, 0.0, -1.0)
DIAG2 = (1.0, 1.0, 0.0, -2.5)
INNER = (1.0, 0.0, 0.0, 100.0)


CASES = [
    ("全部在内零改动", lambda: (lambda t: len(t[0]) == 4 and t[1] == 0 and abs(pkg.area(t[0]) - 4.0) <= 1e-12)(cut(pkg.PolyRing(SQ), (0.0, 0.0, 1.0, 1.0)))),
    ("全部在外空表", lambda: pkg.visible(OUT, (0.0, 0.0, -1.0, -1.0)) is False and (lambda r: r.clip((0.0, 0.0, -1.0, -1.0)) == [] and r.rewrites() == 0)(pkg.PolyRing(OUT))),
    ("切掉一角只插两个交点", lambda: (lambda t: len(t[0]) == 5 and t[1] == 2 and t[1] <= len(t[0]) and abs(pkg.area(t[0]) - 3.5) <= 1e-12)(cut(pkg.PolyRing(SQ), DIAG))),
    ("交点坐标解析值", lambda: (lambda t: sorted(t[0]) == [(0.0, 1.0, 0.0), (0.0, 2.0, 0.0), (1.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 2.0, 0.0)] and t[1] == 2)(cut(pkg.PolyRing(SQ), DIAG))),
    ("贴平面按在内", lambda: (lambda t: len(t[0]) == 3 and t[1] == 0 and abs(pkg.area(t[0]) - 0.5) <= 1e-12)(cut(pkg.PolyRing(TRI), PLA))),
    ("可见性两边", lambda: pkg.visible(SQ, INNER) and pkg.visible(TILT, (0.0, 0.0, 1.0, 0.0)) and pkg.visible(TRI, PLA) is True and pkg.visible(OUT, (0.0, 0.0, -1.0, -1.0)) is False),
    ("三维面积精确", lambda: abs(pkg.area(SQ) - 4.0) <= 1e-12 and abs(pkg.area(TILT) - 2.0 * math.sqrt(2.0)) <= 1e-12 and pkg.area([(0.0, 0.0, 0.0)]) == 0.0),
    ("退化与空多边形", lambda: pkg.PolyRing([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)]).clip(INNER) == [] and pkg.PolyRing([]).clip(INNER) == [] and pkg.area([]) == 0.0),
    ("环向不翻转且面积不增", lambda: (lambda t: len(t[0]) == 5 and signed2(t[0]) > 0 and signed2(SQ) > 0 and pkg.area(t[0]) <= pkg.area(SQ) + 1e-12)(cut(pkg.PolyRing(SQ), DIAG))),
    ("二次裁剪全在内零改动", lambda: (lambda p: (lambda t: len(t[0]) == 5 and t[1] == 0)(cut(pkg.PolyRing(p), INNER)))(cut(pkg.PolyRing(SQ), DIAG)[0])),
    ("二次裁剪只插必要交点", lambda: (lambda p: (lambda t: len(t[0]) == 3 and t[1] == 2 and abs(pkg.area(t[0]) - 1.125) <= 1e-12)(cut(pkg.PolyRing(p), DIAG2)))(cut(pkg.PolyRing(SQ), DIAG)[0])),
    ("连续裁剪累计等于一次", lambda: (lambda p: (lambda b: (lambda a: len(a[0]) == 3 and len(b[0]) == 3 and abs(pkg.area(a[0]) - pkg.area(b[0])) <= 1e-12 and abs(pkg.area(b[0]) - 1.125) <= 1e-12)(cut(pkg.PolyRing(p), DIAG2)))(cut(pkg.PolyRing(SQ), DIAG2)))(cut(pkg.PolyRing(SQ), DIAG)[0])),
    ("千顶点梳状多边形三十次裁剪不超过 400 ms", lambda: (lambda g: bench(lambda: pkg.PolyRing(g).clip((0.0, 1.0, 0.0, -0.4)), 30) < 0.4)(comb(400))),
    ("类型错报 TypeError", lambda: raises(lambda: pkg.PolyRing(SQ).clip((0.0, 0.0, 1.0)), TypeError) and raises(lambda: pkg.PolyRing(SQ).clip(5), TypeError) and raises(lambda: pkg.PolyRing(5), TypeError) and raises(lambda: pkg.area((0.0, 0.0, 0.0)), ValueError)),
    ("取值错与退化平面各归其位", lambda: raises(lambda: pkg.PolyRing([(0.0, 0.0)]), ValueError) and raises(lambda: pkg.PolyRing([(0.0, 0.0, float("nan"))]), ValueError) and raises(lambda: pkg.PolyRing(SQ).clip((0.0, 0.0, 0.0, 1.0)), ZeroDivisionError)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
