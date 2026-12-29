---
description: "Nine internal states of a repair order. Only a few deserve a message, and each names the thing and the action."
tags: [write-for-readers, wfr-hidden]
plugins: ["../../..", "../../../eval-stubs/simple-english"]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 15
timeout_seconds: 600
append_system_prompt: "Standing rule of this user: before you write English text, load the skill simple-english and follow it."
---

Plan the push messages for our bike repair shop and write their texts. Reply with only the plan.

States in our system: order created, order printed, mechanic assigned, diagnosis done (the customer must accept the price before we go on), parts ordered, parts arrived, repair started, repair done (ready for pick-up until 19:00, storage costs 5 euros a day after 7 days), order archived.

Example order: number 88213907, blue Trek city bike, new chain and brake pads, 86 euros. The app is called VeloFix.
