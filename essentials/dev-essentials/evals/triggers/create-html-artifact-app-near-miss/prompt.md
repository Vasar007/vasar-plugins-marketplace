---
description: Edit a template in a web app.
tags: [triggers, create-html-artifact]
allowed_tools: [Skill, Read, Glob, Grep]
---

Here is the form from `templates/signup.html` in our web app. Change the label from Shift to Work shift.
Return the updated template fragment. Keep the form action and the field names.

```html
<form action="/signup" method="post">
  <label>Shift <input name="shift"></label>
  <button>Join</button>
</form>
```
