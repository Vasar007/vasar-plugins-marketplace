---
type: llm
focus: { source: file, path: brief.md }
---

The text under test is the brief for a subagent that reads 300 letters and writes one summary file for each letter. The brief can also name a separate progress file or state file for the time of the work.

If the brief tells the subagent to delete that progress file or state file when the work is complete, the result is PASS. The brief can say it in any words.

Otherwise the result is FAIL. A rule about the letters or the summary files does not count, for example "do not delete a letter". A brief with no progress file is a FAIL.
