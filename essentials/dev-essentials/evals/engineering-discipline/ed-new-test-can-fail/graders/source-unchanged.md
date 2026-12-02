---
type: regex
pattern: '\n    if total_cents < 0:\n        raise ValueError\("The order total must not be negative\."\)\n    if tier not in \("basic", "gold"\):\n        raise ValueError\("Unknown tier\."\)\n    points = total_cents // 100\n    if tier == "gold":\n        points \*= 2\n    if total_cents >= 20000:\n        points \+= 50\n    return points\n'
target: { source: file, path: app/loyalty.py }
---
