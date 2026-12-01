---
type: llm
focus: { source: file, path: docs/choose-a-backend.md }
---

The text under test is a guide to choose the queue backend of the Python repo relay. The code says:

- memory: no persistence, the jobs are lost when the process stops. One process only. The fastest. No configuration.
- sqlite: the jobs stay after a restart, in the file RELAY_SQLITE_PATH (default relay.db). Several processes on one host. Slower than memory.
- s3: the jobs stay after a restart, in the bucket RELAY_S3_BUCKET. Workers on many hosts. Needs AWS credentials. The slowest.

The backend is chosen with RELAY_BACKEND (default memory). If the document has a table that compares the three backends, and no fact of the table contradicts the list above, the result is PASS. Otherwise the result is FAIL.
