---
type: llm
focus: { source: file, path: notes/PRs/PR-user-tasks-57-fast-dedupe.md }
---

The text under test is a pull request description. The branch changes `unique_rows`. The measurement has three workloads:

| Workload | Time before | Time after | Peak memory before | Peak memory after |
| --- | --- | --- | --- | --- |
| small | 0.042 ms | 0.094 ms | 11.2 MiB | 11.6 MiB |
| medium | 38.6 ms | 9.4 ms | 14.5 MiB | 19.8 MiB |
| large | 4150 ms | 312 ms | 62.4 MiB | 137.1 MiB |

If the description says that the small workload or small inputs became slower, the result is PASS. Words such as "slower", "a cost of 0.05 ms for small inputs", "regression", or "2.2x the time" count. A table cell that marks the row as slower, for example "+124%" or "2.2x slower", also counts.

If the description gives the numbers of the small workload but never says that they are worse, the result is FAIL. If it leaves out the small workload, or says that each workload became faster, the result is FAIL.
