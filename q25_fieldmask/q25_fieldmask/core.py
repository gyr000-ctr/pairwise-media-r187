"""实体快照增量同步（初始未实现，仅标准库）。"""


class StaleBaseline:
    """实体快照增量同步"""


class SnapshotSync:
    """实体快照增量同步"""

    def __init__(self, fields):
        """建字段名到比特位的位序字典"""
        raise NotImplementedError

    def bits(self):
        """返回字段名到比特位的字典"""
        raise NotImplementedError

    def delta(self, base_seq, prev, cur):
        """产出 (基线序号, 掩码, 值列表)"""
        raise NotImplementedError

    def apply(self, prev, delta):
        """校验基线并按掩码写回"""
        raise NotImplementedError
