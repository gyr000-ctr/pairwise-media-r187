"""近平面多边形裁剪。

核心数据结构是一个维护 ``prev`` / ``next`` 的双向循环顶点环：

* 建环时逐点校验，坐标存入不可变的顶点节点；
* 与平面求交只在环的现有边上做局部插入（新建交点节点），
  保留顶点的坐标永远不会被重写；
* 裁剪时局部摘除位于平面外侧的顶点，环序与输入保持一致；
* 面积使用 Newell 法向量取模，得到真实三维面积。

仅依赖 Python 标准库。
"""

import math

__all__ = ["PolyRing", "visible", "area"]


class _Node:
    """双向顶点环上的一个顶点。

    坐标只在构造时赋值；裁剪过程中只改 ``prev`` / ``next`` / ``side``，
    绝不重写已保留顶点的坐标。
    """

    __slots__ = ("x", "y", "z", "prev", "next", "side")

    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.prev = None
        self.next = None
        #: 本次裁剪中该顶点相对平面的有向距离 f = a*x+b*y+c*z+d。
        self.side = 0.0


def _as_point(value):
    """把一个顶点校验为 ``(float, float, float)``。

    顶点不是三元序列、坐标不是有限实数时抛 :class:`ValueError`。
    """
    if isinstance(value, (str, bytes, bytearray)):
        raise ValueError("vertex must be a sequence of exactly three real numbers")
    try:
        coords = list(value)
    except TypeError as exc:
        raise ValueError("vertex must be a sequence of exactly three real numbers") from exc
    if len(coords) != 3:
        raise ValueError("vertex must have exactly 3 coordinates")
    result = []
    for coord in coords:
        if not isinstance(coord, (int, float)) or isinstance(coord, bool):
            raise ValueError("vertex coordinates must be real numbers")
        number = float(coord)
        if not math.isfinite(number):
            raise ValueError("vertex coordinates must be finite real numbers")
        result.append(number)
    return result[0], result[1], result[2]


def _as_plane(value):
    """校验平面四元组 ``(a, b, c, d)``（``a*x + b*y + c*z + d = 0``）。

    形状或元素类型不对抛 :class:`TypeError`；法向量 ``(a, b, c)`` 全零
    抛 :class:`ZeroDivisionError`。
    """
    try:
        coeffs = list(value)
    except TypeError as exc:
        raise TypeError(
            "plane must be a sequence of exactly four coefficients (a, b, c, d)"
        ) from exc
    if len(coeffs) != 4:
        raise TypeError(
            "plane must be a sequence of exactly four coefficients (a, b, c, d)"
        )
    a, b, c, d = coeffs
    for name, coef in zip(("a", "b", "c", "d"), coeffs):
        if not isinstance(coef, (int, float)) or isinstance(coef, bool):
            raise TypeError("plane coefficient %s must be a real number" % name)
    a, b, c, d = float(a), float(b), float(c), float(d)
    if a == 0.0 and b == 0.0 and c == 0.0:
        raise ZeroDivisionError("plane normal (a, b, c) is zero")
    return a, b, c, d


def _points_from(poly):
    """把入参规范成三元组列表；非序列多边形抛 TypeError，畸形顶点抛 ValueError。"""
    if isinstance(poly, PolyRing):
        return poly.points()
    try:
        raw = list(poly)
    except TypeError as exc:
        raise TypeError("polygon must be a sequence of vertices") from exc
    return [_as_point(vertex) for vertex in raw]


class PolyRing:
    """带 ``prev`` / ``next`` 双向循环顶点环的近平面多边形裁剪器。"""

    def __init__(self, poly):
        if isinstance(poly, PolyRing):
            vertices = poly.points()
        else:
            try:
                iterator = iter(poly)
            except TypeError as exc:
                raise TypeError("polygon must be a sequence of (x, y, z) vertices") from exc
            vertices = (_as_point(vertex) for vertex in iterator)

        nodes = [_Node(x, y, z) for x, y, z in vertices]

        count = len(nodes)
        for index, node in enumerate(nodes):
            if index == 0:
                node.prev = nodes[-1] if count else None
            else:
                node.prev = nodes[index - 1]
            if index + 1 < count:
                node.next = nodes[index + 1]
            else:
                node.next = nodes[0] if count else None

        self._head = nodes[0] if nodes else None
        #: 上一次 ``clip`` 新建的交点顶点数。
        self._new_vertices = 0

    def clip(self, pl):
        """按平面 ``pl=(a,b,c,d)`` 就地裁剪环，返回按环序排列的顶点表。

        约定有向距离 ``f = a*x+b*y+c*z+d >= 0`` 为平面内侧；恰好落在
        平面上的顶点按在内处理。裁剪结果少于三个顶点时返回空表。
        """
        a, b, c, d = _as_plane(pl)
        self._new_vertices = 0

        head = self._head
        if head is None:
            return []

        # 第一遍：计算环上每个现存顶点的有向距离。
        node = head
        while True:
            node.side = a * node.x + b * node.y + c * node.z + d
            node = node.next
            if node is head:
                break

        # 第二遍：沿原始环逐条边求交，只在严格异号的边上局部插入交点。
        # 端点贴平面（side == 0）时交点就是该端点本身，不得再插重复顶点。
        current = head
        while True:
            successor = current.next  # 始终是原始后继：插入只发生在两者之间
            su = current.side
            sv = successor.side
            if (su < 0.0 < sv) or (sv < 0.0 < su):
                t = su / (su - sv)
                hit = _Node(
                    current.x + t * (successor.x - current.x),
                    current.y + t * (successor.y - current.y),
                    current.z + t * (successor.z - current.z),
                )
                hit.side = 0.0  # 交点位于平面上，属于保留侧
                hit.prev = current
                hit.next = successor
                current.next = hit
                successor.prev = hit
                self._new_vertices += 1

            if successor is head:
                break
            current = successor

        # 第三遍：找到第一个保留顶点（side >= 0，贴平面按在内）。
        first_kept = None
        probe = head
        while True:
            if probe.side >= 0.0:
                first_kept = probe
                break
            probe = probe.next
            if probe is head:
                break

        if first_kept is None:
            self._head = None
            return []

        # 第四遍：沿环局部摘除所有外侧顶点，其余节点的坐标与环序保持不变。
        kept_count = 0
        node = first_kept
        while True:
            following = node.next  # 先保存后继，摘除时会断开当前节点
            if node.side < 0.0:
                before = node.prev
                after = node.next
                before.next = after
                after.prev = before
                node.prev = None
                node.next = None
            else:
                kept_count += 1
            node = following
            if node is first_kept:
                break

        # 少于三个顶点构不成多边形，按规约返回空表并清空环。
        if kept_count < 3:
            self._head = None
            return []

        self._head = first_kept
        return self.points()

    def points(self):
        """按当前环序返回 ``[(x, y, z), ...]``。"""
        result = []
        node = self._head
        while node is not None:
            result.append((node.x, node.y, node.z))
            node = node.next
            if node is self._head:
                break
        return result

    def rewrites(self):
        """返回上一次裁剪本次新建的顶点数（交点插入数）。"""
        return self._new_vertices


def visible(poly, pl):
    """多边形是否整体位于平面的可见侧（``f >= 0``，贴平面算可见）。"""
    a, b, c, d = _as_plane(pl)
    for x, y, z in _points_from(poly):
        if a * x + b * y + c * z + d < 0.0:
            return False
    return True


def area(poly):
    """用 Newell 法向量取模计算多边形的真实三维面积 ``0.5 * |N|``。"""
    points = _points_from(poly)
    count = len(points)
    if count < 3:
        return 0.0

    nx = 0.0
    ny = 0.0
    nz = 0.0
    for i in range(count):
        x1, y1, z1 = points[i]
        x2, y2, z2 = points[(i + 1) % count]
        # Newell 法向量的三个分量（循环求和后与 sum(p_i x p_{i+1}) 等价）。
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)

    return 0.5 * math.sqrt(nx * nx + ny * ny + nz * nz)
