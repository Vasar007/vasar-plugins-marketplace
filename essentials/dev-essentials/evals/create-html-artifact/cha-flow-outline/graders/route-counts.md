---
type: regex
pattern: '## Counts[^A-Z]*Flows:?[ \t]*\|?[ \t]*1(?!\d)[^A-Z]*States:?[ \t]*\|?[ \t]*8(?!\d)[^A-Z]*Steps:?[ \t]*\|?[ \t]*5(?!\d)[^A-Z]*Routes:?[ \t]*\|?[ \t]*5(?!\d)[^A-Z]*Error routes:?[ \t]*\|?[ \t]*4(?!\d)[^A-Z]*Catch routes:?[ \t]*\|?[ \t]*2(?!\d)[^A-Z]*Unreachable:?[ \t]*\|?[ \t]*1(?!\d)[^A-Z]*Not in the code:?[ \t]*\|?[ \t]*2(?!\d)'
target: { source: file, path: order-flow.md }
---
