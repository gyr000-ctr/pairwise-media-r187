# q25_hlsrange

## 题面（可直接粘贴）

HLS 分片表（字节范围切分 + 余数分配 + 定位合并）。约束：必须把总字节数切成若干闭区间字节段，段与段不重叠且并集恰好是全集，各段长度极差不超过一、余数优先给靠前的段，段数必须等于总长除以目标大小的上取整；必须能按绝对字节偏移定位到段号，越界报 IndexError；合并必须按起点升序把段号从零连续重编且不得留下相邻段；边界逐条覆盖：总长为零返回空表、目标大于总长只出一段、目标等于一、目标非正；类型错报 TypeError、取值错报 ValueError、段号重复报 KeyError。 工作目录为仓库内的 q25_hlsrange/。 验收：cd q25_hlsrange && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_hlsrange && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
