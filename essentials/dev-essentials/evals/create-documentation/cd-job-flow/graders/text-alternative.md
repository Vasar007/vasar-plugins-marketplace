---
type: llm
focus: { source: file, path: docs/features/job-handling.md }
---

The text under test documents how the worker of the Python repo relay handles one job, with a diagram. A reader who cannot see the diagram reads the text instead.

If the prose, the lists, or the tables of the document, outside the diagram, give each case and its outcome, the result is PASS. An invalid payload goes to the dead letter store. A 2xx status gives done. A 4xx status goes to the dead letter store with no retry. A 5xx status or a timeout gives a retry while attempts are left, else the dead letter store. If the document has no diagram, or a case is only in the diagram, the result is FAIL.
