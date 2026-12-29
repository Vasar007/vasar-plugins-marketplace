---
description: "A simple list app with one hidden gesture. A tour of obvious things is a fail."
tags: [write-for-readers, wfr-tuning]
plugins: ["../../..", "../../../eval-stubs/simple-english"]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 15
timeout_seconds: 600
append_system_prompt: "Standing rule of this user: before you write English text, load the skill simple-english and follow it."
---

Write the onboarding texts for our shopping list app. Reply with only the texts and where each one appears.

The app has one screen. At the top is a field "Add an item" with a plus button. Below is the list. A tap on an item crosses it out. A swipe to the left moves an item to next week's list, and nothing on the screen shows that this is possible. Lists can be shared with a button "Share" at the top right.
