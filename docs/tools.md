# Maintainer tools

This page is for a maintainer of this repository. The folder `tools/` holds scripts for the work around a pull request. No plugin ships them, because Claude Code copies only the folder of a plugin into the plugin cache. See [In-place and copied plugins](https://code.claude.com/docs/en/plugins/loading#in-place-and-copied-plugins).

| Script | Job |
| --- | --- |
| `tools/agent_size.py` | Compare the sizes of the listing, the skills and all agent text at two commits |
| `tools/run_tests.py` | Run the selected tests and require at least one pass |
| `tools/changelog_merge.py` | Merge `main` into an open branch with no conflict in `CHANGELOG.md` and `plugin.json` |
| `tools/release.py` | Write the release section of a version bump, and the notes of the GitHub release |
| `tools/eval_results.py` | Read the result files and the traces of eval runs |
| `tools/wsl/` | Run the unit suite and eval runs in WSL2 from Git Bash on Windows |

Each Python script needs Python 3.7 or later. The agent size report also needs PyYAML. Run each Python tool with `python3 -I` from the repository root. Each shell script runs in Bash. Run each script with `--help` for its options, its exit codes, and each case in which it refuses to run. The tests are in `tests/test_changelog_merge.py`, `tests/test_eval_results.py`, `tests/test_release.py`, and `tests/test_tools_wsl.py`.

Use `python3 -I tools/agent_size.py BASE HEAD` to compare two commits. The report counts the UTF-8 bytes of the descriptions and `when_to_use` fields of the skills, agents and commands. The row "All agent text" counts the Markdown and text files of the plugins. It reads the folders `skills`, `agents`, `commands`, `references` and `hooks`. So a move of text into a reference file shows no saving. The report also lists each changed `SKILL.md` file with its size at both commits. The pull request summary compares the head with the merge base. A report failure does not block the merge.

The scripts that change files stage nothing. If a script refuses, it prints a line that starts with `STOP` with the reason, and it changes no file. If it cannot write a file, the exit code is 1, and its `RESULT` line gives the count of the written files.

## Merge `main` into an open branch

A merge of `main` into an open branch gives the same conflicts each time: the top of `CHANGELOG.md`, its link lines, and the `version` in `plugin.json`. The script `tools/changelog_merge.py` writes these files new from the two sides of the merge.

1. In the clone of the branch, run `git fetch origin` and then `git merge --no-commit origin/main`. With `--no-commit`, a merge with no conflict also stays in progress, so that the script can run.
2. If the branch adds a release section, run the subcommand `release`. Give each plugin of the release with its new version, and give the new release number:

   ```bash
   python3 -I tools/changelog_merge.py release --bump essentials/dev-essentials=3.25.0 --release 4.23.0
   ```

3. If the branch adds entries under `## [Unreleased]` and no release, run the subcommand `unreleased`:

   ```bash
   python3 -I tools/changelog_merge.py unreleased
   ```

4. If another file has a conflict in which both sides must stay, add `--keep-both <file>` for that file. Give the file as a path from the top folder of the repository. The side of `main` comes first.
5. Read `git diff`. Then stage the files and commit the merge.

If `main` has entries under `## [Unreleased]`, the subcommand `release` stops. Only the pull request that merges next takes these entries into its release section. For that pull request, add `--absorb-unreleased`.

The script stops for each merge that can lose a line. An example is a change of an old release that `main` does not have. Then merge `CHANGELOG.md` by hand.

## Make a release section and the release notes

A pull request with a version bump adds a release section to `CHANGELOG.md` and writes the new versions into `plugin.json`. After the merge, the GitHub release gets its notes from that section. The script `tools/release.py` does both steps.

1. Write the whole release section into a file: the heading first, with the real numbers and the date of the day. If `## [Unreleased]` has entries, put them into that file too, under "Changed in the repository".
2. In the clone of the branch, run the subcommand `section`. Give the release number, and give each plugin of the heading with its new version:

   ```bash
   python3 -I tools/release.py section --section-file section.md --release 5.4.4 --bump essentials/dev-essentials=4.4.4
   ```

3. Read `git diff`. Then stage the files and commit.
4. After the merge, run `git fetch origin` and the subcommand `notes`. Give the lead sentence, for example the pull request and the issues that it closes:

   ```bash
   python3 -I tools/release.py notes --release 5.4.4 --lead "PR #320 closes issue #315." --output notes.md
   ```

5. Make the release on the merge commit: `gh release create v5.4.4 --target <full SHA of the merge commit> --title "v5.4.4 - <summary>" --notes-file notes.md`.

The subcommand `section` puts the section right below `## [Unreleased]`, and it moves the link lines. Each entry of `## [Unreleased]` must be in the section file word for word, and it then leaves that block. The subcommand `notes` reads `CHANGELOG.md` at `--ref`, by default `origin/main`.

## Read the results of eval runs

The script `tools/eval_results.py` reads the `baseline.json` files of `tests/evals/compare_versions.py` and the trace of a kept run. A `baseline.json` file has one key on each line, so `grep` gives wrong numbers. These are the subcommands:

- `runs <file>...` prints one line for each run: the score, the cost, the time, the run folder, and the failed graders. A `PARTIAL` line marks a file whose suite did not finish, and `NO RUN` marks a case with no run.
- `spend --cap <USD> --rest <USD> <file>...` adds the cost of the files to the estimate of the runs to come. If the sum is over the cap, the exit code is 3. A queue of eval runs can call it before each of its commands.
- `ceiling --cap <USD> --unit <USD> --concurrency <n> --sides <1|2> <file>...` prints the value for `--max-cost-usd` of the next command of a queue. If no room is left, the exit code is 3. See [Cost ceiling of a queue](evals.md#cost-ceiling-of-a-queue).
- `kept <file>...` prints one line for each kept run folder, for a note of the kept runs.
- `trace <trace.jsonl>` prints the text, the tool calls, and the tool results of a run in order. By default, it shows 80 lines. `--max-lines` and `--limit` change the length.

## Run the unit suite and eval runs in WSL2

The whole unit suite passes only on Linux, and a suite that grants `Bash` runs only in WSL2 or on Linux. The scripts in `tools/wsl/` run both from Git Bash on Windows. They follow the rules of the section [Prepare WSL2](evals.md#prepare-wsl2):

- Each `wsl.exe` call starts in the Linux home folder, so no command starts on a Windows drive.
- No Linux command reads a path below `/mnt/c`. A branch goes to WSL2 as a git bundle, and a result comes back by a copy from Git Bash.
- The Linux part of each script goes to WSL2 through a pipe before each run, so WSL2 never holds an old copy.

Prepare WSL2 first:

1. Install a WSL2 distribution. If its name is not `Ubuntu`, set the variable `WSL_DISTRO` to its name. The command `wsl.exe -l -q` lists the names.
2. In Linux, install Git and Python 3 as `python3`. The scripts also use `flock` and `unshare` from util-linux. Ubuntu installs both by default.
3. For the unit suite, install the tools of the section [Requirements](testing.md#requirements) of the testing page.
4. For `run-eval.sh`, install Claude Code inside the distribution, not on Windows. The script looks for `~/.local/bin/claude` first, and then for `claude` on the `PATH`. It stops on a `claude` below `/mnt`, because that is a Windows install. See [Install in WSL](https://code.claude.com/docs/en/setup#install-in-wsl).
5. For `run-eval.sh`, run `claude auth login` in Linux and sign in with your claude.ai account. Do not pass `--console`, because that sign-in uses API billing. Then `claude auth status` must show `"authMethod": "claude.ai"`. Do not set `ANTHROPIC_API_KEY` in Linux.
6. For `run-eval.sh`, also install the tools of [Prepare WSL2](evals.md#prepare-wsl2) for your suite, for example `bubblewrap` and `socat`. The script sets `TMPDIR` itself, and it keeps the eval clone in the Linux file system.
7. Make sure that Linux has network access. With no `--linter-tag`, `unit-tests.sh` reads the release tags of the linter from GitHub. It also clones each new linter release from there.

To run the whole unit suite of a committed branch, run this in Git Bash:

```bash
bash tools/wsl/unit-tests.sh /c/path/to/clone my-branch
```

The script clones the branch into a new folder and runs `python3 tools/run_tests.py` there. It uses the newest release of the simple-english linter, or the release of `--linter-tag`. Put each option before the two arguments. The run gets its own `/tmp/plugin-evals` through a private mount, so it does not touch the NuGet folder of an active eval run. If Linux refuses the mount, pass `--no-private-mount`, but only while no eval run is active. The exit code is the exit code of the suite. The script also prints each retry of a .NET scaffold after the CLR crash of issue 261.

To run one command of `tests/evals/compare_versions.py`, run this in Git Bash:

```bash
bash tools/wsl/run-eval.sh /c/path/to/clone my-branch results/head baseline --plugin essentials/dev-essentials --commit HEAD --model <model id> --judge-model <model id> --case <case> --scaffold --keep-temp
```

The third argument is the result folder on Windows. It must be empty or new. The script adds `--out` and `--claude` itself. The runs must use the claude.ai plan, not API billing. So the script stops on a set `ANTHROPIC_API_KEY`, and on another sign-in than claude.ai. A lock lets only one run use the eval clone at a time. A run also waits until no unit suite and no other eval run is active, unless you give `--no-wait`. To give WSL2 a variable of your Git Bash shell, name it in `WSLENV`.

The bundle of a run holds `main` and the branch of the second argument. The eval clone gets them as `win/main` and `win/<branch>`, and the run checks out `win/<branch>`. After the fetch, the script removes each other branch of the eval clone, also the local `main` of its first clone. So give `--base`, `--head`, or `--commit` a branch in the form `win/<branch>`, for example `--base win/main`. `HEAD` names the branch of the second argument. A plain name such as `main` names no branch, so `compare_versions.py` stops before the first run.

The scripts keep their files in `~/.cache/marketplace-tools` of Linux. The eval clone is `eval-clone` there, or the Linux path of the option `--clone` of `run-eval.sh`. Each run removes the local branches of the eval clone. If the folder of `--clone` holds a work clone, the script stops with exit code 3. To make a new eval clone, give a folder that does not exist yet. The runs use `~/.cache/plugin-evals/tmp` as the temp folder. These variables change the defaults:

| Variable | Default | What it sets |
| --- | --- | --- |
| `WSL_DISTRO` | `Ubuntu` | The distribution |
| `TOOLS_DIR` | `.cache/marketplace-tools` | The folder of the scripts, relative to the Linux home folder |
| `WSL_UNC_ROOT` | `//wsl.localhost/<distribution>` | The Windows path of the root folder of the distribution |

To free space, delete the folders `bundles`, `out`, and `test-clones` of the tools folder, and each `simple-english-<tag>` folder of an old linter release. If no eval run is active, you can also delete `eval-clone`, and the next run makes it again. Keep `nuget-private`, because it holds the NuGet packages of the unit suite. To clean the temp folder of the eval runs, see [Clean the temp folder](evals.md#clean-the-temp-folder).
