# Template of the employer facts file

The user keeps this file outside the skill, in a private place. The skill reads it and never writes an employer fact of its own. A fact that the file does not hold gets the mark `unconfirmed:` in a prep file, and the skill asks the user.

```markdown
# Employer facts

Last full check: {date}. Place of the search: {wiki space or folder}.

## {Fact, for example "Rating scale"}

- Status: {found | not found | confirmed in part | refuted}
- Fact: {the fact in one or two sentences, or a short quote}
- Source: {page title and link}, last update {date}
- Scope: {whole company | one division | unclear}
- Age: {current | archived | under review}
- Not read: {pages that can hold the fact and that the search did not read}

## Where I looked

- {search phrase}: {space or folder}, {count of hits}
```

Facts that a people meeting often needs:

- The steps and the dates of the review cycle.
- The rating scale, and the rule for the lowest rating.
- The level framework.
- The goal model and the values.
- The guides for a probation, an improvement plan, and a disagreement on a rating.
