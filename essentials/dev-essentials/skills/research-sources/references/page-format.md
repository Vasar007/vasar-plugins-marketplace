# The form of a page

Write one page for each source, with these sections in this order:

1. A summary with a link to each section.
2. What the source is: the author, the date, the link, the commit or the version, the license for a change goal, and the subject in one paragraph. Also list the sources that it names.
3. The point table.
4. The candidates.
5. Outside the goal: each point that has a use for the user but does not fit the goal, with a target: a rule, a note, an issue of another repository, or a new idea. The point keeps its `no change` row in the point table.
6. The text of the key frames, for a video.
7. What is not proven, and where you looked.

If a source has no candidate, write its page too.

## The point table

| ID | Point | Verdict | Place or reason |
| --- | --- | --- | --- |
| `AB1` | One claim, one rule, or one method of the source | `already there` | `skills/review/SKILL.md:12` |
| `AB2` | ... | `no change` | The reason |
| `AB3` | ... | `candidate` | The bar that it passes, and the place that it changes |

Keep the four column names. Give each point one row. For local evidence, use a project path and line in backticks, such as `src/file.py:7-9`.

## A candidate

For each candidate, write:

- The smallest next step.
- The proof: the test, the eval case, or the fact that shows the gap.
- The risk.
- A priority.

## A public page

If a page goes to a public place, it names no private note and no private path. It also names no internal ID of the user from outside the page, such as a decision ID. The point IDs of the page stay.
