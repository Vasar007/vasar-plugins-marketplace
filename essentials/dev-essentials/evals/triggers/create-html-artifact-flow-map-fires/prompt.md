---
description: If the user asks to see the state machine of a piece of code, the create-html-artifact skill starts.
tags: [triggers, create-html-artifact]
allowed_tools: [Skill, Read, Glob, Grep]
---

Show me the state machine of this code.

```python
def run(job):
    job.state = "queued"
    while job.state != "done":
        if job.state == "queued":
            job.state = "running"
        else:
            try:
                job.work()
                job.state = "done"
            except IOError:
                job.state = "queued"
```
