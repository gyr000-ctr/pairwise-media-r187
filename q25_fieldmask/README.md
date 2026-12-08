# q25_fieldmask

## 题面（可直接粘贴）

联机实体快照增量（多客户端基线 + 位流 + 重发）。约束：SnapshotSync(fields, window) 的 fields 为 (名, 类型)，类型限 u8/u16/u32/i32/f64，bits()/types() 按表序；delta(client, prev, cur) 基线必是该客户端上次确认序号，达 window 返回 None 表示需全量重发而非抛错，ack 只收已发出且不回退的序号，lag 为未确认数；pack 为 ceil(字段数/8) 字节掩码加置位字段定长大端值，len(pack) 等于 packed_len(mask) 解析式，unpack(pack(d)) 还原 (掩码, 值表)；apply 写回等新快照，基线不符抛 StaleBaseline；边界：无变化、全变、空表、序零、窗口边界；错：类型/掩码/越界分 TypeError 与 ValueError，前缀类别加冒号；万次闭环<400ms。 工作目录为仓库内的 q25_fieldmask/；约束核对以仓库内可复跑的测试交付，验收：cd q25_fieldmask && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd q25_fieldmask && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：功能开发
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
