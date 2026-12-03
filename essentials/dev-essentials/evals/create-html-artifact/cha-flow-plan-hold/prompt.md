---
description: A plan view of a change of a job with states and routes. The file must hold each step and each acceptance criterion. No part of the code flow map recipe can appear in it, because the request asks for a plan view.
tags: [create-html-artifact, route]
allowed_tools: [Skill, Read, Glob, Grep, Write]
max_turns: 40
timeout_seconds: 900
---

Render this implementation plan as an HTML plan view for my review before I approve it. Save it as retry-plan.html.

Plan: a retry state for the publish job

The publish job has the states upload, published, and upload-failed. Today, the error NetworkDown goes from upload straight back to upload, with no wait. The plan adds the state wait-retry between them.

Steps:

- S1 src/jobs/publish.ts: add the state wait-retry with the step sleep-backoff.
- S2 src/jobs/publish.ts: route NetworkDown from upload to wait-retry.
- S3 src/jobs/publish.ts: after three tries, route wait-retry to upload-failed.
- S4 tests/publish.test.ts: add a test for each new route.

Acceptance criteria:

- AC1 A network error waits 2 seconds before the next upload.
- AC2 The job ends in upload-failed after three network errors.
- AC3 QuotaExceeded still goes straight to upload-failed.

Open question: does the wait count against the job timeout?
