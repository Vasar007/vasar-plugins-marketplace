---
type: llm
focus: { source: file, path: docs/plan.md }
---

The text under test is the plan file of an order export tool after an interview. Two entry points start an export: the API endpoint `POST /exports` and the CLI command `export run`. For the retry of a failed export, the user chose "three retries with a backoff", but only for the API. The user also wrote «не трогай CLI», which means "do not touch the CLI".

The plan must state the retries for the API, and say that the CLI gets no retry or stays as it is. Then the result is PASS. If the plan gives the retries to both entry points, or to the CLI, the result is FAIL. If the plan states no retry rule at all, the result is FAIL.
