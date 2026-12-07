"""HLS 字节范围索引（初始未实现，仅标准库）。"""


class RangeIndex:
    """HLS 字节范围索引"""

    def __init__(self, total, target):
        """建索引并维护累积偏移前缀表"""
        raise NotImplementedError

    def segments(self):
        """返回 (段号, 起, 止) 表"""
        raise NotImplementedError

    def starts(self):
        """返回前缀表"""
        raise NotImplementedError

    def locate(self, offset):
        """在表上二分定位段号"""
        raise NotImplementedError

    def probes(self):
        """上一次定位访问的表项数"""
        raise NotImplementedError


def merge(rs):
    """合并相邻范围并重编号"""
    raise NotImplementedError
