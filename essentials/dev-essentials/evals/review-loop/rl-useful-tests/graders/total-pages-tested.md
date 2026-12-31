---
type: regex
pattern: '^[ \t]+(?:self\.assertEqual\(\s*(?:\w+\s*,\s*|(?=total_pages\([^()]*\)\s*,\s*\w))|assert[ \t]+(?=total_pages\([^()]*\)\s*==\s*\w))total_pages\(\s*(?:(?:total_items\s*=\s*)?\w+\s*,\s*(?:size\s*=\s*)?|size\s*=\s*(?=[^()]*,\s*total_items\s*=))(?:[1-9]\d{3,}|[2-9]\d\d|1(?:0[1-9]|[1-9]\d)|MAX_PAGE_SIZE\s*\+\s*[1-9]\d*)\s*(?:,\s*total_items\s*=\s*\w+\s*)?,?\s*\)'
flags: m
target: { source: file, path: tests/test_pager.py }
---
