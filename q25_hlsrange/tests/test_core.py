import math
import time

import pytest

import q25_hlsrange as pkg


def raises(fn, exc):
    try:
        fn()
    except exc:
        return True
    except Exception:
        return False
    return False


CASES = [
    ("整除切分", lambda: pkg.ranges(100, 25) == [(0, 0, 24), (1, 25, 49), (2, 50, 74), (3, 75, 99)]),
    ("余数给前段", lambda: pkg.ranges(10, 4) == [(0, 0, 3), (1, 4, 6), (2, 7, 9)]),
    ("段数与段长逐个复算", lambda: (lambda rs: len(rs) == 3 and [e - s + 1 for _, s, e in rs] == [4, 3, 3])(pkg.ranges(10, 4))),
    ("不重叠且并集为全集", lambda: (lambda rs: rs[0][1] == 0 and rs[-1][2] == 99 and all(rs[i][2] + 1 == rs[i + 1][1] for i in range(len(rs) - 1)) and [r[0] for r in rs] == [0, 1, 2, 3])(pkg.ranges(100, 30))),
    ("长度极差不超过一", lambda: (lambda rs: max(e - s + 1 for _, s, e in rs) - min(e - s + 1 for _, s, e in rs) <= 1 and max(e - s + 1 for _, s, e in rs) <= 7 and sum(e - s + 1 for _, s, e in rs) == 1000)(pkg.ranges(1000, 7))),
    ("总长为零", lambda: pkg.ranges(0, 10) == [] and pkg.ranges(0, 1) == []),
    ("目标大于总长", lambda: pkg.ranges(5, 100) == [(0, 0, 4)]),
    ("单字节段", lambda: pkg.ranges(3, 1) == [(0, 0, 0), (1, 1, 1), (2, 2, 2)]),
    ("定位逐段一致", lambda: (lambda rs: all(pkg.locate(rs, o) == i for i, s, e in rs for o in range(s, e + 1)))(pkg.ranges(100, 30))),
    ("定位两端与越界", lambda: pkg.locate(pkg.ranges(100, 30), 0) == 0 and pkg.locate(pkg.ranges(100, 30), 99) == 3 and raises(lambda: pkg.locate(pkg.ranges(100, 30), 100), IndexError) and raises(lambda: pkg.locate(pkg.ranges(100, 30), -1), IndexError)),
    ("合并相邻并重编号", lambda: pkg.merge([(0, 0, 9), (1, 10, 19), (2, 30, 39)]) == [(0, 0, 19), (1, 30, 39)] and pkg.merge([]) == []),
    ("合并重叠与乱序保序", lambda: pkg.merge([(0, 0, 15), (1, 10, 19)]) == [(0, 0, 19)] and pkg.merge([(1, 20, 29), (0, 0, 9)]) == [(0, 0, 9), (1, 20, 29)]),
    ("类型错报 TypeError", lambda: raises(lambda: pkg.ranges("10", 2), TypeError) and raises(lambda: pkg.ranges(10, None), TypeError) and raises(lambda: pkg.merge(5), TypeError) and raises(lambda: pkg.locate([], 0.0), TypeError)),
    ("取值错报 ValueError", lambda: raises(lambda: pkg.ranges(10, 0), ValueError) and raises(lambda: pkg.ranges(-1, 10), ValueError) and raises(lambda: pkg.merge([(0, 5, 1)]), ValueError) and raises(lambda: pkg.merge([(0, 1)]), ValueError)),
    ("段号重复报 KeyError", lambda: raises(lambda: pkg.merge([(0, 0, 4), (0, 5, 9)]), KeyError)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
