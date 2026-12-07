import math
import time

import pytest

import q25_hlsrange as pkg


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


CASES = [
    ("整除切分", lambda: pkg.ranges(100, 25) == [(0, 0, 24), (1, 25, 49), (2, 50, 74), (3, 75, 99)]),
    ("余数给前段", lambda: pkg.ranges(10, 4) == [(0, 0, 3), (1, 4, 6), (2, 7, 9)]),
    ("覆盖无缝", lambda: (lambda rs: rs[0][1] == 0 and rs[-1][2] == 99 and all(rs[i][2] + 1 == rs[i + 1][1] for i in range(len(rs) - 1)))(pkg.ranges(100, 30))),
    ("总长为零", lambda: pkg.ranges(0, 10) == []),
    ("目标大于总长", lambda: pkg.ranges(5, 100) == [(0, 0, 4)]),
    ("定位首段", lambda: pkg.locate(pkg.ranges(100, 30), 0) == 0),
    ("定位末段", lambda: pkg.locate(pkg.ranges(100, 30), 99) == 3),
    ("定位越界", lambda: bad(lambda: pkg.locate(pkg.ranges(100, 30), 100)) and bad(lambda: pkg.locate(pkg.ranges(100, 30), -1))),
    ("合并相邻", lambda: pkg.merge([(0, 0, 9), (1, 10, 19)]) == [(0, 0, 19)]),
    ("合并重叠", lambda: pkg.merge([(0, 0, 15), (1, 10, 19)]) == [(0, 0, 19)]),
    ("合并不相连", lambda: pkg.merge([(1, 20, 29), (0, 0, 9)]) == [(0, 0, 9), (1, 20, 29)]),
    ("非法目标", lambda: bad(lambda: pkg.ranges(100, 0)) and bad(lambda: pkg.ranges(-1, 10))),
    ("非法范围", lambda: bad(lambda: pkg.merge([(0, 5, 1)])) and bad(lambda: pkg.merge([(0, 1)]))),
    ("单字节段", lambda: pkg.ranges(3, 1) == [(0, 0, 0), (1, 1, 1), (2, 2, 2)]),
    ("合并空表", lambda: pkg.merge([]) == []),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
