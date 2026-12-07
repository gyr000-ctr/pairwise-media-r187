import math
import time

import pytest

import q25_hlsrange as pkg


def raises(exc, prefix, fn):
    try:
        fn()
    except exc as e:
        msg = e.args[0] if e.args else ""
        return isinstance(msg, str) and msg.startswith(prefix)
    except Exception:
        return False
    return False


def bench(fn, reps):
    fn()
    t0 = time.perf_counter()
    for _ in range(reps):
        fn()
    return time.perf_counter() - t0


TXT = "#EXTM3U\n#EXTINF:4.0,\n#EXT-X-BYTERANGE:100@0\na.ts\n#EXTINF:2.5,\n#EXT-X-BYTERANGE:50@100\nb.ts\n#EXTINF:1.25,\n#EXT-X-BYTERANGE:25@150\nc.ts\n"
SEGS = [(4.0, (100, 0), "a.ts"), (2.5, (50, 100), "b.ts"), (1.25, (25, 150), "c.ts")]
PL = "#EXTM3U\n#EXTINF:4.0,开场\n\n#EXT-X-BYTERANGE:100\na.ts\n#EXTINF:2.5,\n#EXT-X-BYTERANGE:50@100\nb.ts\n#EXTINF:1.25,\n#EXT-X-BYTERANGE:25\nc.ts\n"


CASES = [
    ("整除切分与上取整段数", lambda: (lambda r: r.segments() == [(0, 0, 24), (1, 25, 49), (2, 50, 74), (3, 75, 99)] and len(pkg.RangeIndex(1000, 7).segments()) == 143)(pkg.RangeIndex(100, 25))),
    ("余数给前段且长度极差不超过一", lambda: (lambda r: r.segments() == [(0, 0, 3), (1, 4, 6), (2, 7, 9)] and [e - s + 1 for _, s, e in r.segments()] == [4, 3, 3] and (lambda q: len(q.segments()) == 4 and [e - s + 1 for _, s, e in q.segments()] == [26, 26, 26, 25] and max(e - s + 1 for _, s, e in q.segments()) - min(e - s + 1 for _, s, e in q.segments()) <= 1)(pkg.RangeIndex(103, 30)))(pkg.RangeIndex(10, 4))),
    ("不重叠且并集恰好为全集", lambda: (lambda r: (lambda ss: ss[0][1] == 0 and ss[-1][2] == 102 and [x[0] for x in ss] == [0, 1, 2, 3] and all(ss[i][2] + 1 == ss[i + 1][1] for i in range(len(ss) - 1)) and sum(e - s + 1 for _, s, e in ss) == 103)(r.segments()))(pkg.RangeIndex(103, 30))),
    ("前缀表等于累积偏移", lambda: (lambda r: (lambda ss: r.starts() == [0] + [sum(x[2] - x[1] + 1 for x in ss[:i]) for i in range(1, len(ss))])(r.segments()))(pkg.RangeIndex(1000, 7))),
    ("定位逐段一致", lambda: (lambda r: (lambda ss: all(r.locate(o) == next(i for i, s, e in ss if s <= o <= e) for o in range(103)))(r.segments()))(pkg.RangeIndex(103, 30))),
    ("小表探针不超过对数界", lambda: (lambda r: all(r.locate(o) == o // 25 and 1 <= r.probes() <= 3 for o in range(100)))(pkg.RangeIndex(100, 25))),
    ("大表探针与万次定位", lambda: (lambda r: all(r.locate(o) == o and r.probes() <= 13 for o in range(4096)) and bench(lambda: r.locate(4000), 10000) < 0.4)(pkg.RangeIndex(4096, 1))),
    ("零长单段与越界偏移", lambda: pkg.RangeIndex(0, 10).segments() == [] and pkg.RangeIndex(0, 5).starts() == [] and pkg.RangeIndex(5, 100).segments() == [(0, 0, 4)] and pkg.RangeIndex(3, 1).segments() == [(0, 0, 0), (1, 1, 1), (2, 2, 2)] and raises(IndexError, "偏移", lambda: pkg.RangeIndex(10, 3).locate(10)) and raises(IndexError, "偏移", lambda: pkg.RangeIndex(10, 3).locate(-1))),
    ("类型错报 TypeError", lambda: raises(TypeError, "总字节数类型", lambda: pkg.RangeIndex("10", 2)) and raises(TypeError, "目标大小类型", lambda: pkg.RangeIndex(10, None)) and raises(TypeError, "总字节数类型", lambda: pkg.RangeIndex(True, 2)) and raises(TypeError, "偏移类型", lambda: pkg.RangeIndex(10, 2).locate(0.0)) and raises(TypeError, "播放列表类型", lambda: pkg.parse(5)) and raises(TypeError, "段类型", lambda: pkg.emit([1]))),
    ("取值错报 ValueError", lambda: raises(ValueError, "目标大小", lambda: pkg.RangeIndex(10, 0)) and raises(ValueError, "目标大小", lambda: pkg.RangeIndex(10, -3)) and raises(ValueError, "总字节数", lambda: pkg.RangeIndex(-1, 10)) and raises(ValueError, "字节范围", lambda: pkg.emit([(1.0, (0, 0), "a")])) and raises(ValueError, "时长", lambda: pkg.emit([(-1.0, (10, 0), "a")]))),
    ("解析显式与隐式偏移", lambda: pkg.parse(PL) == SEGS and pkg.parse(TXT) == SEGS and len(pkg.parse(PL)) == 3 and [s[1][1] for s in pkg.parse(PL)] == [0, 100, 150]),
    ("生成规范文本", lambda: pkg.emit(SEGS) == TXT and pkg.emit(SEGS).startswith("#EXTM3U\n") and pkg.emit(SEGS).count("#EXT-X-BYTERANGE:") == 3),
    ("解析生成往返一致", lambda: pkg.parse(pkg.emit(SEGS)) == SEGS and pkg.emit(pkg.parse(TXT)) == TXT and pkg.emit(pkg.parse(PL)) == TXT),
    ("空播放列表与单段", lambda: pkg.parse("#EXTM3U") == [] and pkg.emit([]) == "#EXTM3U\n" and pkg.parse(pkg.emit([(3.0, (10, 0), "x.ts")])) == [(3.0, (10, 0), "x.ts")] and pkg.emit([(3.0, (10, 0), "x.ts")]) == "#EXTM3U\n#EXTINF:3.0,\n#EXT-X-BYTERANGE:10@0\nx.ts\n"),
    ("播放列表错误可区分", lambda: raises(ValueError, "头部", lambda: pkg.parse("#EXTINF:1.0,\n#EXT-X-BYTERANGE:1@0\na\n")) and raises(ValueError, "非法行", lambda: pkg.parse("#EXTM3U\n#EXT-X-ENDLIST\n")) and raises(ValueError, "数量不符", lambda: pkg.parse("#EXTM3U\n#EXTINF:1.0,\na.ts\n")) and raises(ValueError, "数量不符", lambda: pkg.parse("#EXTM3U\n#EXT-X-BYTERANGE:1@0\na.ts\n")) and raises(ValueError, "非法行", lambda: pkg.parse("#EXTM3U\n#EXTINF:x,\n#EXT-X-BYTERANGE:1@0\na.ts\n")) and raises(KeyError, "URI 重复", lambda: pkg.parse("#EXTM3U\n#EXTINF:1.0,\n#EXT-X-BYTERANGE:1@0\na.ts\n#EXTINF:1.0,\n#EXT-X-BYTERANGE:1@1\na.ts\n")) and raises(KeyError, "URI 重复", lambda: pkg.emit([(1.0, (1, 0), "a.ts"), (1.0, (1, 1), "a.ts")]))),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
