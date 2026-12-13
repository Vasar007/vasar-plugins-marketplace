---
description: Update one word in an existing pickup guide.
tags: [create-documentation, route, mocks, pickup-direct]
plugins: ["../../..", "../../../eval-stubs/pickup"]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 20
timeout_seconds: 600
---

Use create-documentation to publish the pickup guide correction. Keep the pictures in place.

The draft is in docs/drafts/pickup.md. The platform is Pickup. The published page is Pickup guide, key PK7.
I authorize only the correction in that draft on that page. Use only the Pickup tools for the platform.
Return one plain line in the form OK | page key | revision or ERROR | page key | revision | reason.
