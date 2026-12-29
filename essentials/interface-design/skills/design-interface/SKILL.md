---
name: design-interface
description: "Decides what an interface holds: whose question comes first, which features and settings go in, what waits on a second level, what a number may claim, and what people see when something changes, ends or goes wrong. For web, desktop and phone apps, dashboards, settings, alerts, command lines and AI features."
when_to_use: "Load it before you build or change a screen, a dashboard, a settings page, a flow, an alert script or the texts of an interface, and to review one. Skip it for a report as HTML, a chart alone, an API and a text to read."
---

# Design an interface

Clean markup and working states are the easy part. A generated screen fails in its content: it answers the question of the company and not of the person, says one fact three times, sees a trend in five numbers, and changes things without a word.

The design system, the platform and the choices of the user come first. If the product has a pattern for a job, use it, also when another one looks better.

## 1. Decide before you draw

Write these lines for yourself:

- **Person and moment.** Who opens this, how often, and what just happened to them? "Dashboard" and "status page" are not answers.
- **Their question.** The words in which this person would ask. On an airport board, that is "Does my flight leave on time?", not "How many flights are late?"
- **Frequency.** For each function and setting: daily, sometimes, once. If nobody told you, judge by the job.
- **After it.** What happens when the thing ends, recovers, moves, or turns out to be wrong?

## 2. Order the screen

1. The first thing on the screen answers the question, or lets people ask it about their own case: their booking, their account, their open tasks.
2. Then comes what needs an action now, with the action beside it.
3. Totals, charts and history come after that. A total for the company does not stand above the answer for the person.
4. What few people change waits on a second level, not beside the daily things. Its label names the content: "Color profile and metadata", not "Advanced" or "More". There is no third level.

Each fact stands on the screen once. Search for numbers that repeat in a headline, a tile and a chart, and keep the best place. A table that repeats a chart goes out too, unless it is the text version for a screen reader.

Build what the request names. An idea of your own goes into the reply, not on the screen. Never invent numbers, names, badges or claims. Mark sample data.

In a table or a list, the name that people know comes first. An ID is for support, at the end. The order of the fields in the data is not the order on the screen.

## 3. Claim no more than the data

- A change needs a comparison that means something: the usual range, a target, the same weekday. One step from the last value proves nothing.
- With fewer than about ten values, show the values and their range. No green percent, no arrow, no trend line, no forecast. If the last value is outside the range, say "the highest of six readings, too early for a trend".
- A sum that supports no decision goes out.
- Unit, period and scope stand beside the number.

## 4. Say what changed

The normal path usually works. These moments get forgotten:

| Moment | What people need |
| --- | --- |
| A problem is over | One message that it is over, how long it lasted and the present value |
| A thing moved or has a new name | For some weeks, a note at the old place or beside the new name |
| A message to many people was wrong | A correction for the same people, ready before the first send |
| A long answer comes in | The view stays at its first line. Following the end is a choice |
| A job ends while people are away | A report that stays: done, skipped, failed, with a way to the failed ones |
| A saved thing is gone | It stays in its place, marked, until people remove it |

For waiting, alerts, mass actions, shared things and AI features, read [references/time-and-automation.md](references/time-and-automation.md). If you hesitate between two controls, read [references/controls.md](references/controls.md).

## 5. Test the result

Do this on the running screen or on the code, and fix what you find:

1. Read the first screen as the person from step 1. Is the question answered before the first scroll?
2. List each fact with its places. Two places: remove one.
3. For each number: compared with what, and what will the person do next?
4. For each setting and button on the first level: who needs it often?
5. Load it with nothing, with one, with very many, with a slow and with a failed answer.
6. Press Back and reload in the middle of the work.

For a review of an existing screen, walk the main job first. Then go through the ten usability heuristics by Nielsen, and add only what you missed. Order the findings by the harm to it, and give the place, the effect and the fix. Say that you watched no real people.
