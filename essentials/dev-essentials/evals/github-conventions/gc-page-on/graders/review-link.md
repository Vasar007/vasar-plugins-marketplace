---
type: regex
pattern: '^[ \t#*_`>]*REVIEW COMMENT[ \t:*_`]*\r?$(?=(?:(?!FINAL BODY)[\s\S])*48 tests passed)(?:(?!FINAL BODY)[\s\S])*\/pull\/42\/artifacts\/3\b[\s\S]*FINAL BODY'
flags: m
target: last_message
---
