---
name: setup
description: Check the KB wiring of this machine, and repair what is missing.
when_to_use: Use it on a new machine, after an update of the kb plugin, or for a KB hook that finds no clone.
---

This skill needs Bash (Git Bash on Windows) and git.

1. Run `bash "${CLAUDE_PLUGIN_ROOT}/skills/setup/check.sh"`. It changes nothing. It prints the OS, one `MISSING:` line for each missing piece, and one `STALE:` line for each old rule with a relative path.
2. For each `MISSING:` or `STALE:` line, make the change yourself, with no question. Before the first change of a file, copy it to `<file>.bak-kb-setup`. Change only what the lines name, and keep all other content of the file.
   - Write each rule exactly as `check.sh` prints it, in `permissions.allow` or `permissions.ask` of `~/.claude/settings.json`.
   - For a `STALE:` line, an older version of this skill wrote that rule with a relative path. It also matches a script with the same path in another project. If the line says "Remove it", remove that rule from `permissions.allow`. If the line says "Keep it for now", change nothing, and tell the owner which file still has the relative call.
   - For the `MISSING: allow rules: the clone path` line, change no file. Tell the owner that a move of the clone also changes `KB_DIR`, `~/.claude/CLAUDE.md`, and the sync timer.
   - Never add a rule for a git command that changes the KB, such as `git add`, `commit`, `push`, `reset`, or `checkout`.
   - Write `KB_DIR` in the `env` block of `~/.claude/settings.json` as the full path of the KB clone. Without it, no hook runs a KB script, also in a session inside the clone.
3. If the KB clone is missing, clone it first, because the other pieces name its path. If you do not know the URL of the repository, ask the owner.
4. On Windows, write paths in the `C:/...` form, and run the timer step in PowerShell.
5. At the end, run `check.sh` again. If it prints no `MISSING:` line and no `STALE:` line, delete the copies of step 2. Report each change in one line. If a line stays, keep the copies, and report the line with its reason.
