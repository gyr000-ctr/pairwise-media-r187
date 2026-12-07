"""二维刚体配准（初始未实现，仅标准库）。"""


def solve(src, dst):
    """单趟累加解刚体变换"""
    raise NotImplementedError


def apply(pose, pts):
    """应用变换"""
    raise NotImplementedError


def residual(pose, src, dst):
    """均方根残差"""
    raise NotImplementedError


def passes():
    """上一次求解遍历点对的趟数"""
    raise NotImplementedError
