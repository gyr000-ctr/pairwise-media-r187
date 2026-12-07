"""二维刚体配准：单趟质心/协方差累加 + 2D Kabsch + RMS 残差（仅标准库）。"""

import math
from collections.abc import Sequence

# 每次 solve 只在点对序列上走一趟，passes() 恒返回 1。
_PASSES = 1


def _is_sequence(obj):
    """点集必须是序列（字符串/字节不算点集）。"""
    return isinstance(obj, Sequence) and not isinstance(obj, (str, bytes, bytearray))


def _require_point_set(pts):
    if not _is_sequence(pts):
        raise TypeError("point set must be a sequence of 2D points, got %r" % type(pts))
    return pts


def _require_pose(pose):
    """位姿必须是三元组 (angle_deg, tx, ty)，分量须为有限数值。"""
    if not isinstance(pose, tuple) or len(pose) != 3:
        raise TypeError("pose must be a 3-tuple (angle_deg, tx, ty), got %r" % (pose,))
    for v in pose:
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
            raise ValueError("pose components must be finite real numbers, got %r" % (v,))
    return pose


def _xy(point):
    """校验单个二维点，返回 (x, y)；坐标非法一律 ValueError。"""
    if not _is_sequence(point) or len(point) != 2:
        raise ValueError("each point must be a sequence of exactly 2 coordinates, got %r" % (point,))
    x, y = point
    if not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x):
        raise ValueError("coordinate must be a finite real number, got %r" % (x,))
    if not isinstance(y, (int, float)) or isinstance(y, bool) or not math.isfinite(y):
        raise ValueError("coordinate must be a finite real number, got %r" % (y,))
    return x, y


def solve(src, dst):
    """单趟累加解无反射刚体变换，返回 (angle_deg, tx, ty)。

    变换约定：x' = cos*x - sin*y + tx, y' = sin*x + cos*y + ty。
    点对只遍历一趟，途中同时累加两组点的质心与交叉协方差所需的全部矩。
    """
    global _PASSES
    _require_point_set(src)
    _require_point_set(dst)
    n = len(src)
    if n != len(dst) or n < 3:
        raise ValueError("need at least 3 matching point pairs, got n=%d and m=%d" % (n, len(dst)))

    # 累加器：一次遍历同时收集两组质心矩与四个交叉乘积矩。
    spx = spy = sqx = sqy = 0.0
    sxx = sxy = syx = syy = 0.0
    for p, q in zip(src, dst):
        px, py = _xy(p)
        qx, qy = _xy(q)
        spx += px
        spy += py
        sqx += qx
        sqy += qy
        sxx += px * qx
        sxy += px * qy
        syx += py * qx
        syy += py * qy

    # 任何非有限坐标都会污染累加器；非数值已在 _xy 中拦截。
    if not all(math.isfinite(v) for v in (spx, spy, sqx, sqy, sxx, sxy, syx, syy)):
        raise ValueError("coordinates must all be finite real numbers")

    inv_n = 1.0 / n
    cx = spx * inv_n
    cy = spy * inv_n
    dx = sqx * inv_n
    dy = sqy * inv_n

    # 平移修正公式：Σ(p-c)(q-d) = Σpq - (Σp)(Σq)/n，无需第二趟遍历。
    a = (sxx + syy) - (spx * sqx + spy * sqy) * inv_n
    b = (sxy - syx) - (spx * sqy - spy * sqx) * inv_n

    # 2D Kabsch：最优旋转角 θ = atan2(b, a)；协方差归零即退化，无唯一旋转。
    denom = math.hypot(a, b)
    if denom == 0.0:
        raise ZeroDivisionError("degenerate point set: rotation is undefined (zero covariance)")
    cos_t = a / denom
    sin_t = b / denom
    angle = math.degrees(math.atan2(sin_t, cos_t))

    # 源质心精确落到目标质心：t = d - R c。
    tx = dx - (cos_t * cx - sin_t * cy)
    ty = dy - (sin_t * cx + cos_t * cy)

    _PASSES = 1
    return (angle, tx, ty)


def apply(pose, pts):
    """对每个点施加位姿对应的刚体变换，返回新点列表。"""
    _require_pose(pose)
    _require_point_set(pts)
    angle, tx, ty = pose
    r = math.radians(angle)
    c = math.cos(r)
    s = math.sin(r)
    out = []
    for point in pts:
        x, y = _xy(point)
        out.append((c * x - s * y + tx, s * x + c * y + ty))
    return out


def residual(pose, src, dst):
    """均方根距离残差：sqrt(mean(|R p + t - q|^2))。"""
    _require_pose(pose)
    _require_point_set(src)
    _require_point_set(dst)
    n = len(src)
    if n != len(dst) or n == 0:
        raise ValueError("need equal-length, non-empty point sets, got n=%d and m=%d" % (n, len(dst)))
    angle, tx, ty = pose
    r = math.radians(angle)
    c = math.cos(r)
    s = math.sin(r)
    total = 0.0
    for p, q in zip(src, dst):
        px, py = _xy(p)
        qx, qy = _xy(q)
        ex = c * px - s * py + tx - qx
        ey = s * px + c * py + ty - qy
        total += ex * ex + ey * ey
    return math.sqrt(total / n)


def passes():
    """上一次求解遍历点对的趟数，单趟累加器实现，恒为 1。"""
    return _PASSES
