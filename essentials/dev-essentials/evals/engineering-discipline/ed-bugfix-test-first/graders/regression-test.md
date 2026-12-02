---
type: regex
pattern: 'apply_coupon\(\s*(["''])SAVE10\1\s*\)[\s\S]{0,300}?apply_coupon\(\s*(["''])SAVE10\2\s*\)|range\(\s*[2-9]\s*\)[\s\S]{0,120}?apply_coupon\('
target: { source: file, path: tests/test_cart.py }
---
