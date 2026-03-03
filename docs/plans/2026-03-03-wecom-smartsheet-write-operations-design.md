# 企业微信智能表格写操作功能设计

- 日期: 2026-03-03
- 主题: WeCom SmartSheet Write Operations (Create, Update, Delete)
- 状态: 已评审通过

## 1. 目标与范围

在现有的 `WeComSmartSheetClient` SDK 基础上，添加完整的写操作功能，实现对企业微信智能表格的增删改操作，形成完整的 CRUD 能力。

本期范围包含：
- 新增记录（单条/批量）
- 更新记录（单条/批量）
- 删除记录（单条/批量）

## 2. 设计约束

- 保持现有架构：扩展 `WeComSmartSheetClient` 类，不进行重构
- 接口风格：与现有读取方法保持一致
- 认证方式：复用现有的 token 管理机制
- 错误处理：复用现有的 `WeComAPIError` 异常体系
- 参数验证：与现有方法保持一致的验证策略

## 3. 方案选择

### 选定方案：扩展现有 Client 类

直接在 `WeComSmartSheetClient` 中添加新方法，保持架构简洁统一。

**优点：**
- 保持现有架构一致性
- 所有操作在同一个 client 实例中
- 共享 token 管理和错误处理逻辑
- 实现简单直接，无需重构

**其他考虑过的方案：**
- 读写分离的 Resource 模式：需要重构现有代码，增加复杂度
- 统一 Client + 操作方法分组：方法数量过多

## 4. API 设计

### 4.1 新增记录

```python
def add_records(
    self,
    *,
    docid: str,
    sheet_id: str,
    records: dict[str, Any] | list[dict[str, Any]],
    key_type: str = "CELL_VALUE_KEY_TYPE_FIELD_TITLE"
) -> dict[str, Any]:
    """
    新增一条或多条记录到智能表格

    Args:
        docid: 文档 ID
        sheet_id: 工作表 ID
        records: 单条记录（dict）或多条记录（list[dict]）
        key_type: 字段键类型

    Returns:
        API 响应，包含新增记录的 record_ids

    Raises:
        ValueError: 参数验证失败
        WeComAPIError: API 调用失败
    """
```

**记录格式：**
```python
{
    "values": {
        "字段名1": "值1",
        "字段名2": "值2"
    }
}
```

### 4.2 更新记录

```python
def update_records(
    self,
    *,
    docid: str,
    sheet_id: str,
    records: dict[str, Any] | list[dict[str, Any]],
    key_type: str = "CELL_VALUE_KEY_TYPE_FIELD_TITLE"
) -> dict[str, Any]:
    """
    更新一条或多条记录

    Args:
        docid: 文档 ID
        sheet_id: 工作表 ID
        records: 单条记录（dict）或多条记录（list[dict]），必须包含 record_id
        key_type: 字段键类型

    Returns:
        API 响应

    Raises:
        ValueError: 参数验证失败（如缺少 record_id）
        WeComAPIError: API 调用失败
    """
```

**记录格式：**
```python
{
    "record_id": "xxx",
    "values": {
        "字段名1": "新值1"
    }
}
```

### 4.3 删除记录

```python
def delete_records(
    self,
    *,
    docid: str,
    sheet_id: str,
    record_ids: str | list[str]
) -> dict[str, Any]:
    """
    删除一条或多条记录

    Args:
        docid: 文档 ID
        sheet_id: 工作表 ID
        record_ids: 单个 record_id（str）或多个（list[str]）

    Returns:
        API 响应

    Raises:
        ValueError: 参数验证失败
        WeComAPIError: API 调用失败
    """
```

## 5. 企业微信 API 端点

根据企业微信智能表格 API 文档，使用以下端点：

- 新增记录：`/cgi-bin/wedoc/smartsheet/add_records`
- 更新记录：`/cgi-bin/wedoc/smartsheet/update_records`
- 删除记录：`/cgi-bin/wedoc/smartsheet/delete_records`

## 6. 数据流

### 6.1 新增记录流程

1. 验证参数（docid, sheet_id, records 格式）
2. 标准化 records 为列表格式（单条转为单元素列表）
3. 构造请求 payload
4. 调用 `_post_json()` 发送请求
5. 返回 API 响应

### 6.2 更新记录流程

1. 验证参数（docid, sheet_id, records 格式）
2. 验证每条记录包含 record_id
3. 标准化 records 为列表格式
4. 构造请求 payload
5. 调用 `_post_json()` 发送请求
6. 返回 API 响应

### 6.3 删除记录流程

1. 验证参数（docid, sheet_id, record_ids）
2. 标准化 record_ids 为列表格式
3. 构造请求 payload
4. 调用 `_post_json()` 发送请求
5. 返回 API 响应

## 7. 错误处理

复用现有的错误处理机制：

- 参数验证错误：抛出 `ValueError`
- 网络错误：抛出 `WeComAPIError`
- HTTP 错误：抛出 `WeComAPIError`
- API 业务错误（`errcode != 0`）：抛出 `WeComAPIError`
- Token 失效：自动刷新并重试一次（复用现有逻辑）

## 8. 实现细节

### 8.1 单条/批量统一处理

所有方法都支持单条和批量操作，内部统一转换为列表处理：

```python
# 标准化为列表
if isinstance(records, dict):
    records = [records]
```

### 8.2 参数验证

- `docid` 和 `sheet_id` 必须为非空字符串
- `records` 必须为 dict 或 list[dict]
- 更新操作中，每条记录必须包含 `record_id`
- `record_ids` 必须为 str 或 list[str]

### 8.3 复用现有基础设施

- Token 管理：复用 `_get_access_token()`
- HTTP 请求：复用 `_post_json()`
- 错误处理：复用现有的 token 刷新和重试逻辑

## 9. 测试范围

- 新增单条记录成功
- 新增多条记录成功
- 更新单条记录成功
- 更新多条记录成功
- 删除单条记录成功
- 删除多条记录成功
- 参数验证（缺少必需字段、格式错误）
- API 错误处理
- Token 失效后自动刷新

## 10. 使用示例

```python
from wecom_smartsheet import WeComSmartSheetClient

client = WeComSmartSheetClient(
    corpid="your_corpid",
    corpsecret="your_corpsecret"
)

# 新增单条记录
result = client.add_records(
    docid="xxx",
    sheet_id="yyy",
    records={"values": {"姓名": "张三", "年龄": "25"}}
)

# 新增多条记录
result = client.add_records(
    docid="xxx",
    sheet_id="yyy",
    records=[
        {"values": {"姓名": "李四", "年龄": "30"}},
        {"values": {"姓名": "王五", "年龄": "28"}}
    ]
)

# 更新记录
result = client.update_records(
    docid="xxx",
    sheet_id="yyy",
    records={"record_id": "zzz", "values": {"年龄": "26"}}
)

# 删除记录
result = client.delete_records(
    docid="xxx",
    sheet_id="yyy",
    record_ids="zzz"
)

# 批量删除
result = client.delete_records(
    docid="xxx",
    sheet_id="yyy",
    record_ids=["zzz1", "zzz2", "zzz3"]
)
```

## 11. 非目标

- 不实现字段管理（创建/删除字段）
- 不实现工作表管理（创建/删除工作表）
- 不实现权限管理
- 不实现异步接口
- 不实现批量操作的分批处理（由调用方控制）

## 12. 验收标准

- 可以成功新增单条和多条记录
- 可以成功更新单条和多条记录
- 可以成功删除单条和多条记录
- 参数验证正确，错误信息清晰
- 错误场景异常可定位
- 与现有读取功能共享同一个 client 实例
- 代码风格与现有代码保持一致
