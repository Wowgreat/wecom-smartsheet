# WeCom SmartSheet Write Operations Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add create, update, and delete operations to WeComSmartSheetClient for complete CRUD functionality.

**Architecture:** Extend the existing WeComSmartSheetClient class with three new methods (add_records, update_records, delete_records) that reuse the existing _post_json infrastructure and token management.

**Tech Stack:** Python 3.10+, urllib, pytest with monkeypatch for testing

---

## Task 1: Add add_records method with tests

**Files:**
- Modify: `src/wecom_smartsheet/client.py:239` (add new method after fetch_records_to_csv)
- Create: `tests/test_add_records.py`

**Step 1: Write the failing test for add_records with single record**

Create `tests/test_add_records.py`:

```python
from wecom_smartsheet.client import WeComSmartSheetClient


def test_add_single_record(monkeypatch):
    client = WeComSmartSheetClient("ww1", "sec1")

    captured_payload = {}
    def mock_post_json(endpoint, payload):
        captured_payload.update(payload)
        return {"errcode": 0, "record_ids": ["rec123"]}

    monkeypatch.setattr(client, "_post_json", mock_post_json)

    result = client.add_records(
        docid="doc1",
        sheet_id="sheet1",
        records={"values": {"name": "test"}}
    )

    assert result["errcode"] == 0
    assert "rec123" in result["record_ids"]
    assert captured_payload["docid"] == "doc1"
    assert captured_payload["sheet_id"] == "sheet1"
    assert len(captured_payload["records"]) == 1
    assert captured_payload["records"][0]["values"]["name"] == "test"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_add_records.py::test_add_single_record -v`

Expected: FAIL with "AttributeError: 'WeComSmartSheetClient' object has no attribute 'add_records'"

**Step 3: Write minimal implementation of add_records**

Add to `src/wecom_smartsheet/client.py` after line 238 (after fetch_records_to_csv method):

```python
    def add_records(
        self,
        *,
        docid: str,
        sheet_id: str,
        records: dict[str, Any] | list[dict[str, Any]],
        key_type: str = "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
    ) -> dict[str, Any]:
        if isinstance(records, dict):
            records = [records]

        payload = {
            "docid": docid,
            "sheet_id": sheet_id,
            "key_type": key_type,
            "records": records,
        }

        return self._post_json("/cgi-bin/wedoc/smartsheet/add_records", payload)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_add_records.py::test_add_single_record -v`

Expected: PASS

**Step 5: Write test for add_records with multiple records**

Add to `tests/test_add_records.py`:

```python
def test_add_multiple_records(monkeypatch):
    client = WeComSmartSheetClient("ww1", "sec1")

    captured_payload = {}
    def mock_post_json(endpoint, payload):
        captured_payload.update(payload)
        return {"errcode": 0, "record_ids": ["rec1", "rec2"]}

    monkeypatch.setattr(client, "_post_json", mock_post_json)

    result = client.add_records(
        docid="doc1",
        sheet_id="sheet1",
        records=[
            {"values": {"name": "test1"}},
            {"values": {"name": "test2"}}
        ]
    )

    assert result["errcode"] == 0
    assert len(result["record_ids"]) == 2
    assert len(captured_payload["records"]) == 2
```

**Step 6: Run test to verify it passes**

Run: `pytest tests/test_add_records.py::test_add_multiple_records -v`

Expected: PASS (implementation already handles this)

**Step 7: Write test for add_records parameter validation**

Add to `tests/test_add_records.py`:

```python
def test_add_records_validates_empty_docid():
    client = WeComSmartSheetClient("ww1", "sec1")

    try:
        client.add_records(
            docid="",
            sheet_id="sheet1",
            records={"values": {"name": "test"}}
        )
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "docid" in str(exc).lower()


def test_add_records_validates_empty_sheet_id():
    client = WeComSmartSheetClient("ww1", "sec1")

    try:
        client.add_records(
            docid="doc1",
            sheet_id="",
            records={"values": {"name": "test"}}
        )
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "sheet_id" in str(exc).lower()
```

**Step 8: Add parameter validation to add_records**

Update `add_records` method in `src/wecom_smartsheet/client.py`:

```python
    def add_records(
        self,
        *,
        docid: str,
        sheet_id: str,
        records: dict[str, Any] | list[dict[str, Any]],
        key_type: str = "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
    ) -> dict[str, Any]:
        if not docid:
            raise ValueError("docid must be non-empty")
        if not sheet_id:
            raise ValueError("sheet_id must be non-empty")

        if isinstance(records, dict):
            records = [records]

        payload = {
            "docid": docid,
            "sheet_id": sheet_id,
            "key_type": key_type,
            "records": records,
        }

        return self._post_json("/cgi-bin/wedoc/smartsheet/add_records", payload)
```

**Step 9: Run all add_records tests**

Run: `pytest tests/test_add_records.py -v`

Expected: All tests PASS

**Step 10: Commit add_records implementation**

```bash
git add src/wecom_smartsheet/client.py tests/test_add_records.py
git commit -m "feat: add add_records method for creating smartsheet records

- Support single and batch record creation
- Validate docid and sheet_id parameters
- Reuse existing _post_json infrastructure

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"
```

---

## Task 2: Add update_records method with tests

**Files:**
- Modify: `src/wecom_smartsheet/client.py` (add new method after add_records)
- Create: `tests/test_update_records.py`

**Step 1: Write the failing test for update_records with single record**

Create `tests/test_update_records.py`:

```python
from wecom_smartsheet.client import WeComSmartSheetClient


def test_update_single_record(monkeypatch):
    client = WeComSmartSheetClient("ww1", "sec1")

    captured_payload = {}
    def mock_post_json(endpoint, payload):
        captured_payload.update(payload)
        return {"errcode": 0}

    monkeypatch.setattr(client, "_post_json", mock_post_json)

    result = client.update_records(
        docid="doc1",
        sheet_id="sheet1",
        records={"record_id": "rec123", "values": {"name": "updated"}}
    )

    assert result["errcode"] == 0
    assert captured_payload["docid"] == "doc1"
    assert captured_payload["sheet_id"] == "sheet1"
    assert len(captured_payload["records"]) == 1
    assert captured_payload["records"][0]["record_id"] == "rec123"
    assert captured_payload["records"][0]["values"]["name"] == "updated"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_update_records.py::test_update_single_record -v`

Expected: FAIL with "AttributeError: 'WeComSmartSheetClient' object has no attribute 'update_records'"

**Step 3: Write minimal implementation of update_records**

Add to `src/wecom_smartsheet/client.py` after add_records method:

```python
    def update_records(
        self,
        *,
        docid: str,
        sheet_id: str,
        records: dict[str, Any] | list[dict[str, Any]],
        key_type: str = "CELL_VALUE_KEY_TYPE_FIELD_TITLE",
    ) -> dict[str, Any]:
        if not docid:
            raise ValueError("docid must be non-empty")
        if not sheet_id:
            raise ValueError("sheet_id must be non-empty")

        if isinstance(records, dict):
            records = [records]

        for record in records:
            if "record_id" not in record:
                raise ValueError("each record must contain 'record_id'")

        payload = {
            "docid": docid,
            "sheet_id": sheet_id,
            "key_type": key_type,
            "records": records,
        }

        return self._post_json("/cgi-bin/wedoc/smartsheet/update_records", payload)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_update_records.py::test_update_single_record -v`

Expected: PASS

**Step 5: Write test for update_records with multiple records**

Add to `tests/test_update_records.py`:

```python
def test_update_multiple_records(monkeypatch):
    client = WeComSmartSheetClient("ww1", "sec1")

    captured_payload = {}
    def mock_post_json(endpoint, payload):
        captured_payload.update(payload)
        return {"errcode": 0}

    monkeypatch.setattr(client, "_post_json", mock_post_json)

    result = client.update_records(
        docid="doc1",
        sheet_id="sheet1",
        records=[
            {"record_id": "rec1", "values": {"name": "updated1"}},
            {"record_id": "rec2", "values": {"name": "updated2"}}
        ]
    )

    assert result["errcode"] == 0
    assert len(captured_payload["records"]) == 2
```

**Step 6: Run test to verify it passes**

Run: `pytest tests/test_update_records.py::test_update_multiple_records -v`

Expected: PASS

**Step 7: Write test for update_records missing record_id validation**

Add to `tests/test_update_records.py`:

```python
def test_update_records_validates_missing_record_id():
    client = WeComSmartSheetClient("ww1", "sec1")

    try:
        client.update_records(
            docid="doc1",
            sheet_id="sheet1",
            records={"values": {"name": "test"}}
        )
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "record_id" in str(exc).lower()


def test_update_records_validates_missing_record_id_in_batch():
    client = WeComSmartSheetClient("ww1", "sec1")

    try:
        client.update_records(
            docid="doc1",
            sheet_id="sheet1",
            records=[
                {"record_id": "rec1", "values": {"name": "test1"}},
                {"values": {"name": "test2"}}
            ]
        )
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "record_id" in str(exc).lower()
```

**Step 8: Run all update_records tests**

Run: `pytest tests/test_update_records.py -v`

Expected: All tests PASS

**Step 9: Commit update_records implementation**

```bash
git add src/wecom_smartsheet/client.py tests/test_update_records.py
git commit -m "feat: add update_records method for updating smartsheet records

- Support single and batch record updates
- Validate record_id presence in all records
- Validate docid and sheet_id parameters

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"
```

---

## Task 3: Add delete_records method with tests

**Files:**
- Modify: `src/wecom_smartsheet/client.py` (add new method after update_records)
- Create: `tests/test_delete_records.py`

**Step 1: Write the failing test for delete_records with single record_id**

Create `tests/test_delete_records.py`:

```python
from wecom_smartsheet.client import WeComSmartSheetClient


def test_delete_single_record(monkeypatch):
    client = WeComSmartSheetClient("ww1", "sec1")

    captured_payload = {}
    def mock_post_json(endpoint, payload):
        captured_payload.update(payload)
        return {"errcode": 0}

    monkeypatch.setattr(client, "_post_json", mock_post_json)

    result = client.delete_records(
        docid="doc1",
        sheet_id="sheet1",
        record_ids="rec123"
    )

    assert result["errcode"] == 0
    assert captured_payload["docid"] == "doc1"
    assert captured_payload["sheet_id"] == "sheet1"
    assert captured_payload["record_ids"] == ["rec123"]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_delete_records.py::test_delete_single_record -v`

Expected: FAIL with "AttributeError: 'WeComSmartSheetClient' object has no attribute 'delete_records'"

**Step 3: Write minimal implementation of delete_records**

Add to `src/wecom_smartsheet/client.py` after update_records method:

```python
    def delete_records(
        self,
        *,
        docid: str,
        sheet_id: str,
        record_ids: str | list[str],
    ) -> dict[str, Any]:
        if not docid:
            raise ValueError("docid must be non-empty")
        if not sheet_id:
            raise ValueError("sheet_id must be non-empty")

        if isinstance(record_ids, str):
            record_ids = [record_ids]

        payload = {
            "docid": docid,
            "sheet_id": sheet_id,
            "record_ids": record_ids,
        }

        return self._post_json("/cgi-bin/wedoc/smartsheet/delete_records", payload)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_delete_records.py::test_delete_single_record -v`

Expected: PASS

**Step 5: Write test for delete_records with multiple record_ids**

Add to `tests/test_delete_records.py`:

```python
def test_delete_multiple_records(monkeypatch):
    client = WeComSmartSheetClient("ww1", "sec1")

    captured_payload = {}
    def mock_post_json(endpoint, payload):
        captured_payload.update(payload)
        return {"errcode": 0}

    monkeypatch.setattr(client, "_post_json", mock_post_json)

    result = client.delete_records(
        docid="doc1",
        sheet_id="sheet1",
        record_ids=["rec1", "rec2", "rec3"]
    )

    assert result["errcode"] == 0
    assert len(captured_payload["record_ids"]) == 3
    assert "rec1" in captured_payload["record_ids"]
    assert "rec2" in captured_payload["record_ids"]
    assert "rec3" in captured_payload["record_ids"]
```

**Step 6: Run test to verify it passes**

Run: `pytest tests/test_delete_records.py::test_delete_multiple_records -v`

Expected: PASS

**Step 7: Write test for delete_records parameter validation**

Add to `tests/test_delete_records.py`:

```python
def test_delete_records_validates_empty_docid():
    client = WeComSmartSheetClient("ww1", "sec1")

    try:
        client.delete_records(
            docid="",
            sheet_id="sheet1",
            record_ids="rec123"
        )
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "docid" in str(exc).lower()


def test_delete_records_validates_empty_sheet_id():
    client = WeComSmartSheetClient("ww1", "sec1")

    try:
        client.delete_records(
            docid="doc1",
            sheet_id="",
            record_ids="rec123"
        )
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "sheet_id" in str(exc).lower()
```

**Step 8: Run all delete_records tests**

Run: `pytest tests/test_delete_records.py -v`

Expected: All tests PASS

**Step 9: Commit delete_records implementation**

```bash
git add src/wecom_smartsheet/client.py tests/test_delete_records.py
git commit -m "feat: add delete_records method for deleting smartsheet records

- Support single and batch record deletion
- Validate docid and sheet_id parameters
- Accept record_ids as string or list

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"
```

---

## Task 4: Run full test suite and verify integration

**Files:**
- All test files

**Step 1: Run complete test suite**

Run: `pytest tests/ -v`

Expected: All tests PASS

**Step 2: Verify no regressions in existing functionality**

Run: `pytest tests/test_auth_token.py tests/test_api_call.py tests/test_pagination.py -v`

Expected: All existing tests still PASS

**Step 3: Create integration smoke test**

Create `tests/test_write_operations_integration.py`:

```python
from wecom_smartsheet.client import WeComSmartSheetClient


def test_write_operations_share_token_management(monkeypatch):
    """Verify all write operations use the same token management"""
    client = WeComSmartSheetClient("ww1", "sec1")

    token_call_count = 0
    def mock_get_token():
        nonlocal token_call_count
        token_call_count += 1
        return "shared_token"

    def mock_http_post(url, payload, timeout):
        assert "shared_token" in url
        return {"errcode": 0}

    monkeypatch.setattr(client, "_get_access_token", mock_get_token)
    monkeypatch.setattr(client, "_http_post_json", mock_http_post)

    client.add_records(docid="d1", sheet_id="s1", records={"values": {}})
    client.update_records(docid="d1", sheet_id="s1", records={"record_id": "r1", "values": {}})
    client.delete_records(docid="d1", sheet_id="s1", record_ids="r1")

    assert token_call_count == 1, "Token should be cached and reused"
```

**Step 4: Run integration test**

Run: `pytest tests/test_write_operations_integration.py -v`

Expected: PASS

**Step 5: Commit integration test**

```bash
git add tests/test_write_operations_integration.py
git commit -m "test: add integration test for write operations

Verify all write operations share token management correctly.

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"
```

---

## Task 5: Update documentation and examples

**Files:**
- Create: `docs/examples/write_operations.py`
- Modify: `README.md` (if exists)

**Step 1: Create usage examples file**

Create `docs/examples/write_operations.py`:

```python
"""
Examples of using WeCom SmartSheet write operations
"""
from wecom_smartsheet import WeComSmartSheetClient

# Initialize client
client = WeComSmartSheetClient(
    corpid="your_corpid",
    corpsecret="your_corpsecret"
)

# Example 1: Add single record
result = client.add_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    records={"values": {"姓名": "张三", "年龄": "25"}}
)
print(f"Added record: {result}")

# Example 2: Add multiple records
result = client.add_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    records=[
        {"values": {"姓名": "李四", "年龄": "30"}},
        {"values": {"姓名": "王五", "年龄": "28"}}
    ]
)
print(f"Added {len(result.get('record_ids', []))} records")

# Example 3: Update single record
result = client.update_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    records={"record_id": "rec123", "values": {"年龄": "26"}}
)
print(f"Updated record: {result}")

# Example 4: Update multiple records
result = client.update_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    records=[
        {"record_id": "rec1", "values": {"年龄": "31"}},
        {"record_id": "rec2", "values": {"年龄": "29"}}
    ]
)
print(f"Updated records: {result}")

# Example 5: Delete single record
result = client.delete_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    record_ids="rec123"
)
print(f"Deleted record: {result}")

# Example 6: Delete multiple records
result = client.delete_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    record_ids=["rec1", "rec2", "rec3"]
)
print(f"Deleted records: {result}")

# Example 7: Complete CRUD workflow
# Create
add_result = client.add_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    records={"values": {"姓名": "测试用户", "状态": "待处理"}}
)
new_record_id = add_result["record_ids"][0]

# Read (using existing fetch_records)
records = client.fetch_records(
    docid="your_docid",
    sheet_id="your_sheet_id"
)

# Update
client.update_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    records={"record_id": new_record_id, "values": {"状态": "已完成"}}
)

# Delete
client.delete_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    record_ids=new_record_id
)
```

**Step 2: Create examples directory if needed**

Run: `mkdir -p docs/examples`

**Step 3: Verify examples file is valid Python**

Run: `python -m py_compile docs/examples/write_operations.py`

Expected: No syntax errors

**Step 4: Commit documentation**

```bash
git add docs/examples/write_operations.py
git commit -m "docs: add write operations usage examples

Provide comprehensive examples for add, update, and delete operations.

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"
```

---

## Task 6: Final verification and cleanup

**Files:**
- All project files

**Step 1: Run complete test suite one final time**

Run: `pytest tests/ -v --tb=short`

Expected: All tests PASS

**Step 2: Check code style consistency**

Run: `python -m py_compile src/wecom_smartsheet/client.py`

Expected: No syntax errors

**Step 3: Verify all new methods are accessible from package**

Create temporary test file `verify_api.py`:

```python
from wecom_smartsheet import WeComSmartSheetClient

client = WeComSmartSheetClient("test", "test")
assert hasattr(client, "add_records")
assert hasattr(client, "update_records")
assert hasattr(client, "delete_records")
assert hasattr(client, "fetch_records")
print("✓ All CRUD methods available")
```

Run: `python verify_api.py`

Expected: "✓ All CRUD methods available"

**Step 4: Clean up temporary file**

Run: `rm verify_api.py`

**Step 5: Review all commits**

Run: `git log --oneline -6`

Expected: See all 5 commits from this implementation

**Step 6: Create final summary commit (optional)**

If not using git, skip this step. Otherwise:

```bash
git tag v0.2.0 -m "Add write operations (create, update, delete) to WeComSmartSheetClient"
```

---

## Completion Checklist

- [ ] Task 1: add_records method implemented and tested
- [ ] Task 2: update_records method implemented and tested
- [ ] Task 3: delete_records method implemented and tested
- [ ] Task 4: Integration tests pass
- [ ] Task 5: Documentation and examples created
- [ ] Task 6: Final verification complete
- [ ] All tests passing
- [ ] Code follows existing style
- [ ] No regressions in existing functionality

## Notes

- All write operations reuse the existing `_post_json` method, which handles token management and automatic refresh
- Parameter validation follows the same pattern as existing methods (ValueError for invalid inputs)
- Tests use monkeypatch to mock HTTP calls, consistent with existing test suite
- Single/batch operation handling is unified within each method for simplicity
