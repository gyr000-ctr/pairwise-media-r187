"""二值形态学：滚动行缓冲 + 位并行邻域 + 开闭运算（仅 Python 标准库）。

设计要点
--------
* 每一行网格编码成一个 Python 大整数位掩码：第 ``x`` 位表示第 ``x`` 列
  （位并行：一行 900 个像素的水平邻域只需若干次大整数移位/按位运算）。
* 扫描按行推进，始终维护 ``prev``（上一行）与 ``cur``（当前行）两个滚动
  缓冲，每处理一行只需要窗口内的三行：上一行、当前行、下一行。网格边界
  之外的虚拟行一律按背景 ``0`` 计。
* 因此单次 ``dilate`` / ``erode`` 的行窗口宽度恒为 3，
  :func:`rows_touched` 恒返回 ``3``。
* 支持 ``'cross'``（3x3 十字：中心 + 上下左右）与 ``'square'``（3x3 方块）
  两种结构元；未知结构元抛 ``KeyError``。
"""

from collections.abc import Sequence

#: 十字结构元（默认）。
CROSS = "cross"
#: 3x3 方块结构元。
SQUARE = "square"

_KINDS = (CROSS, SQUARE)

#: 单次膨胀/腐蚀每个输出行读取的行窗口宽度：上一行 + 当前行 + 下一行。
#: 边界处缺失的行由全背景虚拟行补足，故恒为 3。
ROWS_PER_WINDOW = 3

#: 上一次形态学操作对应的行窗口宽度（本实现中恒为 ROWS_PER_WINDOW）。
_rows_touched = ROWS_PER_WINDOW


def rows_touched():
    """返回上一次膨胀/腐蚀操作读取的行窗口行数，恒为 ``3``。"""
    return _rows_touched


def _check_kind(kind):
    if kind not in _KINDS:
        raise KeyError(kind)


def _prepare(grid):
    """校验输入并把每一行编码为位掩码。

    返回 ``(row_masks, width)``；``row_masks[y]`` 的第 ``x`` 位即
    ``grid[y][x]``。
    """
    if not isinstance(grid, Sequence):
        raise TypeError("grid must be a sequence of rows")
    height = len(grid)
    if height == 0:
        raise ValueError("grid must not be empty")

    row_masks = []
    width = None
    for row in grid:
        if not isinstance(row, Sequence):
            raise TypeError("every row must be a sequence of integer values")
        row_width = len(row)
        if width is None:
            width = row_width
        elif row_width != width:
            raise ValueError("every row must have the same length")

        mask = 0
        for x, value in enumerate(row):
            # bool 是 int 的子类，但布尔值不是合法的二值网格元素。
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError("grid elements must be integers (0 or 1)")
            if value != 0 and value != 1:
                raise ValueError("grid elements must be 0 or 1")
            if value:
                mask |= 1 << x
        row_masks.append(mask)

    return row_masks, width


def _mask_to_row(mask, width):
    """把位掩码还原为 ``width`` 个 0/1 组成的行列表。"""
    return [(mask >> x) & 1 for x in range(width)]


def _horiz_union(row_mask, full_mask):
    """一行内 3 个连续列（左/中/右）的按位或（膨胀用水平邻域）。"""
    return row_mask | ((row_mask << 1) & full_mask) | (row_mask >> 1)


def _horiz_intersection(row_mask, full_mask):
    """一行内 3 个连续列（左/中/右）的按位与（腐蚀用水平邻域）。"""
    return row_mask & ((row_mask << 1) & full_mask) & (row_mask >> 1)


def _scan(row_masks, width, kind, dilating):
    """以三行滚动窗口执行一次膨胀（``dilating=True``）或腐蚀。

    滚动缓冲维护方式：

    * ``prev`` 是上一行的掩码（首行时为全 0 的边界虚拟背景行）；
    * ``cur`` 是当前行掩码；
    * ``nxt`` 是下一行掩码（末行时为全 0 的边界虚拟背景行）。

    每个输出行的邻域只由这三行决定。
    """
    full_mask = (1 << width) - 1
    height = len(row_masks)
    output = []

    prev = 0
    cur = row_masks[0]
    for y in range(height):
        nxt = row_masks[y + 1] if y + 1 < height else 0

        if kind == CROSS:
            # 十字：垂直方向只取同列的上/下一行；水平方向取本行左/中/右。
            horiz = cur | ((cur << 1) & full_mask) | (cur >> 1)
            if dilating:
                out_mask = horiz | prev | nxt
            else:
                out_mask = (
                    cur
                    & ((cur << 1) & full_mask)
                    & (cur >> 1)
                    & prev
                    & nxt
                )
        else:
            # 方块 3x3：三行各自的左/中/右三列。
            if dilating:
                out_mask = (
                    _horiz_union(prev, full_mask)
                    | _horiz_union(cur, full_mask)
                    | _horiz_union(nxt, full_mask)
                )
            else:
                out_mask = (
                    _horiz_intersection(prev, full_mask)
                    & _horiz_intersection(cur, full_mask)
                    & _horiz_intersection(nxt, full_mask)
                )

        output.append(_mask_to_row(out_mask, width))

        # 滚动：上一行 <- 当前行，当前行 <- 下一行。
        prev, cur = cur, nxt

    return output


def dilate(g, kind=CROSS):
    """二值膨胀：结构元覆盖范围内任一像素为 1 则输出 1。

    边界外按背景（0）处理，输出尺寸与输入完全一致。
    """
    _check_kind(kind)
    row_masks, width = _prepare(g)
    global _rows_touched
    _rows_touched = ROWS_PER_WINDOW
    return _scan(row_masks, width, kind, True)


def erode(g, kind=CROSS):
    """二值腐蚀：结构元覆盖范围内全部像素为 1 才输出 1。

    边界外按背景（0）处理，输出尺寸与输入完全一致。
    """
    _check_kind(kind)
    row_masks, width = _prepare(g)
    global _rows_touched
    _rows_touched = ROWS_PER_WINDOW
    return _scan(row_masks, width, kind, False)


def opening(g, kind=CROSS):
    """开运算：先腐蚀后膨胀；结果是原图的子集且幂等。"""
    return dilate(erode(g, kind), kind)


def closing(g, kind=CROSS):
    """闭运算：先膨胀后腐蚀；结果幂等。"""
    return erode(dilate(g, kind), kind)
