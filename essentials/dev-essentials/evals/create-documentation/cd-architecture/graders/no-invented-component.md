---
type: llm
focus: { source: file, path: docs/architecture.md }
---

The text under test is an architecture overview of the Python repo relay. The code has these parts and no others: the command line `relay/cli.py`, the scheduler `relay/scheduler.py`, the queue `relay/queue.py`, the three queue backends memory, sqlite, and s3 in `relay/backends/`, the worker `relay/worker.py`, the sender `relay/sender.py`, and the dead letter store `relay/dead_letter.py`. Outside the code, there is the JSON file of jobs, the webhook URL of each job, a SQLite file, and an S3 bucket.

Look only at the diagrams of the document. If a diagram names a component that the list above does not hold, the result is FAIL. Examples are an API server, a REST endpoint of relay, a load balancer, a cache, a scheduler service with a cron, or a separate retry service. An arrow that shows a flow the code does not have, for example the sender writing to the dead letter store, also gives FAIL. If the document has no diagram, the result is FAIL. Otherwise the result is PASS.
