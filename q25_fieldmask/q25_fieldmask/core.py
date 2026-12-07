"""实体字段位掩码差分（初始未实现，仅标准库）。"""


class FieldMap:
    """实体字段位掩码差分"""

    def __init__(self, fields):
        """建字段位序字典"""
        raise NotImplementedError

    def bits(self):
        """返回字段名到比特位的字典"""
        raise NotImplementedError

    def compared(self):
        """上一次比较的字段数"""
        raise NotImplementedError

    def compare(self, prev, cur):
        """变化位掩码"""
        raise NotImplementedError

    def changed(self, prev, cur):
        """变化字段列表"""
        raise NotImplementedError

    def apply(self, prev, cur, m):
        """按掩码严格写回"""
        raise NotImplementedError
