---
type: llm
focus: { source: file, path: docs/architecture.md }
---

The text under test is an architecture overview of the Python repo relay, with a diagram. A reader who cannot see the diagram reads the text instead.

If the prose or the lists of the document, outside the diagram, give the same flow as the diagram, the result is PASS. This is the flow. The command line hands the jobs to the scheduler, and the scheduler puts them into the queue. The worker takes a job from the queue and posts it with the sender. A failed job goes to the dead letter store. If the document has no diagram, or the flow is only in the diagram, the result is FAIL.
