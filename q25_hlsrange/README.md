# q25_hlsrange

## 题面（可直接粘贴）

HLS 字节范围索引（累积偏移前缀表 + 二分定位 + 余数分配）。约束：切分必须维护各段首地址的累积偏移前缀表并由 starts() 返回，段与段不重叠、并集为全集、长度极差不超过一、余数给靠前的段、段数等于总长除以目标大小的上取整；定位只允许在前缀表上二分，单次定位访问表项数不得超过 log2(段数)+1 且由 probes() 返回，越界报 IndexError；4096 段索引上连续 1 万次定位总耗时不得超过 400 ms；边界逐条覆盖：总长为零返回空表、目标大于总长只出一段、目标等于一、目标非正、偏移为负或等于总长；类型错报 TypeError、取值错报 ValueError、段号重复报 KeyError。 工作目录为仓库内的 q25_hlsrange/。 验收：cd q25_hlsrange && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
