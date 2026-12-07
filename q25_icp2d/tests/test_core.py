import math
import time

import pytest

import q25_icp2d as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


S = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)]


CASES = [
    ("恒等配准", lambda: all(abs(v) <= 1e-9 for v in pkg.solve(S, S))),
    ("纯平移", lambda: (lambda s: abs(s[0]) <= 1e-9 and abs(s[1] - 3.0) <= 1e-9 and abs(s[2] + 2.0) <= 1e-9)(pkg.solve(S, [(x + 3.0, y - 2.0) for x, y in S]))),
    ("旋转九十度", lambda: (lambda s: abs(abs(s[0]) - 90.0) <= 1e-9)(pkg.solve(S, [(-y, x) for x, y in S]))),
    ("残差为零", lambda: pkg.residual(pkg.solve(S, [(x + 1.0, y + 1.0) for x, y in S]), S, [(x + 1.0, y + 1.0) for x, y in S]) <= 1e-9),
    ("应用与目标一致", lambda: all(abs(a[0] - b[0]) <= 1e-9 and abs(a[1] - b[1]) <= 1e-9 for a, b in zip(pkg.apply(pkg.solve(S, [(-y + 2.0, x + 1.0) for x, y in S]), S), [(-y + 2.0, x + 1.0) for x, y in S]))),
    ("残差为正", lambda: pkg.residual((0.0, 0.0, 0.0), S, [(x + 1.0, y) for x, y in S]) > 0.0),
    ("点数不一致", lambda: bad(lambda: pkg.solve(S, S[:2]))),
    ("点数不足", lambda: bad(lambda: pkg.solve(S[:2], S[:2]))),
    ("退化点集", lambda: bad(lambda: pkg.solve([(1.0, 1.0)] * 3, [(1.0, 1.0)] * 3))),
    ("非法点", lambda: bad(lambda: pkg.solve([(0.0, 0.0), (1.0, 0.0), (0.0, float("nan"))], S))),
    ("空点集", lambda: bad(lambda: pkg.solve([], []))),
    ("残差点数不一致", lambda: bad(lambda: pkg.residual((0.0, 0.0, 0.0), S, S[:2]))),
    ("旋转负九十度", lambda: (lambda s: abs(abs(s[0]) - 90.0) <= 1e-9)(pkg.solve(S, [(y, -x) for x, y in S]))),
    ("三点最小集", lambda: abs(pkg.solve(S[:3], S[:3])[0]) <= 1e-9),
    ("应用非法点", lambda: bad(lambda: pkg.apply((0.0, 0.0, 0.0), [(0.0, 0.0, 0.0)]))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
