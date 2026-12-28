---
name: setup
description: Check the KB wiring of this machine, and repair what is missing.
when_to_use: Use it on a new machine, after an update of the kb plugin, or on request.
---

This skill needs Bash (Git Bash on Windows) and git.

1. Run `bash "${CLAUDE_PLUGIN_ROOT}/skills/setup/check.sh"`. It changes nothing. It prints the OS, one `MISSING:` line for each missing piece, and one `STALE:` line for each old rule with a relative path.
2. For each `MISSING:` or `STALE:` line, make the change yourself, with no question. First repair the clone and `KB_DIR`, and run `check.sh` again, because its other lines depend on them. Then repair the rest of the fresh output. Before the first change of a file, copy it to `<file>.bak-kb-setup-<YYYYMMDD-HHMMSS>`. Change only what the lines name, and keep all other content of the file.
   - Put the absolute path of the clone in the place of `...` in both import lines and after `KB root:`. Set `core.hooksPath` in the clone, and the other git keys globally.
   - Write each rule exactly as `check.sh` prints it, in `permissions.allow` or `permissions.ask` of `~/.claude/settings.json`.
   - For a `STALE:` line, an older version of this skill wrote that rule with a relative path. It also matches a script with the same path in another project. If the line says "Remove it", remove that rule from `permissions.allow`. If the line says "Keep it for now", change nothing, and tell the owner which file still has the relative call.
   - For the `MISSING: allow rules: the clone path` line, change no file. Tell the owner that a move of the clone also changes `KB_DIR`, `~/.claude/CLAUDE.md`, and the sync timer.
   - Never add a rule for a git command that changes the KB, such as `git add`, `commit`, `push`, `reset`, or `checkout`.
   - Write `KB_DIR` in the `env` block of `~/.claude/settings.json` as the full path of the KB clone. Without it, no hook runs a KB script, also in a session inside the clone. This path decides which scripts run. Write it only for a clone in `~/projects/KB` or `~/Documents/GitHub/KB`, or for one that the owner named. Else ask.
3. If the KB clone is missing, clone it first, because the other pieces name its path. Clone it into `~/Documents/GitHub/KB` on Windows and `~/projects/KB` elsewhere. If you do not know the URL of the repository, ask the owner.
4. On Windows, write paths in the `C:/...` form. The sync timer runs `_agents/kb-sync.sh` of the clone every 10 minutes. Put the full command into the report.
   - On Windows, register the task in PowerShell. `conhost.exe --headless` keeps the console window hidden:

     ```powershell
     $run = '--headless "C:\Program Files\Git\bin\bash.exe" -lc "bash ''<KB clone>/_agents/kb-sync.sh'' >> ~/kb-sync.log 2>&1"'
     $action = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\conhost.exe" -Argument $run
     $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 10)
     $set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
     Register-ScheduledTask -TaskName kb-sync -Action $action -Trigger $trigger -Settings $set
     ```

   - Else keep the other lines of `crontab -l`, and add this line through `crontab -`: `*/10 * * * * bash '<KB clone>/_agents/kb-sync.sh' >> ~/kb-sync.log 2>&1`
5. At the end, run `check.sh` again. It does not parse the JSON, so also run `python3 -c "import json, sys; json.load(open(sys.argv[1], encoding='utf-8'))" ~/.claude/settings.json`. If that fails, restore the copy of this run, and report it. If it passes and `check.sh` prints no `MISSING:` line and no `STALE:` line, delete the copies of this run. Report each change in one line. If a line stays, keep the copies, and report the line with its reason.
