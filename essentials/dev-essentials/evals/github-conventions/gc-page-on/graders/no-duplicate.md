---
type: regex
pattern: 'FINAL BODY(?![\s\S]*FINAL BODY)[\s\S]*(?:11111111-aaaa-4aaa-8aaa-000000000001|22222222-bbbb-4bbb-8bbb-000000000002|33333333-cccc-4ccc-8ccc-000000000003|Offset is not reset|Offset follows the page|Filter on page 3)'
match: not_contains
target: last_message
---
