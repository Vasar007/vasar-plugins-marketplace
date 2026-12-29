---
name: design-interface
description: "Decides what an interface holds: whose question comes first, which functions and settings go in, what waits on a second level, what a number may claim, and what people see when something changes, ends or goes wrong. For web, desktop and phone apps, dashboards, settings, alert scripts, command lines and AI features."
when_to_use: "Load it before you build or redesign a screen, a dashboard, a settings page, a flow, a tool that sends alerts, or the labels, messages and errors of an app, and to review one. Skip it for a small fix of style or code, a report as HTML, a chart alone, an API and a text to read."
---

# Design an interface

Clean markup and working states are the easy part. A generated screen fails in its content: it answers the question of the company and not of the person, claims more than the data, and changes things without a word.

The design system, the platform and the choices of the user come first. If the product has a pattern for a job, use it, also when another one looks better.

## 1. Decide before you draw

Write these lines for yourself:

- **Person and moment.** Who opens this, how often, and what just happened to them? "Dashboard" and "status page" are not answers.
- **Their question.** The words in which this person asks. On an airport board, that is "Does my flight leave on time?", not "How many flights are late?"
- **Frequency.** For each function and setting: daily, sometimes, once. If nobody told you, judge by the job.
- **After it.** What happens when the thing ends, recovers, moves, or turns out to be wrong?
- **Data.** Which facts and services exist, and which ones do you only mock?

## 2. Order the screen

1. The first thing on the screen answers the question, or lets people ask it about their own case: their booking, their account, their open tasks.
2. Then comes what needs an action now, with the action beside it.
3. Totals, charts and history come after that.
4. What few people change waits on a second level. Its label names the content: "Color profile and metadata", not "Advanced" or "More". An emergency control is rare and still stands in front.

A fact stands once in each view. Repeat it only where people decide or confirm, such as the amount on the pay button.

The name that people know comes first in a table or a list. A technical ID goes to the end, unless people work by that number, as with invoices. The order of the fields in the data is not the order on the screen.

**Build the whole named job and nothing beside it.** A filter, a sort, a template or an icon that serves the job is part of it. A function for another job is an idea for your reply. When you change an existing screen, no function gets lost in silence.

**Nothing pretends to work.** If no service stands behind a search or a button, do not answer "not found" and do not leave a dead button. Leave it out or say on the screen, in the words of the person, what works instead. Then say who is affected, what is known and what is not known yet. Tell the user in your reply what you did not connect. Never invent numbers, names, badges or times. Mark sample data, and keep demo hints apart from the text for real people.

## 3. Claim no more than the data

- Counts that go up and down by themselves need a comparison that means something: the usual range, a target, the same weekday. One step from the last value proves nothing.
- With few such values, show them with their range. No green percent, no trend line, no forecast. In your own words, say that it is too early for a trend.
- This does not hold for a limit that comes closer. A disk that fills up needs the time that is left.
- A sum that supports no decision goes out. Unit, period and scope stand beside the number.

## 4. Say what changed

These moments get forgotten:

| Moment | What people need |
| --- | --- |
| A problem is over | One message that it is over, how long it lasted and the present value |
| A thing moved or has a new name | For some weeks, a note at the old place or beside the new name |
| A message to many people was wrong | A correction to the same recipients. It starts empty at the wrong fact and cannot go out with the old text |
| A long answer comes in | The view stays at its first line. Following the end is a choice |
| A job ends while people are away | A report that stays: done, skipped, failed, with a way to the failed ones |
| A saved thing is gone | It stays in its place, marked, until people remove it |

For waiting, alerts, mass actions, shared things and AI features, read [references/time-and-automation.md](references/time-and-automation.md). If you hesitate between two controls, read [references/controls.md](references/controls.md).

## 5. Test the result

1. Read the first view as the person from step 1. Is the question answered, or is it clear what is not known?
2. Use each control as a real person with real input. Does any answer lie?
3. Compare with the request and, for a change, with the old screen. Which function or fact is missing?

For a review of an existing screen, walk the main job first. Then go through the ten usability heuristics, and add only what you missed. Order the findings by the harm to the main job, and give the place, the effect and the fix.
