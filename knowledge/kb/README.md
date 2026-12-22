# kb

This plugin connects Claude Code and Codex to a personal knowledge base (KB). The KB is a private Git repository of Markdown notes.
It holds the rules and checks in `_claude/`. The plugin translates client events and contains no notes.

## Codex

Install the [Codex package](../../docs/installing.md#install-in-codex) and Python 3.10 or later.
On Windows, install Git for Windows and make `python` available. On Linux, use `python3` and Bash.
Set `KB_DIR` in the environment of the Codex process. Use an absolute path to a clone that you trust.
Alternatively, put that path alone in `~/.codex/kb-root`. The environment takes precedence.
Without either setting the hooks do nothing. Never use a path from the project under review.

Open `/hooks` in Codex. Review the commands from this plugin and trust them before the first edit.
Repeat the review after a change to the hook or its code. Test in a disposable clone before use.

- The start events give the root and the rules to the session and its workers.
- At session start, a compatible clone adds project and task paths and warnings about sync or gardener reports.
  The launcher looks for the marker `KB_CODEX_START_V1` in `_claude/hooks/session-start.sh`.
  It runs that script with `--codex` to read the last sync result. It never starts another sync.
  An older clone or a worker gets only the short message.
- Before a patch, the bridge checks each path with `guard.sh`. A move needs a check of both paths.
- The bridge blocks the removal of existing decision rows. Append new decisions and keep the old rows.
- Before a shell call, `guard_checks.py` checks Git writes in the main clone. The bridge never grants permission to run a command.
- After a patch, `check-note.sh` checks each surviving Markdown file in the KB. A report cannot undo the edit.
- At session end, `session-end.sh` releases the claims of that session. Keep the usual sync job on the host.

The checks cover the Codex `apply_patch` and `Bash` events. Shell scripts and MCP writes can change files without a patch event.
These checks do not replace file permissions. An interrupted session can leave claims until the clone rules expire them.
See the [Codex event reference](https://learn.chatgpt.com/docs/hooks).

## What it does

In Claude Code the plugin uses `hooks/hooks.json`. Each hook calls `scripts/kb-hook.sh`, which runs the script in the KB clone.

| Hook event | What the KB script does |
|---|---|
| `SessionStart` | Syncs the KB, then prints the KB root and the index lines. |
| `SubagentStart` | Gives each subagent the KB root and the core rule. |
| `PreToolUse` (`Edit`, `Write`, `NotebookEdit`) | Guards note writes. It blocks notes outside the KB, and blocks two sessions that edit one KB folder. |
| `PreToolUse` (`Bash`, `PowerShell`) | Blocks `git add`, `mv`, `rm`, `commit`, and `push` in the main KB clone, because the sync job commits there. A `PowerShell` call gets this block only. For `Bash`, it also approves the KB text checks and read-only git in the KB, so they run with no prompt. |
| `PostToolUse` (`Edit`, `Write`) | Runs the text checks on the file that the session just edited, and shows the hits to the session. |
| `Stop` | If a file changed, syncs the KB after a turn. |
| `SessionEnd` | Removes the folder claims of the session. |

The plugin also adds the skills in `skills/`:

- `capture` reads `_claude/capture.md` in the KB and writes a solved problem, a lesson, or an owner rule into the KB.
- `close-task` reads `_claude/close-task.md` in the KB and closes the task folder of a merged pull request.
- `setup` runs `skills/setup/check.sh` and helps the owner to fix each missing piece. Claude does not start it by itself. Type `/kb:setup` to start it.

## Install

After you add the marketplace, run:

```text
/plugin install kb@vasar-plugins-marketplace
```

## Requirements

- Bash. On Windows, use Git Bash.
- A local clone of the KB repository. It must hold the file `_claude/RULES.md`.
- The environment variable `KB_DIR` with the full path of that clone. `/kb:setup` writes it into the `env` block of `~/.claude/settings.json`.

The launcher runs scripts only from the clone that `KB_DIR` names. It never looks for a clone in the project folder of the session. So no KB hook runs a script of another repository with `_claude/RULES.md`. A session inside the KB clone gets `KB_DIR` from `~/.claude/settings.json`, as every other session does.

If `KB_DIR` is not set, is not a full path, or names a folder with no `_claude/RULES.md`, the launcher finds no clone. Then the `SessionStart` hook prints one line, and every other hook exits with code 0. So a session without a KB clone is not broken.

## Setup

Run `/kb:setup` once on each machine. It runs `check.sh`, which changes nothing and prints the OS and one line for each missing piece. The pieces are these: the KB clone, `KB_DIR`, and the allow rules for `kb-search.sh` and for the KB text checks. If the clone has `_claude/tools/text-check.py`, `check.sh` also prints a missing allow rule for that command. Each script rule holds the full path of the clone, for example `Bash(bash <KB root>/_claude/tools/kb-search.sh *)`. A Bash rule matches the command text, so the rule matches only a call of the script in the clone. They also include the three `git -C <KB root>` allow rules (`status`, `log`, `show`) and the ask rule for `--output`. The rules of the KB clone must call the scripts with this full path. Else each call asks. Further pieces are the import lines and the "KB root" line in `~/.claude/CLAUDE.md`, the sync timer, and the git configuration. The skill shows each change and waits for the owner's yes. If `permissions.allow` still holds an old rule with a relative path, such as `Bash(bash _claude/tools/kb-search.sh *)`, `check.sh` prints a `STALE:` line. It reads five files of the clone. These files tell a session which command to run: `_claude/RULES.md`, `_claude/capture.md`, `_claude/close-task.md`, `_claude/hooks/session-start.sh`, and `_claude/hooks/subagent-start.sh`. It looks only for the relative call of the script of that rule. If no file has that call, the line ends with the words "Remove it", and the skill removes the rule after the owner's yes. If a file has it, the line ends with "Keep it for now:" and the path of the first such file. The skill then changes nothing. A call in any other file does not keep the rule. With no clone that `KB_DIR` names, the line ends with "Remove it" too.

## Limits

- A session that signs in with a token or an API key does not load synced plugins, so it runs no KB hook.
- If the KB clone has no `_claude/hooks/check-note.sh` yet, the note check does not run after an edit. The launcher exits with code 0 and prints nothing, so the session gets no error. Sync the clone to get the check.
- If the KB clone has no `_claude/hooks/allow-read.sh` yet, `cd <KB root> && git ...` from a session outside the KB root asks. The plain rules then cover `git -C <KB root> ...` and the KB text checks with the full path of the clone.
- `check.sh` prints the path rules only for the clone that `KB_DIR` names. For another clone, it prints one `MISSING:` line that asks you to set `KB_DIR`.
- The script rules need a clone path with only these characters: ASCII letters, digits, `.`, `_`, `/`, `:`, `~`, and `-`. A space or a `*` in the path changes what a Bash rule matches. For such a path, `check.sh` prints one `MISSING:` line and no script rule. Move the clone to another path.
- There is no plain allow rule for `git diff`. A plain rule also lets `git diff <file outside the KB> /dev/null` print any file with no prompt. The `allow-read` script of the KB clone handles `git diff`.
- Do not run these hooks and the same hooks from `~/.claude/settings.json` on one machine. Each hook then runs twice.
