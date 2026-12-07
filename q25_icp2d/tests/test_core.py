import math
import time

import pytest

import q25_icp2d as pkg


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


def close(a, b, eps=1e-9):
    return len(a) == len(b) and all(abs(x - y) <= eps for x, y in zip(a, b))


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def cent(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def rot(pts, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [(c * x - s * y + 5.0, s * x + c * y - 2.0) for x, y in pts]


def rot0(pts, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [(c * x - s * y, s * x + c * y) for x, y in pts]


def angdiff(a, b):
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def lower2(src, dst):
    n = len(src)
    ca = cent(src)
    cb = cent(dst)
    ea = sum((p[0] - ca[0]) ** 2 + (p[1] - ca[1]) ** 2 for p in src) / n
    eb = sum((q[0] - cb[0]) ** 2 + (q[1] - cb[1]) ** 2 for q in dst) / n
    sxx = sum((p[0] - ca[0]) * (q[0] - cb[0]) + (p[1] - ca[1]) * (q[1] - cb[1])
              for p, q in zip(src, dst))
    sxy = sum((p[0] - ca[0]) * (q[1] - cb[1]) - (p[1] - ca[1]) * (q[0] - cb[0])
              for p, q in zip(src, dst))
    return ea + eb - 2.0 * math.sqrt(sxx * sxx + sxy * sxy) / n


def pair(n):
    src = [(float(i % 1000) * 0.5, float(i // 1000) * 0.5) for i in range(n)]
    dst = [(x + 1.0, y - 2.0) for x, y in src]
    return (src, dst)


S = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)]
TR = [(x + 3.0, y + 4.0) for x, y in S]
TOP = [(x * 0.8 - y * 0.6, x * 0.6 + y * 0.8) for x, y in S]
CLOUD = [(0.0, 0.0), (2.0, 0.0), (0.3, 1.7), (2.4, 0.6)]
MIR = [(-x + 0.4, y + 0.9) for x, y in CLOUD]


CASES = [
    ("恒等配准", lambda: close(pkg.solve(S, S), (0.0, 0.0, 0.0)) and pkg.residual(pkg.solve(S, S), S, S) <= 1e-12),
    ("纯平移解析解", lambda: close(pkg.solve(S, TR), (0.0, 3.0, 4.0)) and pkg.residual(pkg.solve(S, TR), S, TR) <= 1e-12),
    ("残差解析值精确", lambda: abs(pkg.residual((0.0, 0.0, 0.0), S, TR) - 5.0) <= 1e-12 and pkg.residual((0.0, 0.0, 0.0), S, S) == 0.0),
    ("旋转三十度", lambda: abs(pkg.solve(S, rot(S, 30.0))[0] - 30.0) <= 1e-9 and pkg.residual(pkg.solve(S, rot(S, 30.0)), S, rot(S, 30.0)) <= 1e-9),
    ("旋转等变", lambda: angdiff(pkg.solve(rot(S, 37.0), rot(TOP, 37.0))[0], pkg.solve(S, TOP)[0]) <= 1e-9 and angdiff(pkg.solve(S, rot0(TOP, 37.0))[0], pkg.solve(S, TOP)[0] + 37.0) <= 1e-9),
    ("源质心落到目标质心", lambda: close(pkg.apply(pkg.solve(S, rot(S, 30.0)), [cent(S)])[0], cent(rot(S, 30.0))) and close(pkg.apply(pkg.solve(CLOUD, MIR), [cent(CLOUD)])[0], cent(MIR))),
    ("等距不缩放", lambda: (lambda p: all(abs(dist(pkg.apply(p, S)[i], pkg.apply(p, S)[j]) - dist(S[i], S[j])) <= 1e-9 for i in range(4) for j in range(4)) and all(abs(dist(pkg.apply(p, CLOUD)[i], pkg.apply(p, CLOUD)[j]) - dist(CLOUD[i], CLOUD[j])) <= 1e-9 for i in range(4) for j in range(4)))(pkg.solve(S, rot(S, 30.0)))),
    ("镜像残差等于下界", lambda: (lambda s: abs(pkg.residual(s, CLOUD, MIR) ** 2 - lower2(CLOUD, MIR)) <= 1e-9 and pkg.residual(s, CLOUD, MIR) > 1e-6)(pkg.solve(CLOUD, MIR))),
    ("应用逐点等于目标", lambda: all(close(m, q) for m, q in zip(pkg.apply(pkg.solve(S, TOP), S), TOP))),
    ("旋转九十度", lambda: abs(abs(pkg.solve(S, [(-y, x) for x, y in S])[0]) - 90.0) <= 1e-9 and pkg.residual((90.0, 0.0, 0.0), S, [(-y, x) for x, y in S]) <= 1e-9),
    ("单趟累加 passes 恒为一", lambda: pkg.solve(S, TR) is not None and pkg.passes() == 1 and pkg.solve(CLOUD, MIR) is not None and pkg.passes() == 1),
    ("十万点对求解不超过 400 ms", lambda: (lambda sp: bench(lambda: pkg.solve(sp[0], sp[1]), 1) < 0.4)(pair(100000))),
    ("点数不一致或不足报 ValueError", lambda: raises(lambda: pkg.solve(S, S[:2]), ValueError) and raises(lambda: pkg.residual((0.0, 0.0, 0.0), S, S[:2]), ValueError) and raises(lambda: pkg.solve([], []), ValueError) and raises(lambda: pkg.solve(S[:2], S[:2]), ValueError)),
    ("退化点集报 ZeroDivisionError", lambda: raises(lambda: pkg.solve([(1.0, 1.0)] * 3, [(1.0, 1.0)] * 3), ZeroDivisionError) and raises(lambda: pkg.solve([(2.0, 2.0)] * 4, [(1.0, 1.0)] * 4), ZeroDivisionError)),
    ("类型与取值各归其位", lambda: raises(lambda: pkg.solve(5, S), TypeError) and raises(lambda: pkg.solve(S, 5), TypeError) and raises(lambda: pkg.apply(0.0, S), TypeError) and raises(lambda: pkg.solve([(0.0, 0.0), (1.0, 0.0), (0.0, float("nan"))], S), ValueError) and raises(lambda: pkg.apply((0.0, 0.0, 0.0), [(0.0, 0.0, 0.0)]), ValueError)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
