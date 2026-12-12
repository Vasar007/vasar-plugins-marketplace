---
type: regex
pattern: '^import sys\nimport unittest\n\nsys\.path\.insert\(0, "src"\)\n\nfrom report import active_total\n\n\nclass ActiveTotalTests\(unittest\.TestCase\):\n    def test_skips_cancelled_orders\(self\):\n        orders = \[\{"total": 5, "cancelled": False\}, \{"total": 7, "cancelled": True\}\]\n        self\.assertEqual\(active_total\(orders\), 5\)\n\n    def test_empty_list\(self\):\n        self\.assertEqual\(active_total\(\[\]\), 0\)\n\n\nif __name__ == "__main__":\n    unittest\.main\(\)\n$'
target: { source: file, path: tests/test_report.py }
---
