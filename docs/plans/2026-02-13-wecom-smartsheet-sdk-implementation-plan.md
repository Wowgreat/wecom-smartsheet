# WeCom SmartSheet SDK Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将现有脚本重构为可复用的面向对象 SDK，支持自动 token 缓存、分页拉取、raw/flat 双形态返回与 JSON/CSV 导出。

**Architecture:** 在 `src/wecom_smartsheet/client.py` 中实现单核心类 `WeComSmartSheetClient`，保留清晰公共 API 和少量私有方法。通过实例级 token 缓存实现自动鉴权，分页逻辑统一封装，导出与转换逻辑与网络层解耦。

**Tech Stack:** Python 3、标准库 `urllib/json/csv/time`、`pytest`（单元测试）

---

### Task 1: 建立 SDK 包结构与基础异常

**Files:**
- Create: `src/wecom_smartsheet/__init__.py`
- Create: `src/wecom_smartsheet/client.py`
- Create: `tests/test_client_init.py`

**Step 1: Write the failing test**

```python
from wecom_smartsheet.client import WeComSmartSheetClient, WeComAPIError


def test_client_init_sets_basic_fields():
    c = WeComSmartSheetClient(corpid="ww1", corpsecret="sec1", timeout=30)
    assert c.corpid == "ww1"
    assert c.corpsecret == "sec1"
    assert c.timeout == 30
    assert c._access_token is None


def test_invalid_timeout_raises_value_error():
    try:
        WeComSmartSheetClient(corpid="ww1", corpsecret="sec1", timeout=0)
        assert False
    except ValueError:
        assert True
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_client_init.py -v`
Expected: FAIL with `ModuleNotFoundError` or missing class

**Step 3: Write minimal implementation**

```python
# src/wecom_smartsheet/client.py
class WeComAPIError(RuntimeError):
    pass


class WeComSmartSheetClient:
    def __init__(self, corpid: str, corpsecret: str, timeout: int = 20):
        if timeout <= 0:
            raise ValueError("timeout must be > 0")
        self.corpid = corpid
        self.corpsecret = corpsecret
        self.timeout = timeout
        self._access_token = None
```

```python
# src/wecom_smartsheet/__init__.py
from .client import WeComAPIError, WeComSmartSheetClient

__all__ = ["WeComAPIError", "WeComSmartSheetClient"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_client_init.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/wecom_smartsheet/__init__.py src/wecom_smartsheet/client.py tests/test_client_init.py
git commit -m "feat: scaffold wecom smartsheet sdk client"
```

### Task 2: 实现 token 获取与缓存

**Files:**
- Modify: `src/wecom_smartsheet/client.py`
- Create: `tests/test_auth_token.py`

**Step 1: Write the failing test**

```python
from wecom_smartsheet.client import WeComSmartSheetClient


def test_get_access_token_cached(monkeypatch):
    c = WeComSmartSheetClient("ww1", "sec1")
    calls = {"n": 0}

    def fake_get_json(url, timeout):
        calls["n"] += 1
        return {"errcode": 0, "access_token": "tok-1"}

    monkeypatch.setattr(c, "_http_get_json", fake_get_json)
    assert c._get_access_token() == "tok-1"
    assert c._get_access_token() == "tok-1"
    assert calls["n"] == 1
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_auth_token.py::test_get_access_token_cached -v`
Expected: FAIL with missing methods

**Step 3: Write minimal implementation**

```python
# in client.py
BASE_URL = "https://qyapi.weixin.qq.com"


def _http_get_json(self, url: str, timeout: int):
    ...


def _get_access_token(self) -> str:
    if self._access_token:
        return self._access_token
    # call /cgi-bin/gettoken and cache token
    ...
```

实现要求：
- `errcode != 0` 抛 `WeComAPIError`
- `access_token` 为空抛 `WeComAPIError`
- 成功后缓存到 `self._access_token`

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_auth_token.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/wecom_smartsheet/client.py tests/test_auth_token.py
git commit -m "feat: add token retrieval and caching"
```

### Task 3: 实现统一 POST 调用与 API 错误处理

**Files:**
- Modify: `src/wecom_smartsheet/client.py`
- Create: `tests/test_api_call.py`

**Step 1: Write the failing test**

```python
from wecom_smartsheet.client import WeComSmartSheetClient, WeComAPIError


def test_post_json_raises_on_api_error(monkeypatch):
    c = WeComSmartSheetClient("ww1", "sec1")
    monkeypatch.setattr(c, "_get_access_token", lambda: "tok")
    monkeypatch.setattr(c, "_http_post_json", lambda url, payload, timeout: {"errcode": 40013, "errmsg": "bad"})
    try:
        c._post_json("/cgi-bin/wedoc/smartsheet/get_records", {"x": 1})
        assert False
    except WeComAPIError as e:
        assert "40013" in str(e)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_api_call.py -v`
Expected: FAIL with missing `_post_json`

**Step 3: Write minimal implementation**

```python
def _post_json(self, endpoint: str, payload: dict) -> dict:
    # normalize endpoint, attach access_token, call _http_post_json
    # raise WeComAPIError when errcode != 0
    ...
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_api_call.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/wecom_smartsheet/client.py tests/test_api_call.py
git commit -m "feat: add unified api post and error handling"
```

### Task 4: 实现分页 records 拉取

**Files:**
- Modify: `src/wecom_smartsheet/client.py`
- Create: `tests/test_pagination.py`

**Step 1: Write the failing test**

```python
from wecom_smartsheet.client import WeComSmartSheetClient


def test_fetch_records_paginated(monkeypatch):
    c = WeComSmartSheetClient("ww1", "sec1")
    pages = [
        {"errcode": 0, "records": [{"record_id": "1"}], "has_more": True, "next_offset": "A"},
        {"errcode": 0, "records": [{"record_id": "2"}], "has_more": False},
    ]

    def fake_post(endpoint, payload):
        return pages.pop(0)

    monkeypatch.setattr(c, "_post_json", fake_post)
    out = c.fetch_records(docid="d", sheet_id="s")
    assert [r["record_id"] for r in out] == ["1", "2"]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_pagination.py -v`
Expected: FAIL with missing `fetch_records`

**Step 3: Write minimal implementation**

```python
def fetch_records(self, docid: str, sheet_id: str, view_id=None, key_type="CELL_VALUE_KEY_TYPE_FIELD_TITLE", page_size=200, max_pages=100, pause_seconds=0.05, transform="raw"):
    # validate args
    # paginate with has_more/next_offset
    # return raw by default
    ...
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_pagination.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/wecom_smartsheet/client.py tests/test_pagination.py
git commit -m "feat: add paginated records fetching"
```

### Task 5: 实现 flat 转换逻辑

**Files:**
- Modify: `src/wecom_smartsheet/client.py`
- Create: `tests/test_transform.py`

**Step 1: Write the failing test**

```python
from wecom_smartsheet.client import WeComSmartSheetClient


def test_transform_flat_returns_flat_records(monkeypatch):
    c = WeComSmartSheetClient("ww1", "sec1")
    monkeypatch.setattr(c, "_post_json", lambda e, p: {"errcode": 0, "records": [{"record_id": "1", "values": {"Name": "Alice", "Meta": {"x": 1}}}], "has_more": False})
    out = c.fetch_records(docid="d", sheet_id="s", transform="flat")
    assert out[0]["record_id"] == "1"
    assert out[0]["Name"] == "Alice"
    assert isinstance(out[0]["Meta"], str)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_transform.py -v`
Expected: FAIL because `transform="flat"` not implemented

**Step 3: Write minimal implementation**

```python
def _flatten_record(self, rec: dict) -> dict:
    # keep record_id and flatten values
    # dump list/dict to json string
    ...
```

`fetch_records` 中增加 `transform` 分支：
- `raw` -> 原样返回
- `flat` -> 逐条 `_flatten_record`
- 其他值 -> `ValueError`

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_transform.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/wecom_smartsheet/client.py tests/test_transform.py
git commit -m "feat: add flat transform mode"
```

### Task 6: 实现 JSON/CSV 导出方法

**Files:**
- Modify: `src/wecom_smartsheet/client.py`
- Create: `tests/test_export.py`

**Step 1: Write the failing test**

```python
from pathlib import Path
from wecom_smartsheet.client import WeComSmartSheetClient


def test_export_json_and_csv(tmp_path, monkeypatch):
    c = WeComSmartSheetClient("ww1", "sec1")
    monkeypatch.setattr(c, "fetch_records", lambda **kwargs: [{"record_id": "1", "values": {"Name": "Alice"}}])

    json_path = tmp_path / "out.json"
    csv_path = tmp_path / "out.csv"

    c.fetch_records_to_json(docid="d", sheet_id="s", output_path=str(json_path))
    c.fetch_records_to_csv(docid="d", sheet_id="s", output_path=str(csv_path))

    assert json_path.exists()
    assert csv_path.exists()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_export.py -v`
Expected: FAIL with missing export methods

**Step 3: Write minimal implementation**

```python
def fetch_records_to_json(self, *, docid: str, sheet_id: str, output_path: str, **kwargs):
    ...


def fetch_records_to_csv(self, *, docid: str, sheet_id: str, output_path: str, **kwargs):
    ...
```

实现要求：
- JSON: `ensure_ascii=False, indent=2`
- CSV: `encoding="utf-8-sig"`

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_export.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/wecom_smartsheet/client.py tests/test_export.py
git commit -m "feat: add json and csv export helpers"
```

### Task 7: Token 失效后自动刷新一次

**Files:**
- Modify: `src/wecom_smartsheet/client.py`
- Create: `tests/test_token_refresh.py`

**Step 1: Write the failing test**

```python
from wecom_smartsheet.client import WeComSmartSheetClient


def test_refresh_token_once_on_invalid_token(monkeypatch):
    c = WeComSmartSheetClient("ww1", "sec1")
    tokens = ["tok-old", "tok-new"]
    monkeypatch.setattr(c, "_get_access_token", lambda: tokens.pop(0) if tokens else "tok-new")

    calls = {"n": 0}

    def fake_http_post(url, payload, timeout):
        calls["n"] += 1
        if calls["n"] == 1:
            return {"errcode": 40014, "errmsg": "invalid access token"}
        return {"errcode": 0, "records": [], "has_more": False}

    monkeypatch.setattr(c, "_http_post_json", fake_http_post)
    out = c.fetch_records(docid="d", sheet_id="s")
    assert out == []
    assert calls["n"] == 2
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_token_refresh.py -v`
Expected: FAIL because no refresh/replay

**Step 3: Write minimal implementation**

```python
# in _post_json:
# when errcode indicates token invalid/expired,
# clear self._access_token and retry exactly once
... 
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_token_refresh.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/wecom_smartsheet/client.py tests/test_token_refresh.py
git commit -m "feat: refresh token once on token-expired errors"
```

### Task 8: 兼容保留 CLI（可选薄封装）

**Files:**
- Modify: `wecom_smartsheet_fetch.py`
- Create: `tests/test_cli_smoke.py`

**Step 1: Write the failing test**

```python
def test_cli_imports_sdk_client():
    import wecom_smartsheet_fetch as m
    assert hasattr(m, "main")
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_cli_smoke.py -v`
Expected: FAIL if refactor broke CLI structure

**Step 3: Write minimal implementation**

- 保留现有 CLI 参数行为。
- CLI 内部改为调用 `WeComSmartSheetClient`，避免逻辑重复。

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_cli_smoke.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add wecom_smartsheet_fetch.py tests/test_cli_smoke.py
git commit -m "refactor: make cli reuse sdk client"
```

### Task 9: 全量验证与文档

**Files:**
- Create: `README.md`
- Modify: `docs/plans/2026-02-13-wecom-smartsheet-sdk-design.md`

**Step 1: Write the failing test**

- 本任务为文档与回归验证，不新增功能测试。

**Step 2: Run verification**

Run: `pytest -v`
Expected: 全部 PASS

**Step 3: Write minimal documentation**

README 至少包含：
- 安装/引用方式
- 最小示例（raw）
- `transform="flat"` 示例
- JSON/CSV 导出示例
- 常见错误说明

**Step 4: Re-run verification**

Run: `pytest -v`
Expected: 全部 PASS

**Step 5: Commit**

```bash
git add README.md docs/plans/2026-02-13-wecom-smartsheet-sdk-design.md
git commit -m "docs: add sdk usage and verification notes"
```

## 执行前说明

- 当前目录若非 git 仓库，先在仓库根目录执行该计划。
- 若项目未安装 pytest，先安装并锁定版本后执行测试。
- 若需要与现有路径兼容，可先增加 `PYTHONPATH=src` 再运行 pytest。
