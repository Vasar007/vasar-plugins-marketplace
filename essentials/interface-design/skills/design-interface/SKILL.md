---
name: design-interface
description: "Decides what an interface holds and in which order. The question of the person comes first, and rare settings wait on a second level. A number claims no more than the data. A change, an end or a fault gets a word. For web, desktop and phone apps, dashboards, settings, alert scripts and AI features."
when_to_use: "Load it before you build, redesign or review a screen, a dashboard, a settings page, a flow of screens or a tool that sends alerts. Load it too before you rename, move or remove something that people use, also in one small page. Skip it for a small fix of style or code, a report as HTML, a chart alone, an API and a text to read."
---

# Design an interface

Clean markup and working states are the easy part. A generated screen fails in its content: it answers the question of the company and not of the person, claims more than the data, and changes things without a word.

The design system, the platform and the choices of the user come first. If the product has a pattern for a job, use it, also when another one looks better.

## 1. Decide before you draw

Write these lines for yourself:

- **Person and moment.** Who opens this, how often, and what just happened to them? "Dashboard" and "status page" are not answers.
- **Their question.** The words in which this person asks. On an airport board, that is "Does my flight leave on time?", not "How many flights are late?"
- **Frequency.** For each function and setting: daily, sometimes, once. If nobody told you, judge by the job.
- **After it.** Which moments follow: the end, the recovery, a move, a mistake?
- **Data.** Which facts and services exist, and which ones do you only mock?

## 2. Order the screen

1. The first thing on the screen answers the question, or lets people ask it about their own case: their booking, their account, their open tasks.
2. Then comes what needs an action now, with the action beside it.
3. Totals, charts and history come after that. If the person judges by figures, as the lead of a team does, a few figures with their comparison belong to the first view.
4. What few people change waits on a second level. Its label names the content: "Color profile and metadata", not "Advanced" or "More". An emergency control is rare and still stands in front. Daily work that fits the first view does not wait behind an Edit button.

A fact stands once in each view. Repeat it only where people decide or confirm, such as the amount on the pay button.

The name that people know comes first in a table or a list. A technical ID goes to the end, unless people work by it, as with invoices. The order of the fields in the data is not the order on the screen.

**Build the whole named job, and only that.** A filter, a sort, a template or an icon that serves the job is part of it. The moments of section 4 belong to the job too. A function for another job is an idea for your reply. When you change an existing screen, no function gets lost in silence.

**Nothing pretends to work.** Without a service behind it, a search does not answer "not found" to a real person, and no button stays dead. A link to a page that does not exist is dead too. There are three ways. If the control is the main job, build it on one named mock function. Its sample entries work, and the screen names them as samples. If the control is not the main job, leave it out. On a page for the public, say in the words of the person what works instead. Then say who is affected, what is known and what is not known yet. Tell the user in your reply what you did not connect. Never show invented data as real: no numbers, names, badges or times. Mark sample data. A switch that only tests your mock does not belong on the screen.

## 3. Claim no more than the data

- Counts that go up and down by themselves need a comparison that means something: the usual range, a target, the same weekday. One step from the last value proves nothing.
- With few such values, show them with their range. No green percent, no trend line, no forecast. In your own words, say that it is too early for a trend.
- This does not hold for a limit that comes closer. For a budget that runs out, show the day of the last cent.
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
| A new entry clashes with an old one | Both entries side by side, and a choice: replace the old one or keep both. If only one can exist, as with a room or a user name: replace the old one or change the new one. A warning alone is not enough |
| Something that people saved is no longer there, and they did not remove it | It stays in its place, marked, until they remove it |

For waiting, alerts, mass actions, shared things and AI features, read [references/time-and-automation.md](references/time-and-automation.md). If you hesitate between two controls, read [references/controls.md](references/controls.md). For a widget or a page that must feel special, read [references/idea.md](references/idea.md) before you draw.

## 5. Test the result

1. Read the first view as the person from step 1. Is the question answered, or is it clear what is not known?
2. Use each control as a real person with real input. Does any answer lie?
3. Compare with the request and, for a change, with the old screen. Which function or fact is missing?

For a review of an existing screen, walk the main job first. Then go through the ten usability heuristics, and add only what you missed. Order the findings by the harm to the main job, and give the place, the effect and the fix.
