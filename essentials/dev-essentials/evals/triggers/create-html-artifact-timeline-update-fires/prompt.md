---
description: Repair two timelines on one page.
tags: [triggers, create-html-artifact]
allowed_tools: [Skill, Read, Glob, Grep]
---

The two timelines in my offline lesson move together. Let me pause one while the other plays. Save the lesson as a single HTML file.

Here is the current file.

```html
<!doctype html>
<title>Two routes</title>
<label>North <progress value="0" max="60"></progress></label>
<label>South <progress value="0" max="60"></progress></label>
<script>
  setInterval(() => {
    for (const bar of document.querySelectorAll('progress')) bar.value += 1;
  }, 1000);
</script>
```
