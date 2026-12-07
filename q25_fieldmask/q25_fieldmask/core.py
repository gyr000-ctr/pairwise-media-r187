"""实体字段位掩码差分（初始未实现，仅标准库）。"""


def mask(prev, cur, fields):
    """变化位掩码"""
    raise NotImplementedError


def changed(prev, cur, fields):
    """变化字段列表"""
    raise NotImplementedError


def apply(prev, cur, m, fields):
    """按掩码严格写回"""
    raise NotImplementedError
