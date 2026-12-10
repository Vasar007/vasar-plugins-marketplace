# The form of a round

A round is one chat message in the language of the user. It asks each question of the frontier.

## Each question

1. An ID that stays the same in each later round, for example `Q4`. If the plan has IDs, keep them.
2. A title, and what hangs on the answer: the decisions, the files, or the work that the answer changes.
3. The options. Take them from the plan. If you add an option that the plan does not name, say so. The user can always answer in their own words, or with "decide later".
4. The recommended answer, with its reason.

Word the question so that "yes" takes the whole recommended answer, with each of its conditions. A condition that you leave out turns a "yes" into a wrong answer.

Make each question explain itself. The user must not open a file to understand an option. Define each term that the user does not use each day. If a question is about the border between two concepts, test it with one concrete case at that border. The user can say how a part works, and the code or a note can say a different thing. Then tell the user, and ask which one is right.

In the first round of a plan that comes from outside sources, also ask how the user does the thing now. The practice of the user can change a rule that came from a source.

## After the questions

1. The defaults that you took with no question, one line each. The user can object to a line.
2. The decisions that you dropped as settled, each with the file and the line that settles it.
3. The decisions that wait for an answer of this round, each with the question that it waits for.

A reading of an earlier answer can go into this list as a marked line, not as a new question. A marked line costs the user less than a round for one question.

## Example

```markdown
Two questions are open now. Q2 is settled: `docs/decisions.md` says that the day of an export is the UTC day.

**Q1. Does the export also write a JSON copy of each file?**
The answer decides step 3 of the plan and question Q4 (the JSON schema).
- (a) CSV only.
- (b) CSV and a JSON copy.
Recommended: (a). The reporting service reads CSV files since its last release, so no reader needs the JSON copy. "Yes" removes the JSON copy from the Scope and from step 3, and closes Q4.

**Q3. How does a failed export run again?**
The answer decides the retry code of the two entry points, the API and the CLI.
- (a) No retry. The user starts the export again.
- (b) Three retries with a backoff, in the API and in the CLI.
- (c) A retry queue. The plan does not name this option. It needs a queue service.
Recommended: (b). A nightly job that fails at 02:00 has no user to start it again. "Yes" adds the retries to both entry points.

Defaults that I took: the log line keeps the format of the other jobs.
Waits for Q1: Q4, the JSON schema. It holds only if the export keeps the JSON copy.
```
