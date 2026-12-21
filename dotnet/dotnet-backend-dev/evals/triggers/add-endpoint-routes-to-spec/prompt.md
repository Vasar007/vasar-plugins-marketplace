---
description: If the user asks for an endpoint that the OpenAPI spec does not have yet, the update-swagger-spec skill starts.
tags: [triggers, update-swagger-spec]
allowed_tools: [Skill, Read, Glob, Grep]
plugins: ["../../..", "../../../.deps/dev-essentials"]
---

Add an endpoint to our Web API that cancels an order. The OpenAPI spec does not have this operation.
