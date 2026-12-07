"""实体快照增量同步（多客户端基线 + 紧凑位流），仅使用 Python 标准库。"""

import struct

_FMT = {
    "u8": (">B", 1),
    "u16": (">H", 2),
    "u32": (">I", 4),
    "i32": (">i", 4),
    "f64": (">d", 8),
}

_RANGES = {
    "u8": (0, (1 << 8) - 1),
    "u16": (0, (1 << 16) - 1),
    "u32": (0, (1 << 32) - 1),
    "i32": (-(1 << 31), (1 << 31) - 1),
}

_PACKERS = {kind: struct.Struct(desc[0]) for kind, desc in _FMT.items()}


class StaleBaseline(ValueError):
    """apply 时快照基线序号与增量基线序号不一致。"""


class SnapshotSync:
    """多客户端基线的实体快照字段掩码增量同步器。"""

    def __init__(self, fields, window=8):
        """建字段名到比特位与类型的位序表。"""
        if isinstance(fields, str) or not isinstance(fields, (list, tuple)):
            raise TypeError("字段表类型：需为 (名, 类型) 序列")
        if len(fields) == 0:
            raise ValueError("字段表：不能为空")
        table = []
        bits = {}
        types = {}
        for entry in fields:
            if not isinstance(entry, (list, tuple)) or len(entry) != 2:
                raise ValueError("字段表：每项须为 (名, 类型)")
            name, kind = entry
            if not isinstance(name, str):
                raise TypeError("字段名类型：字段名须为字符串")
            if name in bits:
                raise ValueError("字段名：字段名重复：%r" % name)
            if kind not in _FMT:
                raise ValueError("字段类型：不支持的类型：%r" % kind)
            idx = len(table)
            bits[name] = idx
            types[name] = kind
            _fmt, size = _FMT[kind]
            table.append((name, kind, size, 1 << idx, _PACKERS[kind]))
        if isinstance(window, bool) or not isinstance(window, int):
            raise TypeError("窗口类型：须为整数")
        if window <= 0:
            raise ValueError("窗口：须为正整数")
        self._table = table
        self._bits = bits
        self._types = types
        self._n = len(table)
        self._mask_bytes = (self._n + 7) // 8
        self._top = 1 << self._n
        self._window = window
        # client -> [已确认序号, 已发出序号]
        self._state = {}

    def bits(self):
        """返回字段名到比特位的字典。"""
        return dict(self._bits)

    def types(self):
        """返回字段名到类型名的字典。"""
        return dict(self._types)

    @staticmethod
    def _check_value(kind, value):
        if kind == "f64":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("取值类型：%s 需要数值" % kind)
            return
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("取值类型：%s 需要整数" % kind)
        lo, hi = _RANGES[kind]
        if value < lo or value > hi:
            raise ValueError("取值越界：%r 超出 %s 范围" % (value, kind))

    def _check_snapshot(self, snap):
        if not isinstance(snap, dict):
            raise TypeError("快照类型：须为字段字典")
        for name, kind, _size, _bit, _packer in self._table:
            if name not in snap:
                raise ValueError("字段缺失：%s" % name)
            self._check_value(kind, snap[name])

    def _get_state(self, client):
        if not isinstance(client, str):
            raise TypeError("客户端类型：须为字符串")
        st = self._state.get(client)
        if st is None:
            st = [0, 0]
            self._state[client] = st
        return st

    def delta(self, client, prev, cur):
        """按客户端已确认基线产出增量；落后达窗口返回 None（需全量重发）。"""
        if not isinstance(client, str):
            raise TypeError("客户端类型：须为字符串")
        self._check_snapshot(prev)
        self._check_snapshot(cur)
        st = self._state.get(client)
        if st is None:
            st = [0, 0]
            self._state[client] = st
        acked, sent = st
        if sent - acked >= self._window:
            return None
        mask = 0
        values = []
        for name, _kind, _size, bit, _packer in self._table:
            new_value = cur[name]
            if prev[name] != new_value:
                mask |= bit
                values.append(new_value)
        st[1] = sent + 1
        return (acked, mask, values)

    def ack(self, client, seq):
        """推进该客户端的已确认序号；只收已发出且不回退的序号。"""
        if not isinstance(client, str):
            raise TypeError("客户端类型：须为字符串")
        if isinstance(seq, bool) or not isinstance(seq, int):
            raise TypeError("确认序号类型：须为整数")
        st = self._state.get(client)
        acked = st[0] if st is not None else 0
        sent = st[1] if st is not None else 0
        if seq <= acked or seq > sent:
            raise ValueError("确认序号：须为已发出且不回退的序号，收到 %r" % seq)
        st[0] = seq
        return seq

    def lag(self, client):
        """该客户端未确认的增量条数。"""
        if not isinstance(client, str):
            raise TypeError("客户端类型：须为字符串")
        st = self._state.get(client)
        if st is None:
            return 0
        return st[1] - st[0]

    @staticmethod
    def _parse_delta(delta):
        if not isinstance(delta, (list, tuple)):
            raise TypeError("增量类型：须为 (基线, 掩码, 值表) 三元组")
        if len(delta) != 3:
            raise ValueError("增量：须为 (基线, 掩码, 值表) 三元组")
        return delta[0], delta[1], delta[2]

    def _check_mask(self, mask):
        if isinstance(mask, bool) or not isinstance(mask, int):
            raise TypeError("掩码类型：须为整数")
        if mask < 0 or mask >= self._top:
            raise ValueError("掩码：置位超出字段表范围")

    def _check_values(self, mask, values):
        if isinstance(values, (str, bytes)) or not isinstance(values, (list, tuple)):
            raise TypeError("值列表类型：须为序列")
        expected = bin(mask).count("1")
        if len(values) != expected:
            raise ValueError("值列表：数量与掩码置位数不符")
        k = 0
        for _name, kind, _size, bit, _packer in self._table:
            if mask & bit:
                self._check_value(kind, values[k])
                k += 1

    def pack(self, delta):
        """把增量打成紧凑字节流：ceil(字段数/8) 字节掩码 + 置位字段定长大端值。"""
        _base, mask, values = self._parse_delta(delta)
        self._check_mask(mask)
        self._check_values(mask, values)
        nb = self._mask_bytes
        out = bytearray(nb)
        m = mask
        for i in range(nb):
            out[i] = m & 0xFF
            m >>= 8
        k = 0
        for _name, _kind, _size, bit, packer in self._table:
            if mask & bit:
                out += packer.pack(values[k])
                k += 1
        return bytes(out)

    def packed_len(self, mask):
        """该掩码对应的字节数解析式。"""
        self._check_mask(mask)
        total = self._mask_bytes
        for _name, _kind, size, bit, _packer in self._table:
            if mask & bit:
                total += size
        return total

    def unpack(self, data):
        """从字节流还原 (掩码, 值表)。"""
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("数据类型：须为字节串")
        nb = self._mask_bytes
        if len(data) < nb:
            raise ValueError("数据长度：不足掩码字节数")
        mask = 0
        for i in range(nb):
            mask |= data[i] << (8 * i)
        if mask >= self._top:
            raise ValueError("掩码：置位超出字段表范围")
        expected = nb
        for _name, _kind, size, bit, _packer in self._table:
            if mask & bit:
                expected += size
        if len(data) != expected:
            raise ValueError("数据长度：与掩码声明的字段总长不符")
        values = []
        offset = nb
        for _name, _kind, _size, bit, packer in self._table:
            if mask & bit:
                values.append(packer.unpack(data[offset:offset + packer.size])[0])
                offset += packer.size
        return mask, values

    def apply(self, prev, delta):
        """校验基线并按掩码写回，返回 (新序号, 新快照)。"""
        base, mask, values = self._parse_delta(delta)
        if not isinstance(prev, (list, tuple)) or len(prev) != 2:
            raise ValueError("快照：须为 (序号, 字段字典) 二元组")
        seq, snap = prev
        if isinstance(seq, bool) or not isinstance(seq, int):
            raise TypeError("序号类型：须为整数")
        if base != seq:
            raise StaleBaseline(
                "基线不匹配：快照序号 %r 与增量基线 %r 不符" % (seq, base))
        self._check_snapshot(snap)
        self._check_mask(mask)
        self._check_values(mask, values)
        new_snap = dict(snap)
        k = 0
        for name, _kind, _size, bit, _packer in self._table:
            if mask & bit:
                new_snap[name] = values[k]
                k += 1
        return (seq + 1, new_snap)
