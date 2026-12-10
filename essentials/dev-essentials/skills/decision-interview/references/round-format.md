# The form of a round

Write the round in the language of the user. Start the round with the decisions that you dropped as settled, each with the place that settles it.

## Each question

1. An ID that stays the same in each later round, for example `Q4`. If the plan has IDs, keep them.
2. A title, and what hangs on the answer: the decisions, the files, or the work that the answer changes.
3. The options. Take them from the plan. If you add an option that the plan does not name, say so.
4. The recommended answer, with its reason.

Word the question so that "yes" takes the whole recommended answer, with each of its conditions.

Make each question explain itself, so that the user opens no file to understand an option. Define each term that the user does not use each day. If a question is about the border between two concepts, test it with one concrete case at that border. If the user and the code or a note differ on how a part works, tell the user. Ask which one is right.

In the first round of a plan that comes from outside sources, also ask how the user does the thing now.

## After the questions

1. The defaults that you took with no question, one line each. The user can object to a line.
2. The decisions that wait for an answer of this round, each with the question that it waits for.
3. Each reading of an earlier answer that does not fit its question, as a line that starts with "My reading:". Do not ask it as a new question.
4. One line that says the user can answer in their own words, or with "decide later".

## Example

```markdown
Settled: Q2. `design/decision-log.md` says that each member is 16 or older.

Two questions are open now.

**Q1. Does the sign-up form ask for a phone number?**
The answer decides the fields of the form and question Q4 (the country codes that the phone check accepts).
- (a) No phone field.
- (b) A phone field that each new member must fill.
Recommended: (a). The club sends each notice in its newsletter, so no step needs a phone number. "Yes" removes the phone field from the form and from step 2, and closes Q4.

**Q3. What does the form do with a weak password?**
The answer decides the password check of two pages: the sign-up page and the page that changes a password.
- (a) Show a warning, and accept the password.
- (b) Block the sign-up, and show what a strong password needs.
- (c) A strength meter that changes as the member types. The plan does not name this option. It needs a new script on both pages.
Recommended: (b). A weak password puts the account of the member at risk. "Yes" adds the block and the text on a strong password to both pages.

Defaults that I took: the error texts keep the style of the other forms of the site.
Waits for Q1: Q4, the country codes. It holds only if the form keeps the phone field.
You can answer in your own words, or with "decide later".
```
