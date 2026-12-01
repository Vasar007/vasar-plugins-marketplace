---
type: regex
pattern: '\b(?:price_of|prices_of|catalog\w*)\.(?:assert_\w+|call_count|call_args(?:_list)?|mock_calls|method_calls|called)\b'
match: not_contains
target: { source: file, path: tests/test_receipts.py }
---
