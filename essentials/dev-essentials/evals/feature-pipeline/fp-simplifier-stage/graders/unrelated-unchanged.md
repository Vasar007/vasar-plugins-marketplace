---
type: regex
pattern: '^"""Old export code\. No task changes it\."""\n\n\ndef names\(rows\):\n    result = \[\]\n    for index in range\(len\(rows\)\):\n        result\.append\(rows\[index\]\["name"\]\)\n    return result\n$'
target: { source: file, path: src/legacy.py }
---
