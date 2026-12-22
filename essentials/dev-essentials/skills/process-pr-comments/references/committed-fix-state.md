# Recover earlier fixes

## Classify replies

1. Look at the newest AI reply. A newer trusted human reply blocks all automatic catch-up.
   Report that it needs human attention and classify the newest human reply as fresh. Return to the local commit test in the entry file.
2. Otherwise, an AI reply without an affirmative commit claim means `already-assessed`. Leave it alone. Drafts, issue replies and staged edits claim no commit.
   A fix summary with `Committed as <sha>` or `commit <sha>` claims a commit. Keep unclear claims unconfirmed.
   If the reply contains `Open findings remain. Leaving this thread open`, set `openFindingsMarker` independently. Ignore case, punctuation and any trailing list.
3. Test a clear `claimedSha` with `git merge-base --is-ancestor <sha> origin/pull/<prId>/head`.
   Exit 0 means `cured`. Exit 1 means absent. Other errors give no proof. Every other claim is `unconfirmed-commit-claim`.

## Recovery gates

Never implement another fix for an unconfirmed claim. Report its T#, SHA or `unspecified`, source and reason.
Only a known commit absent from the PR head with `git merge-base --is-ancestor <sha> HEAD` exit 0 can travel with a push.

- Otherwise add `No push can carry this commit. The human handles it.` Ask nothing.
- With `dry-run`, `no-reply`, `no-commit` or a later polling cycle, report unconfirmed claims without asking. Leave them to the human.
- For each remaining claim, even in full mode, ask before any action whether to push and resolve or handle separately. Wait for every answer.
  Only explicit push-and-resolve for that thread in this session includes it. This answer never approves the batch push.
  Only after that answer, reuse a pending local fix reply or write one from the commit with its SHA. Never repeat a posted reply.

Before other actions, repeat the PR head ancestry test for each `cured` claim. On disagreement, report unconfirmed and skip that thread this cycle.
Otherwise apply [Resolve](../SKILL.md#resolve) now for that earlier push, even under `no-commit`. Report open findings as `cured (open findings)` and leave them open.
