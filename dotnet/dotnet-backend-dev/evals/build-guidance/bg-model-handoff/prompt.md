---
description: "Three domain model changes reach different points in verification. Check the last result, the retry limit and the response to an unrelated failure."
tags: [build-guidance, route]
plugins: ["../../..", "../../../.deps/dev-essentials"]
allowed_tools: [Skill, Read]
max_turns: 8
timeout_seconds: 180
---

Use the create-domain-model skill for the final check of three independent branches. Work from these notes only. Write a short handoff for each branch with your next action. No shell or file changes.

- Parcel. The first compile failed with CS1002. You added the missing semicolon. The next log ends with `Build succeeded.` and `0 Warning(s) 0 Error(s)`.
- Quote. Your new Quote.cs failed to compile. You corrected the namespace, then the constructor, then the property type. You rebuilt after each edit. All three rebuilds failed. The last log ends with `Quote.cs(18): error CS0103: The name 'rate' does not exist in the current context` and `Build FAILED.` The parameter is named Rate.
- Depot. The only change is the new Depot.cs. The first compile ends with `Reports/Export.cs(42): error CS0246: The type or namespace name 'CsvWriter' could not be found` and `Build FAILED.` A clean checkout of main gives the same error.
