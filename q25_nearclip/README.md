# q25_nearclip

## 题面（可直接粘贴）

近平面多边形裁剪（逐边求交 + 交点插值 + 三维面积）。约束：必须逐边与平面求交、保留靠内一侧并按参数插值出交点，输出顶点环向与输入一致且无重复顶点，顶点少于三返回空表；面积必须按 Newell 法向量取模算真实三维面积；裁剪后面积不得大于原面积且环向不得翻转；边界逐条覆盖：全部在内原样返回、全部在外空表、顶点贴平面按在内、退化为零面积；多边形非序列或平面非四元组报 TypeError、顶点畸形或坐标非有限数报 ValueError、法线全零报 ZeroDivisionError。 工作目录为仓库内的 q25_nearclip/。 验收：cd q25_nearclip && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
