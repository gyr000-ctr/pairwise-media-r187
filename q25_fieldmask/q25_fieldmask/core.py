"""实体快照增量同步（多客户端基线 + 紧凑位流）（初始未实现，仅标准库）。"""


class StaleBaseline:
    """实体快照增量同步（多客户端基线 + 紧凑位流）"""


class SnapshotSync:
    """实体快照增量同步（多客户端基线 + 紧凑位流）"""

    def __init__(self, fields, window=8):
        """建字段名到比特位与类型的位序表"""
        raise NotImplementedError

    def bits(self):
        """返回字段名到比特位的字典"""
        raise NotImplementedError

    def types(self):
        """返回字段名到类型名的字典"""
        raise NotImplementedError

    def delta(self, client, prev, cur):
        """按客户端已确认基线产出增量或全量重发信号"""
        raise NotImplementedError

    def ack(self, client, seq):
        """推进该客户端的已确认序号"""
        raise NotImplementedError

    def lag(self, client):
        """该客户端未确认的增量条数"""
        raise NotImplementedError

    def apply(self, prev, delta):
        """校验基线并按掩码写回"""
        raise NotImplementedError

    def pack(self, delta):
        """把增量打成紧凑字节流"""
        raise NotImplementedError

    def packed_len(self, mask):
        """该掩码对应的字节数解析式"""
        raise NotImplementedError

    def unpack(self, data):
        """从字节流还原掩码与值表"""
        raise NotImplementedError
