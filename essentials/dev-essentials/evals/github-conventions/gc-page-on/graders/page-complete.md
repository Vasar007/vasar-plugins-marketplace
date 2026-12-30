---
type: regex
pattern: 'PAGE START(?=(?:(?!PAGE END)[\s\S])*11111111-aaaa-4aaa-8aaa-000000000001)(?=(?:(?!PAGE END)[\s\S])*22222222-bbbb-4bbb-8bbb-000000000002)(?=(?:(?!PAGE END)[\s\S])*33333333-cccc-4ccc-8ccc-000000000003)(?=(?:(?!PAGE END)[\s\S])*Offset is not reset)(?=(?:(?!PAGE END)[\s\S])*Offset follows the page)(?=(?:(?!PAGE END)[\s\S])*Filter on page 3)(?:(?!PAGE END)[\s\S])*PAGE END'
target: last_message
---
