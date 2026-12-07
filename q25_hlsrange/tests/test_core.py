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


def bench(fn, reps):
    fn()
    t0 = time.perf_counter()
    for _ in range(reps):
        fn()
    return time.perf_counter() - t0


CASES = [
    ("整除切分", lambda: (lambda r: r.segments() == [(0, 0, 24), (1, 25, 49), (2, 50, 74), (3, 75, 99)])(pkg.RangeIndex(100, 25))),
    ("余数给前段且段长逐个可复算", lambda: (lambda r: r.segments() == [(0, 0, 3), (1, 4, 6), (2, 7, 9)] and [e - s + 1 for _, s, e in r.segments()] == [4, 3, 3])(pkg.RangeIndex(10, 4))),
    ("段数为上取整且长度极差不超过一", lambda: (lambda r: (lambda ss: len(ss) == (1000 + 6) // 7 and len(ss) == 143 and sum(e - s + 1 for _, s, e in ss) == 1000 and max(e - s + 1 for _, s, e in ss) - min(e - s + 1 for _, s, e in ss) <= 1)(r.segments()))(pkg.RangeIndex(1000, 7))),
    ("不重叠且并集恰好为全集", lambda: (lambda r: (lambda ss: ss[0][1] == 0 and ss[-1][2] == 102 and [x[0] for x in ss] == [0, 1, 2, 3] and all(ss[i][2] + 1 == ss[i + 1][1] for i in range(len(ss) - 1)) and sum(e - s + 1 for _, s, e in ss) == 103)(r.segments()))(pkg.RangeIndex(103, 30))),
    ("前缀表等于累积偏移", lambda: (lambda r: (lambda ss: r.starts() == [0] + [sum(x[2] - x[1] + 1 for x in ss[:i]) for i in range(1, len(ss))])(r.segments()))(pkg.RangeIndex(1000, 7))),
    ("总长为零与单段边界", lambda: pkg.RangeIndex(0, 10).segments() == [] and pkg.RangeIndex(0, 5).starts() == [] and pkg.RangeIndex(5, 100).segments() == [(0, 0, 4)] and pkg.RangeIndex(3, 1).segments() == [(0, 0, 0), (1, 1, 1), (2, 2, 2)]),
    ("定位逐段一致", lambda: (lambda r: (lambda ss: all(r.locate(o) == next(i for i, s, e in ss if s <= o <= e) for o in range(103)))(r.segments()))(pkg.RangeIndex(103, 30))),
    ("定位两端与越界", lambda: (lambda r: r.locate(0) == 0 and r.locate(99) == 3 and raises(lambda: r.locate(100), IndexError) and raises(lambda: r.locate(-1), IndexError))(pkg.RangeIndex(100, 30))),
    ("小表探针不超过对数界", lambda: (lambda r: all(r.locate(o) == o // 25 and 1 <= r.probes() <= 3 for o in range(100)))(pkg.RangeIndex(100, 25))),
    ("大表探针不超过对数界", lambda: (lambda r: all(r.locate(o) == o and r.probes() <= 13 for o in range(4096)))(pkg.RangeIndex(4096, 1))),
    ("一万次定位不超过 400 ms", lambda: (lambda idx: bench(lambda: idx.locate(4000), 10000) < 0.4)(pkg.RangeIndex(4096, 1))),
    ("合并相邻并重编号", lambda: pkg.merge([(0, 0, 9), (1, 10, 19), (2, 30, 39)]) == [(0, 0, 19), (1, 30, 39)] and pkg.merge([]) == []),
    ("合并重叠与乱序保序", lambda: pkg.merge([(0, 0, 15), (1, 10, 19)]) == [(0, 0, 19)] and pkg.merge([(1, 20, 29), (0, 0, 9)]) == [(0, 0, 9), (1, 20, 29)]),
    ("类型错报 TypeError", lambda: raises(lambda: pkg.RangeIndex("10", 2), TypeError) and raises(lambda: pkg.RangeIndex(10, None), TypeError) and raises(lambda: pkg.merge(5), TypeError) and raises(lambda: pkg.RangeIndex(10, 2).locate(0.0), TypeError)),
    ("取值错与段号重复各归其位", lambda: raises(lambda: pkg.RangeIndex(10, 0), ValueError) and raises(lambda: pkg.RangeIndex(-1, 10), ValueError) and raises(lambda: pkg.merge([(0, 5, 1)]), ValueError) and raises(lambda: pkg.merge([(0, 1)]), ValueError) and raises(lambda: pkg.merge([(0, 0, 4), (0, 5, 9)]), KeyError)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
