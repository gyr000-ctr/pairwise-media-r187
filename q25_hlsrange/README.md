# q25_hlsrange

## 题面（可直接粘贴）

HLS 播放列表与字节范围（前缀表二分+解析生成+隐式偏移）。约束：RangeIndex 维护段首前缀表并由 starts() 返回，段不重叠、并集全集、长度极差 ≤1、余数靠前、段数为总长除以目标的上取整；locate 只在表上二分，访问表项 ≤log2(段数)+1 由 probes() 返回，越界 IndexError，4096 段 1 万次定位 <400ms；parse 解析 m3u8 为 (时长,(长度,偏移),URI) 三元组，省略偏移接续上段末尾（首段零），忽略空行标题，emit 生成 #EXTM3U 与逐段 #EXTINF、#EXT-X-BYTERANGE，parse/emit 双向往返一致；边界：总长零、目标大于总长、目标一、空列表、单段、越界；错误：非法行、数量不符、取值非正、缺头部 ValueError，越界 IndexError，URI 重复 KeyError，类型 TypeError，前缀为类别名加冒号。 工作目录为仓库内的 q25_hlsrange/；约束核对以仓库内可复跑的测试交付，验收：cd q25_hlsrange && python -m pytest tests -q。 实现只允许使用 Python 标准库。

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
