"""HLS 字节范围分片（初始未实现，仅标准库）。"""


def ranges(total, target):
    """切分字节范围"""
    raise NotImplementedError


def locate(rs, offset):
    """按偏移定位段号"""
    raise NotImplementedError


def merge(rs):
    """合并相邻范围并重编号"""
    raise NotImplementedError
