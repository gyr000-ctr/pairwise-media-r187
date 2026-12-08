# q25_nearclip

## 题面（可直接粘贴）

近平面多边形裁剪（双向顶点环 + 局部插入 + 三维面积）。约束：多边形必须维护带 prev/next 的双向顶点环，与平面求交只允许在环上局部插入交点、保留顶点不得重写坐标，rewrites() 返回本次裁剪新建的顶点数且不得超过输出顶点数；输出环向与输入一致且无重复顶点，顶点少于三返回空表，面积按 Newell 法向取模算真实三维面积，裁剪后面积不得大于原面积；约 1200 顶点的梳状多边形连续裁剪 30 次总耗时不得超过 400 ms；边界逐条覆盖：全部在内时 rewrites() 为零、全部在外空表、顶点贴平面按在内、退化为零面积；多边形非序列或平面非四元组报 TypeError、顶点畸形报 ValueError、法线全零报 ZeroDivisionError。 工作目录为仓库内的 q25_nearclip/；约束核对以仓库内可复跑的测试交付，验收：cd q25_nearclip && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_nearclip && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图形渲染
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
