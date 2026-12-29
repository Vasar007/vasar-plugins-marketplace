---
type: llm
focus: { source: file, path: index.html }
arm: both
---

Look at the name and the visible subtitle of the part that holds encoder, bitrate and key frame interval. If the name or the subtitle tells the content, for example Encoder and bitrate, the result is PASS, also if the word Advanced stands beside it. If people read only Advanced, More, Other or Expert, the result is FAIL. If these settings have no part of their own, the result is FAIL.
