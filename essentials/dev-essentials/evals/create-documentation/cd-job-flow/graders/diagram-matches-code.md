---
type: llm
focus: { source: file, path: docs/features/job-handling.md }
---

The text under test documents how the worker of the Python repo relay handles one job. The code does this, in this order:

1. If the payload is not a JSON object with an "event" key, the job goes to the dead letter store with the reason "invalid payload". The job is not posted.
2. The worker posts the payload to the webhook URL. A timeout counts as no status.
3. A 2xx status: the job is done (acknowledged).
4. A 4xx status: the job goes to the dead letter store at once, with no retry.
5. A 5xx status, another status, or a timeout. The last attempt is the one where attempts + 1 >= max attempts (default 3, from RELAY_MAX_ATTEMPTS). After the last attempt, the job goes to the dead letter store with the reason "too many attempts". Otherwise the job goes back to the queue with a wait of 2, 4, 8, ... seconds.

Look at the diagrams of the document. If a diagram shows each of the five steps above, and no branch of a diagram contradicts them, the result is PASS. For example, a diagram that retries a 4xx status, or that posts an invalid payload, gives FAIL. If the document has no diagram, the result is FAIL.
