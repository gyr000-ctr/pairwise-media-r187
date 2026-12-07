# q25_fieldmask

## 题面（可直接粘贴）

联机实体快照增量（字段表+基线序号+位掩码）。约束：SnapshotSync 按固定字段表建字段名到位序字典并由 bits() 返回，位序即字段表序；delta(base_seq, prev, cur) 以基线序号与前后两帧完整字段值产出 (基线序号, 掩码, 值列表)，未变化位零、值列表按位序升序、每字段至多打包一次且长度等于置位数，任一状态缺字段报错；apply(prev, delta) 的 prev 为 (序号, 字段值) 快照，基线不符报 StaleBaseline（ValueError 子类），置位写回、未置位保持旧值，返回序号加一快照；16 字段 1 万次 delta+apply 须 <400ms；边界：无变化、全字段变化、空字段表、缺字段、序号零、掩码上界；错误：字段表/快照/掩码/增量/值列表类型 TypeError，空字段表、重复字段、缺字段、掩码越界、值列表长度不符 ValueError，前缀为类别名加冒号。 工作目录为仓库内的 q25_fieldmask/。 验收：cd q25_fieldmask && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
