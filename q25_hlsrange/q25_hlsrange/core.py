"""HLS 播放列表与字节范围索引（仅标准库）。

RangeIndex 维护段首累积偏移前缀表，locate 仅在该表上二分；
parse/emit 负责带 #EXT-X-BYTERANGE 的 m3u8 文本双向转换。
"""


def _is_int(value):
    """严格整数判定：bool 不算整数。"""
    return isinstance(value, int) and not isinstance(value, bool)


class RangeIndex:
    """HLS 播放列表与字节范围索引"""

    def __init__(self, total, target):
        """建索引并维护累积偏移前缀表"""
        if not _is_int(total):
            raise TypeError("总字节数类型: 需要整数, 实际为 %s" % type(total).__name__)
        if not _is_int(target):
            raise TypeError("目标大小类型: 需要整数, 实际为 %s" % type(target).__name__)
        if total < 0:
            raise ValueError("总字节数取值非法: 不能为负 (%d)" % total)
        if target <= 0:
            raise ValueError("目标大小取值非法: 必须为正整数 (%d)" % target)

        self._total = total
        self._target = target
        # 段数为总长除以目标的上取整；总长为零时没有段
        self._count = 0 if total == 0 else (total + target - 1) // target

        # 在固定段数内均分：base 为基础段长，余数 rem 靠前段各多 1 字节，
        # 因此长度极差至多为 1，段间不重叠且并集恰好覆盖 [0, total)
        if self._count:
            base, rem = divmod(total, self._count)
        else:
            base, rem = 0, 0

        self._starts = []
        self._segments = []
        cursor = 0
        for i in range(self._count):
            length = base + (1 if i < rem else 0)
            self._starts.append(cursor)
            self._segments.append((i, cursor, cursor + length - 1))
            cursor += length

        self._probes = 0

    def segments(self):
        """返回 (段号, 起, 止) 表（止为含端点）"""
        return list(self._segments)

    def starts(self):
        """返回段首前缀表"""
        return list(self._starts)

    def locate(self, offset):
        """在表上二分定位段号"""
        if not _is_int(offset):
            raise TypeError("偏移类型: 需要整数, 实际为 %s" % type(offset).__name__)
        if offset < 0 or offset >= self._total:
            raise IndexError("偏移越界: %d 不在 [0, %d)" % (offset, self._total))

        starts = self._starts
        lo, hi = 0, len(starts) - 1
        probes = 0
        # 找满足 starts[mid] <= offset 的最右表项
        while lo < hi:
            mid = (lo + hi + 1) // 2
            probes += 1  # 一次表项访问
            if starts[mid] <= offset:
                lo = mid
            else:
                hi = mid - 1
        self._probes = probes
        return lo

    def probes(self):
        """上一次定位访问的表项数"""
        return self._probes


def parse(text):
    """解析 m3u8 文本为 (时长, (长度, 偏移), URI) 三元组表"""
    if not isinstance(text, str):
        raise TypeError("播放列表类型: 需要字符串, 实际为 %s" % type(text).__name__)

    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]  # 忽略空行
    if not lines or lines[0] != "#EXTM3U":
        raise ValueError("头部缺失: 播放列表必须以 #EXTM3U 开头")

    segments = []
    seen_uris = set()
    cursor = 0       # 已消费字节的末尾，供隐式偏移接续
    state = 0        # 0=等待 EXTINF, 1=等待 BYTERANGE, 2=等待 URI
    duration = None
    length = None
    offset = None

    for line in lines[1:]:
        if line.startswith("#EXTINF:"):
            if state != 0:
                raise ValueError("数量不符: 未完成的段后又出现 #EXTINF")
            payload = line[len("#EXTINF:"):]
            dur_text = payload.split(",", 1)[0]  # 逗号后为标题，忽略
            try:
                dur = float(dur_text)
            except ValueError:
                raise ValueError("非法行: 无法解析时长 %r" % dur_text)
            if dur <= 0 or dur != dur:  # 非正或 NaN
                raise ValueError("时长取值非法: 必须为正数 (%r)" % dur_text)
            duration = dur
            state = 1
        elif line.startswith("#EXT-X-BYTERANGE:"):
            if state != 1:
                raise ValueError("数量不符: #EXT-X-BYTERANGE 缺少前置 #EXTINF")
            payload = line[len("#EXT-X-BYTERANGE:"):]
            if "@" in payload:
                len_text, off_text = payload.split("@", 1)
                try:
                    length = int(len_text)
                    offset = int(off_text)
                except ValueError:
                    raise ValueError("非法行: 无法解析字节范围 %r" % payload)
            else:
                try:
                    length = int(payload)
                except ValueError:
                    raise ValueError("非法行: 无法解析字节范围 %r" % payload)
                # 省略偏移：接续上一段末尾，首段隐式偏移为零
                offset = cursor
            if length <= 0:
                raise ValueError("字节范围取值非法: 长度必须为正 (%d)" % length)
            if offset < 0:
                raise ValueError("字节范围取值非法: 偏移不能为负 (%d)" % offset)
            state = 2
        elif line.startswith("#"):
            raise ValueError("非法行: 无法识别的标签 %r" % line)
        else:
            if state != 2:
                raise ValueError("数量不符: URI %r 缺少 #EXTINF/#EXT-X-BYTERANGE" % line)
            uri = line
            if uri in seen_uris:
                raise KeyError("URI 重复: %r" % uri)
            seen_uris.add(uri)
            segments.append((duration, (length, offset), uri))
            cursor = offset + length
            state = 0

    if state != 0:
        raise ValueError("数量不符: 播放列表末尾存在不完整的段")
    return segments


def emit(segments):
    """生成带字节范围的 m3u8 文本"""
    try:
        iterator = iter(segments)
    except TypeError:
        raise TypeError("段类型: 段表必须可迭代, 实际为 %s" % type(segments).__name__)

    out = ["#EXTM3U\n"]
    seen_uris = set()
    for seg in iterator:
        if not isinstance(seg, tuple) or len(seg) != 3:
            raise TypeError("段类型: 每个段须为 (时长, (长度, 偏移), URI) 三元组")
        duration, byterange, uri = seg

        if isinstance(duration, bool) or not isinstance(duration, (int, float)):
            raise TypeError("时长类型: 需要数值, 实际为 %s" % type(duration).__name__)
        if duration <= 0 or duration != duration:
            raise ValueError("时长取值非法: 必须为正数 (%r)" % duration)

        if not isinstance(byterange, tuple) or len(byterange) != 2:
            raise TypeError("字节范围类型: 须为 (长度, 偏移) 二元组")
        length, offset = byterange
        if not _is_int(length) or not _is_int(offset):
            raise TypeError("字节范围类型: 长度与偏移必须为整数")
        if length <= 0:
            raise ValueError("字节范围取值非法: 长度必须为正 (%d)" % length)
        if offset < 0:
            raise ValueError("字节范围取值非法: 偏移不能为负 (%d)" % offset)

        if not isinstance(uri, str):
            raise TypeError("URI 类型: 需要字符串, 实际为 %s" % type(uri).__name__)
        if uri in seen_uris:
            raise KeyError("URI 重复: %r" % uri)
        seen_uris.add(uri)

        out.append("#EXTINF:%s,\n" % float(duration))
        out.append("#EXT-X-BYTERANGE:%d@%d\n" % (length, offset))
        out.append("%s\n" % uri)

    return "".join(out)
