# Run a skill eval in Codex

This repository adds a shell command for [Codex exec](https://developers.openai.com/blog/eval-skills). The native CLI stays in place.
Use Python 3.10 or later, a signed-in Codex CLI, and a trusted plugin. Start in the repository root.

## Load the command

In PowerShell, use the standalone `codex.exe` and `python.exe`. The wrapper skips an npm-only installation.
Build the launcher in a user folder. A native launcher preserves `--` and commas in arguments.

```powershell
$dir = "$HOME/.local/share/vasar-codex/eval"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Copy-Item tools/codex_eval.py, tools/codex-eval.ps1 -Destination $dir
& "$env:SystemRoot/Microsoft.NET/Framework64/v4.0.30319/csc.exe" /nologo "/out:$dir/CodexEval.exe" (Resolve-Path tools/CodexEval.cs).Path
. "$dir/codex-eval.ps1"
```

In Bash, run this command.

```bash
source "$PWD/tools/codex-eval.sh"
```

For a permanent Bash setup, copy the shell file and `tools/codex_eval.py` into the same user folder.
Source the shell file by absolute path in your profile. Update the files together and rebuild the Windows launcher.
To uninstall, remove that profile line and open a new shell.
For a script without a profile, use `python3 -I -B tools/codex_eval.py` instead of `codex plugin eval`.

## Choose a case

```sh
codex plugin eval essentials/dev-essentials --list
codex plugin eval essentials/dev-essentials --case compose-pr-fires --dry-run
codex plugin eval essentials/dev-essentials --case compose-pr-fires --out trigger.json
codex plugin eval essentials/dev-essentials --case tests/evals/codex/final-answer.json --out answer.json
```

Use `--model` for a specific model ID. Otherwise the CLI selects its default without your user configuration.
Use `--runs` to repeat each case. Each repeat must pass.
Use `--timeout` for the limit in seconds per run. A tag selects all matching cases.
If the selection includes an unsupported case, the command stops before it calls a model.

- A JSON case supplies a prompt and required or forbidden regular expressions for the final answer.
- A supported trigger case looks for distinctive lines from the skill body in command output. This is indirect evidence of a read.
- By default, Codex shows the model only the name of each skill. A trigger case tests that name, not the `description` or `when_to_use`. The runner prints a warning. Test these texts in [Claude Code](evals.md#choose-the-client).
- A read does not prove that the model followed the skill. For a workflow, test its result separately.
- For a Claude command, agent, mock or scaffold, use the [Claude runner](evals.md#choose-the-client).

The exit status is 0 for success, 1 for failure or an inconclusive result, and 2 for unsupported input or a usage error.
An unclear read can hide a skill activation. Investigate `INCONCLUSIVE` separately from a skill regression.
Give each report a new path outside the plugin. Keep the reports local. They can contain model output and local paths.

## Interpret a skill read

The [Codex exec events](https://github.com/openai/codex/blob/rust-v0.177.3/codex-rs/exec/src/exec_events.rs#L99-L125) in CLI 0.177.3 have no separate item for a skill read.
The runner counts distinct lines that occur only in the body of one skill. It accepts line numbers and file names before those lines.
It can combine lines from successful commands that read the same `SKILL.md` path.
For example, Bash can read ranges with `sed -n`. PowerShell can use `Get-Content` with `Select-Object`.
A Bash command can read a skill and then list files. In this case the runner looks for the exact path in a plain `cat` command and the full source in the output.
It accepts simple directory checks before the read. If `cat` names other files first, each must have a missing file message.
A direct read of another file, such as a note that quotes the skill, does not count.
A mention in the final answer or a list of file names gives no proof of a read.

If every command fails, the runner treats skill reads as unknown. It allows ordinary search misses and Git probes in an empty repository.
After a successful command, the runner can distinguish a plain file list from a read.
For example, a failed search with `rg title .agents/skills/alpha/SKILL.md` leaves only the skill `alpha` in doubt.
If a command fails or its output shows truncation, its lines cannot complete a read.
For complex commands and incomplete output, the negative result can stay inconclusive.
A single matching body line in the output of a failed command still indicates a possible read.

## Limits

The runner uses a fresh working folder, a read-only sandbox and an ephemeral session.
It disables plugins, hooks, and external apps. The user instructions in the Codex home can still affect a result.
Use `--strict-isolation` to reject a run with global instructions. For clean comparisons, sign in once in a separate Codex home.
Read-only access can include files outside the working folder. Run only trusted prompts and skills.
Do not use this command to test hook execution. Use a disposable repository with those hooks enabled.
