"""近平面多边形裁剪（初始未实现，仅标准库）。"""


class PolyRing:
    """近平面多边形裁剪"""

    def __init__(self, poly):
        """建双向顶点环"""
        raise NotImplementedError

    def clip(self, pl):
        """就地裁剪并返回顶点表"""
        raise NotImplementedError

    def points(self):
        """按环序返回顶点"""
        raise NotImplementedError

    def rewrites(self):
        """上一次裁剪新建的顶点数"""
        raise NotImplementedError


def visible(poly, pl):
    """是否可见"""
    raise NotImplementedError


def area(poly):
    """三维多边形面积"""
    raise NotImplementedError
