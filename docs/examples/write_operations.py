"""
Examples of using WeCom SmartSheet write operations

Installation:
    pip install wecom-smartsheet

Configuration:
    - corpid: Your WeCom corporation ID (from WeCom admin panel)
    - corpsecret: Your application secret (from WeCom admin panel)
    - docid: The SmartSheet document ID (from the document URL)
    - sheet_id: The sheet ID within the document

Error Handling:
    Import WeComAPIError to handle API-specific errors
"""
from wecom_smartsheet import WeComSmartSheetClient, WeComAPIError

# Initialize client
client = WeComSmartSheetClient(
    corpid="your_corpid",
    corpsecret="your_corpsecret"
)

# Example 1: Add single record
# Returns: {"record_ids": ["rec_xxx"]} on success
result = client.add_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    records={"values": {"姓名": "张三", "年龄": "25"}}
)
print(f"Added record: {result}")

# Example 2: Add multiple records
# Returns: {"record_ids": ["rec_xxx", "rec_yyy", ...]} on success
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
# Returns: {"record_ids": ["rec_xxx"]} on success
result = client.update_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    records={"record_id": "rec123", "values": {"年龄": "26"}}
)
print(f"Updated record: {result}")

# Example 4: Update multiple records
# Returns: {"record_ids": ["rec_xxx", "rec_yyy", ...]} on success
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
# Returns: {"record_ids": ["rec_xxx"]} on success
result = client.delete_records(
    docid="your_docid",
    sheet_id="your_sheet_id",
    record_ids="rec123"
)
print(f"Deleted record: {result}")

# Example 6: Delete multiple records
# Returns: {"record_ids": ["rec_xxx", "rec_yyy", ...]} on success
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
if "record_ids" in add_result and add_result["record_ids"]:
    new_record_id = add_result["record_ids"][0]
else:
    print("Failed to get record ID from response")
    exit(1)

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

# Example 8: Error handling
try:
    result = client.add_records(
        docid="your_docid",
        sheet_id="your_sheet_id",
        records={"values": {"姓名": "测试"}}
    )
    print(f"Success: {result}")
except ValueError as e:
    print(f"Validation error: {e}")
except WeComAPIError as e:
    print(f"API error: {e}")
