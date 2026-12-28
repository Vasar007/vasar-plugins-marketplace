# kb

This plugin connects Claude Code and Codex to a personal knowledge base (KB): a private Git repository of Markdown notes. The clone holds the rules and the scripts in `_agents/`. The plugin holds no notes. It runs the scripts of the clone at the right moment.

- [Set up Claude Code](#claude-code)
- [Set up Codex](#codex)
- [What it does](#what-it-does)
- [Limits](#limits)

## Requirements

- Bash. On Windows, use Git Bash.
- A local clone of the KB that you trust. It must hold the file `_agents/RULES.md`.
- The full path of that clone. Claude Code reads it from `KB_DIR`. Codex reads it from `KB_DIR` or from the file `~/.codex/kb-root`.

The plugin runs scripts only from that clone, and never from the project folder of a session. With no path, the hooks do nothing. In Claude Code, a wrong path also turns them off. In Codex, a wrong path blocks the edits and the shell commands until you correct it.

## Claude Code

1. [Add the marketplace](../../docs/installing.md#install-one-plugin), and run `/plugin install kb@vasar-plugins-marketplace`.
2. Run `/kb:setup` once on each machine. It finds each missing piece, adds it, and reports each change. If a step fails, the old file stays beside the new one with `.bak-kb-setup` in its name. The pieces are the clone itself, the sync timer, the git configuration and your Claude Code configuration.
3. Run `/kb:setup` again. If it prints no `MISSING:` line and no `STALE:` line, the setup is done.

A `STALE:` line names an old allow rule with a relative path. The setup removes such a rule, or keeps it until the KB clone no longer needs it.

## Codex

1. [Install the package](../../docs/installing.md#install-in-codex) and Python 3.10 or later. On Windows, install Git for Windows and make `python` available. On Linux, use `python3`.
2. Set `KB_DIR` in the environment of the Codex process, or put the path alone in `~/.codex/kb-root`. The environment wins. Never use a path from a project under review.
3. Open `/hooks` in Codex. Read the commands of this plugin, and trust them before the first edit. Do this again after each change of a hook or of its code.
4. Keep a separate sync job on the host. In Codex, the plugin starts no sync.

## What it does

| Moment | Claude Code | Codex |
|---|---|---|
| Start of a session | Syncs the KB, and prints its root and index lines | Prints the root and the rules. If the clone supports it, also prints the last sync result |
| Start of a subagent | Gives it the KB root and the core rule | The same |
| Before an edit | Blocks a note outside the KB, and two sessions in one KB folder | The same for each path of a patch. It also blocks the removal of an owner decision |
| Before a shell command | Blocks a Git write in the main clone, because the sync job commits there. Approves the text checks and read-only Git of the KB | Blocks a Git write in the main clone. Approves nothing |
| After an edit | Runs the text checks on the note, and shows the hits | The same |
| End of a turn | Syncs the changed files of the KB | Nothing |
| End of a session | Releases the folder claims of the session | The same |

The exact events are in [`hooks.json`](hooks/hooks.json) for Claude Code and in [`codex-hooks.json`](hooks/codex-hooks.json) for Codex.

The [skills](skills/) add these steps:

- `capture` writes a solved problem, a lesson or an owner rule into the KB.
- `close-task` closes the task folder of a merged pull request.
- `setup` repairs the wiring of the machine. An agent can also start it, for example after an update of the plugin.

## Limits

- The checks do not replace file permissions. A shell script or an MCP tool can change a note, and no check sees it.
- A Claude Code session that signs in with a token or an API key loads no synced plugins, so it runs no KB hook.
- An older clone can lack a check script. Then Claude Code skips that check and prints no error. Codex reports an error. If the check runs before the call, Codex also blocks the call. Sync the clone.
- An interrupted session can leave its folder claims until they expire.
- The path of the clone can hold only ASCII letters, digits, `.`, `_`, `/`, `:`, `~` and `-`. For another path, `/kb:setup` adds no allow rule for the scripts. Move the clone.
- Add no allow rule for `git diff`. Such a rule can print any file of the machine with no question.
- Do not run the same hooks from `~/.claude/settings.json` too. Each hook then runs twice.
