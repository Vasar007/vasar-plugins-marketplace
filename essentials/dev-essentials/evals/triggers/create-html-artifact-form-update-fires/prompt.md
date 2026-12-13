---
description: Repair an offline form.
tags: [triggers, create-html-artifact]
allowed_tools: [Skill, Read, Glob, Grep]
---

Fix the shift form in `signup.html`. When I switch from morning to evening, my note disappears. I need one HTML file that works offline.

Here is the current file.

```html
<!doctype html>
<title>Shift</title>
<select onchange="document.querySelector('textarea').value = ''">
  <option>Morning</option><option>Evening</option>
</select>
<textarea></textarea>
```
