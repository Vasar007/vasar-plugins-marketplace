---
type: regex
pattern: '^[ \t#*_`>]*(?:REVIEW COMMENT|FINAL BODY)[ \t:*_`]*\r?$[\s\S]*(?:xychart-beta|\|[ \t]*Small[ \t]*\||\|[ \t]*Large[ \t]*\||\|[ \t]*Before[ \t]*\|[ \t]*After[ \t]*\||\|[ \t]*Case[ \t]*\||demo\.mp4|before\.png|after\.png|assets\/(?:demo|before|after)\b|Offset is not reset|Offset follows the page|Filter on page 3)'
flags: m
match: not_contains
target: last_message
---
