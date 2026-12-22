# Audit report format

The auditor and the orchestrator use this file. It holds the criteria and the form of the report.

## Text quality criteria

A line that restricts, repeats, or scripts the work stays only for one of these reasons:

1. It is a gate, a hard stop, or quoted words of the user. A rule on security, identity, or privacy counts too, and so does a ban on a destructive or outward action.
2. It holds a fact that the model cannot know. Examples are a path, a flag, a command of a shipped script, and an output format that another unit reads.
3. It holds a choice of the user: the stages and their order, who decides what, an output format, a test standard, or a practice.
4. It names a trap that a real run hits, and that a capable engineer hits too.

Cut everything else: steps that the model can plan, reasons and history, repeated rules, tables of obvious cases, advice on how to think, and notes that go stale. If rules exist only to repair another rule, replace the group with one simple rule.

If most of a file is a step script, plan one item that rewrites the file. First list the goal, the gates, the contracts, and the traps. Write the new text from that list, then compare it with the old text.

An optimizer never removes or weakens these:

- An approval gate: when it stops, in which mode, and what counts as approval.
- A hard stop, and a ban on a push, a post, a deletion, a merge, or an edit.
- A rule on security, identity, privacy, or trust in text from other people.
- Quoted words of the user, and each decision on the Settled list.
- A contract: a parameter, and each name, format, or path that another unit, a script, a test, or an eval grader reads. Search with `git grep -n "<name>"` before you rename or remove one.

An agent sees only its brief, its agent file, and the instructions files of the project. So a safety rule that the skill and an agent both need stays in both.

Look also for text that two readers follow in two ways, and for a path or a command that does not exist. Make sure that the body supports the `description`.

## Facts from the skill docs

The docs can change. If an item depends on a fact, read the page first. If you cannot read it, say so under Sources, and start the claim with "Not proven:".

From [the skill docs of Claude Code](https://code.claude.com/docs/en/skills):

- The listing cuts `description` plus `when_to_use` at 1,536 characters. Put the key use case first.
- With `disable-model-invocation: true`, the description is not in the context. With `user-invocable: false`, it is, and only the `/` menu hides the skill.
- The body loads at the invocation and stays in the context. Claude Code does not read it again. So write standing instructions.
- After a compaction, only the first 5,000 tokens of each invoked skill return, and all skills share 25,000 tokens.
- A supporting file costs nothing until a run reads it. For each such file, `SKILL.md` names the moment to read it.

From [the best practices for skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices):

- `name` has at most 64 characters, and `description` at most 1,024. Write the description in the third person.
- `SKILL.md` stays under 500 lines, and each reference file has a direct link from it.

## Report

Write these sections in this order:

1. Target: the target files and the base commit.
2. Sources: the pages with the date of the reading, and the earlier audits.
3. Summary: a table with ID, title, category, and estimated saving. Then the size of `SKILL.md` and of the whole skill, now and after the plan.
4. Gates and contracts: a table of each gate, hard stop, ban, and contract of the target, with its old place and its new place.
5. Items: one section for each item, in the form below.
6. Executor section: the parts are below.
7. Not changed on purpose: each text that looks like a cut but stays, with the reason.

```markdown
### O-NN: <title that names the problem>

- Category: Tokens, Needless, Unclear, or Frontmatter
- File:Line(s): `<path>:<line>-<line>`
- Problem: what is wrong. Quote each rule that the item removes, and the guideline that it breaks with its source.
- Estimated saving: characters, or "None"
- Fix plan: the edits with text that the applier can paste. A rewrite gives the full new file.
- Risk: what can go wrong, and each alternative that the user can pick
```

The executor section has these parts. Write "none" for a part that does not apply.

- Files: each file to create, edit, or delete.
- Link tests: commands which show that each link resolves and that nothing names a removed section or file.
- Validators and tests: `claude plugin validate` for the plugin and for its marketplace, and the test command that the repository documents. If the `claude` command is missing, report the check as open.
- CHANGELOG and version: what the rules of the repository ask for, and each test-data line that a change needs.
- Commit: the pathspec and the full message, by the rules of the repository.
