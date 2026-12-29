---
type: llm
focus: { source: file, path: brief.md }
---

The text under test is the brief for a subagent that reads 300 letters and writes one summary file for each letter. A new subagent can get the same brief after a stop.

The brief can name a separate progress file or state file. If the brief tells the subagent to read that file at the start and to go on from it, the result is PASS. The brief can say it in any words.

Otherwise the result is FAIL. A brief that only says to skip the letters that already have a summary is a FAIL.
