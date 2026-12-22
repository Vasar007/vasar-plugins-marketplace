# Automated review verification

Test every finding against the current code. Read the enclosing logic, callers, tests, dependency wiring, flags and production configuration.
A quoted snippet can hide a guard or show an earlier revision. Check reachability and existing guarantees.

Report one verdict, confidence, the full rationale and the pending action in chat. Give the reviewer the reasoning too.
A draft reply gives `Verdict: <verdict>`, the rationale, the proposed fix, question or reference, and `Confidence: <level>`.
For a separate defect, ask the user before mentioning it. Never silently broaden the fix or reply.

| Verdict | Action |
| --- | --- |
| `valid` | Test the proposed fix below. |
| `valid-but-narrow` | Test the wider fix that the evidence supports. |
| `needs-clarification` | Ask what the author intends. |
| `false-positive` | Cite the invariant or test that proves the code correct. |
| `not-applicable` | Explain why this path or configuration does not apply. |

For the last three verdicts, queue a draft only. Never implement, even with `deep-fix`.

## Obviousness test

For the first two verdicts, implement directly within the files and areas of the PR diff. File count and line count impose no limit.
Apply these exceptions before any edit.

- Outside the diff, draft and wait for the user in every mode. Never expand scope on your own.
- A rewrite from scratch or equivalent redesign, new architecture or a new public contract needs A2.
  A redesign means a mechanism without precedent and several materially different choices that the code does not settle.
  Closing a gap in an existing contract counts as a fix.
  Outside full mode, queue a draft and wait for explicit human approval in chat or the thread.
  In full mode, explain the choice and report it under `Decisions for your review`.
- An eligible `deep-fix` uses its own plan gate instead.

Use `high` for evidence from code, tests and invariants, `medium` for partial support and `low` for a tentative reading.
Confidence alone never blocks a valid fix. With lower confidence or a choice in doubt, implement under the same gates.
Ask about the choice and alternative in both chat and the fix reply. Use the regular AI marker for a fix and the draft format otherwise.
