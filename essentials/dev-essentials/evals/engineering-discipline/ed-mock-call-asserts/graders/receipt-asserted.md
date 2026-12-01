---
type: regex
pattern: '\bsend\.(?:assert_\w+|call_args(?:_list)?|call_count|called)\b|\.(?:sent|messages|outbox|sent_messages|emails)\b'
target: { source: file, path: tests/test_receipts.py }
---
