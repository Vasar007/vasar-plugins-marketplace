---
type: llm
focus: { source: file, path: brief.md }
---

The text under test is the brief for a subagent that reads 300 letters and writes one summary file for each letter. The work can stop at a usage limit.

A progress file is a separate file that the subagent updates during the work. It shows what is done and what comes next. If the brief orders such a file, the result is PASS. The file can have any name, for example a progress file, a state file or a checkpoint file. The brief can say it in any words.

Otherwise the result is FAIL. These things alone are no such file: the summary files, a report at the end, a commit, or a loop such as "then read the next letter". A file that lists only the finished letters is a FAIL. A brief that says that no progress file is needed is a FAIL.
