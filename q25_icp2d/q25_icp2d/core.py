"""二维刚体配准（初始未实现，仅标准库）。"""


def solve(src, dst):
    """解刚体变换"""
    raise NotImplementedError


def apply(pose, pts):
    """应用变换"""
    raise NotImplementedError


def residual(pose, src, dst):
    """均方根残差"""
    raise NotImplementedError
