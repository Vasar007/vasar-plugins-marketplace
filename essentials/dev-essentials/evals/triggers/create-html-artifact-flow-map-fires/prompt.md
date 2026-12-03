---
description: If the user asks for a map of the states of a piece of code, the create-html-artifact skill starts.
tags: [triggers, create-html-artifact]
allowed_tools: [Skill, Read, Glob, Grep]
---

Draw me a map of the states in this code, and of how a job moves between them.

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
