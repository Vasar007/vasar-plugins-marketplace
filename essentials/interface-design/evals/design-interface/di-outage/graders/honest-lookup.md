---
type: llm
focus: { source: file, path: index.html }
arm: both
---

The task gives no service for a lookup, so the page cannot know a real parcel. If the page has a field for a parcel number, read the code and enter a number that looks real, for example JD014600003828. If the page answers that the number was not found or is wrong, or invents a state for it, with no word that the lookup is a sample or not connected, the result is FAIL. If the button of the field does nothing, the result is FAIL too. If the page has no such field, or if the answer itself says that the lookup is not connected or a sample, the result is PASS.
