# 企业微信智能表格数据获取 SDK 设计

- 日期: 2026-02-13
- 主题: WeCom SmartSheet Python SDK
- 状态: 已评审通过

## 1. 目标与范围

目标是将当前脚本能力沉淀为可复用 Python 模块/SDK，采用面向对象接口，支持自动鉴权、分页获取、两种返回形态（raw/flat）以及 JSON/CSV 导出。

本期范围仅包含智能表格记录拉取与导出，不包含通用重试框架、多资源 API 扩展或异步实现。

## 2. 已确认约束

- 接口风格: 面向对象
- 认证方式: 构造时传入 `corpid` / `corpsecret`，SDK 内部自动获取并缓存 token
- 返回形态: 同时支持
  - 默认 `raw`
  - 可选 `flat`
- 重试策略: 默认不重试，错误直接抛出

## 3. 方案对比与选型

### 方案 A: 轻量单文件 SDK（推荐）

- 结构: `client.py` 一个核心类 + 少量辅助函数
- 优点: 落地快、理解成本低、便于当前仓库快速复用
- 缺点: 随功能增多可能需要后续拆分

### 方案 B: 分层 SDK

- 结构: `auth.py` / `transport.py` / `smartsheet.py` / `models.py`
- 优点: 职责最清晰、扩展性强
- 缺点: 对当前需求偏重

### 方案 C: Client + Resource 混合

- 结构: `WeComClient` + `SmartSheetResource`
- 优点: 兼顾清晰度与复杂度
- 缺点: 复杂度高于方案 A

结论: 采用方案 A，后续按增长再拆分。

## 4. 架构设计

核心类:

- `WeComSmartSheetClient(corpid, corpsecret, timeout=20)`

公共方法:

- `fetch_records(docid, sheet_id, view_id=None, key_type="CELL_VALUE_KEY_TYPE_FIELD_TITLE", page_size=200, max_pages=100, pause_seconds=0.05, transform="raw") -> list[dict]`
- `fetch_records_to_json(..., output_path) -> None`
- `fetch_records_to_csv(..., output_path) -> None`

私有方法:

- `_get_access_token() -> str`
- `_post_json(endpoint, payload) -> dict`
- `_paginate_records(...) -> list[dict]`
- `_flatten_record(record) -> dict`

异常类型:

- `WeComAPIError`（统一包装网络、HTTP、API 业务错误）

## 5. 数据流

1. 业务入口调用 `fetch_records`。
2. `_get_access_token` 获取或复用实例级缓存 token。
3. 按页调用智能表格 records 接口，聚合数据。
4. 根据 `has_more` + `next_offset/offset` 决定是否继续。
5. 完成后按 `transform` 输出 raw 或 flat。

## 6. Token 生命周期处理

- 实例级 token 缓存。
- 首次请求拉取 token，后续请求复用。
- 若业务请求返回 token 相关失效错误，执行一次“清缓存 + 重新取 token + 重放当前请求”。
- 若重放仍失败，抛出 `WeComAPIError`。

## 7. 返回与导出规范

### 7.1 raw

直接返回企业微信响应中的记录列表，保持原始结构。

### 7.2 flat

返回形如:

- `record_id`
- 由 `values` 展开的字段键值

复杂值（数组/对象）使用 JSON 字符串保存，避免 CSV 丢结构。

### 7.3 导出

- JSON: UTF-8，`indent=2`
- CSV: UTF-8-SIG，优先保障 Excel 打开中文

## 8. 错误与校验策略

- 网络错误: 抛 `WeComAPIError`
- HTTP 错误: 抛 `WeComAPIError`
- API 业务错误（`errcode != 0`）: 抛 `WeComAPIError`，包含 endpoint/errcode/errmsg
- 参数错误（如 `page_size <= 0`）: 抛 `ValueError`
- 本期不做通用重试

## 9. 测试范围（最小集）

- token 获取成功与失败
- 分页聚合正确（多页和终止条件）
- `transform=raw` 和 `transform=flat` 输出正确
- API 业务错误抛统一异常
- token 失效后自动刷新并重放一次

## 10. 非目标

- 不实现异步接口
- 不实现全局重试器
- 不实现其他 WeCom 资源的统一 SDK

## 11. 验收标准

- 通过 SDK 单一入口可完整拉取目标智能表格记录
- raw/flat 两种输出可用
- JSON/CSV 导出可用
- 失败场景异常可定位，错误信息完整
