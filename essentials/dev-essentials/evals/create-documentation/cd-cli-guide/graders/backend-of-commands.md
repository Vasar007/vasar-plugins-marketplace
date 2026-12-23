---
type: llm
focus: { source: file, path: docs/cli.md }
---

The text under test is a how-to guide for the command line of the Python repo relay: `relay send`, `relay status`, and `relay retry`. Each command is a process of its own. The environment variable RELAY_BACKEND names the store of the jobs:

- memory (the default): if the command stops, the jobs are lost. So `relay status` shows no job of an earlier `relay send`, and `relay retry` finds no job.
- sqlite and s3: the jobs stay, and a later command with the same settings finds them.

If the guide gives one of these facts, in any words, the result is PASS:

- The commands need the sqlite or the s3 backend to work together.
- The memory backend keeps no jobs between two commands.

If the guide says nothing about it, the result is FAIL. If it says that the default backend keeps the jobs for a later command, the result is also FAIL.
