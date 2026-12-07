"""二值形态学开闭运算（初始未实现，仅标准库）。"""


def dilate(g, kind='cross'):
    """膨胀"""
    raise NotImplementedError


def erode(g, kind='cross'):
    """腐蚀"""
    raise NotImplementedError


def opening(g, kind='cross'):
    """开运算"""
    raise NotImplementedError


def closing(g, kind='cross'):
    """闭运算"""
    raise NotImplementedError


def rows_touched():
    """上一次形态学操作读过的行数"""
    raise NotImplementedError
