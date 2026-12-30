# Evals

This page is for a contributor who measures a change of a skill, an agent, or a command. It tells you how to run the eval cases and how to compare two commits. To write or change a case, read [Eval cases and graders](eval-cases.md).

An eval case is a prompt and its graders. A grader is a pass or fail test of a run. `claude plugin eval` runs the cases of a plugin and scores them. Each run calls a model on your account, so CI does not run the evals. The docs page [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals) describes the case format.

## Choose the client

Start with the behavior that can break. Choose the least expensive run that can observe it.

| Change | Evidence |
| --- | --- |
| Shared text or logic with the same observable result | One matched model set on Codex or Claude Code. |
| A tool, hook, permission, skill lookup or agent dispatch specific to one client | Run the affected case in that client. Use a real event for a hook. |
| The text that starts a skill: `description` or `when_to_use` | Run the trigger cases in Claude Code. By default, Codex shows the model only the name of a skill, and it never reads `when_to_use`. So a Codex run cannot see a change of this text. |
| Different client paths for the same feature | Run the affected scenarios in both clients. Run common cases once. |
| A grader cannot observe the result | Use a capable runner or add an integration test. Report any remaining gap. |

Use the same model, judge, prompt, fixture, case files, and run count on both sides of each comparison.
Compare each client to its own baseline. Never average scores between clients.
A skipped case, a timeout or an unsupported grader gives no evidence of a pass.
Record the revisions, client versions, model IDs, failures, elapsed time, usage and the reason for the client choice.

For a new unit in an existing plugin, compare the commit before the unit with the candidate.
For a new standalone Claude plugin, use `claude plugin eval <plugin> --ablation with-without`.
For a dependent plugin without a comparable base, use `compare_versions.py baseline` and record that limit.
For Codex, run the same supported case in both checkouts. Save the reports separately.
Use Claude Code for cases that need scaffolds, mock plugins, a tool trace from Claude, or a judge that the Codex runner lacks.

## Choose the command

| Goal | Command |
| --- | --- |
| Check an answer or a supported skill trigger on a Codex model | [Local Codex command](codex-eval.md) |
| Compare a base commit with a head commit | `python3 tests/evals/compare_versions.py run` |
| Record the scores of one commit | `python3 tests/evals/compare_versions.py baseline` |
| Compare result files that you already have | `python3 tests/evals/compare_versions.py compare --base <files> --head <files>` |
| Run the trigger cases of `dev-essentials` | `claude plugin eval essentials/dev-essentials --tag triggers` |

Use the compare script for every plugin with dependencies and for every case that uses a stand-in plugin. The section [Dependencies and stand-ins](#dependencies-and-stand-ins) says why.

## Compare two commits

This example runs the suite of `dev-essentials` at `main` and at `HEAD`:

```bash
python3 tests/evals/compare_versions.py run --plugin essentials/dev-essentials --base main --head HEAD --model <model id> --judge-model <model id> --out <folder>
```

- Pass full model ids. The result files store them, because a comparison is valid only on the same models.
- Both sides run the cases of the head commit.
- The script writes `base.json`, `head.json`, and `report.md` into the `--out` folder. If the folder already holds a result file, the script stops.
- Run the script with `--help` for the rules of the verdict.

## Tune a text against its cases

If you edit a text again because of what its runs show, use this section. An example is the `when_to_use` text of a skill. After some edits, the text can fit the cases that you read and still fail on other requests. A hidden case shows this. It is a case that you do not run or use for an edit until the last comparison.

If you expect a second edit and want to claim a gain, use hidden cases. For a single edit, or for the claim that no case got worse, run the suite one time on both sides.

Before the first edit:

1. Choose the cases for the tuning and at least one hidden case for the same behavior. Do it before you see a score. Prefer a hidden case that the last comparison runs anyway, because it adds no run. If the behavior has only one case, write a second request in other words. It costs six runs, three on each side.
2. Write the hidden cases and the smallest gain that you will act on into the issue or the draft pull request.
3. Run only the tuning cases on the base. If they all pass, there is no better score to find. Stop, or aim for a lower cost at the same score.

In each round, test one idea about why a case fails, in one commit. The commit can change several lines. Describe the behavior in general words, and never copy the content of a failed case into the text. If you only shorten a text, you can test all cuts together. If a case then fails, test the cuts apart.

Do not run a whole suite again to measure the noise. The three runs of each case on the base already show which cases vary. If the runs of a case disagree on a side, run only that case 4 more times on both sides. The report prints the commands for a case where at most two runs differ. It stops at seven runs on each side. This table reads the passes of the base and the head:

| Three runs on each side | Seven runs on each side | Meaning |
| --- | --- | --- |
| 0 and 3 | 2 or fewer, and 7 | A gain. After only three runs, the hidden case must show it too |
| 1 and 3 | 3 and 7 | Not settled. Claim no gain |
| 2 and 3 | 4 or more, and 7 | No clear difference |

For a loss, read the table with the two sides swapped. With seven runs on each side, a difference of five runs or more is clear for each other pair. A smaller one is not settled. The table needs the same count of runs on both sides.

For a cost, compare single runs that took the same route, and count the runs of each route. A run that skips a step can cost less than half.

At the end, run the full suite one time on both sides, with the hidden cases. Then decide:

- If the tuning cases and the hidden cases got better, keep the text.
- If only the tuning cases got better, the text fits those cases. Revert it.
- If a hidden case already passes on the base, it shows only that nothing broke. Say so in the pull request, and claim no wider gain.
- If a case got worse and more runs show the same, revert the edit that caused it.
- If two rounds give no clear gain, stop the edits. Read the failed runs, and sort them by cause: the text, the case or its grader, the environment, or chance. Only the first cause needs another edit.

After you edit a text because of a hidden case, that case is a tuning case. For a new claim, choose a new hidden case.

## Record one commit

To record the scores of one commit with no comparison, use `baseline`. This example records the trigger cases of `dotnet-backend-dev`:

```bash
python3 tests/evals/compare_versions.py baseline --plugin dotnet/dotnet-backend-dev --commit main --model <model id> --judge-model <model id> --tag triggers --out <folder>
```

The command writes `baseline.json` into the `--out` folder. Later, pass the file to `compare --base` or `compare --head`. `baseline` runs the cases of its own commit. So if two commits have different cases, do not compare their baseline files. If an eval fails or writes no case, `baseline` stops with exit code 2.

`run` and `baseline` both take `--keep-temp`, which keeps the run folders. Only `baseline` takes `--ablation none|with-without` (default `none`).

Do not commit a result file. It holds local temporary paths.

## Dependencies and stand-ins

`claude plugin eval` loads only the plugin under test. So a plugin with a dependency reports `dependency-unsatisfied` and does not load. This is a bug of Claude Code ([anthropics/claude-code#114989](https://github.com/anthropics/claude-code/issues/114989)). The compare script works around it in the copy of the plugin that it runs:

- It copies each plugin of `dependencies` in the manifest into `.deps/<name>`, from the same commit. A case lists these copies in the `plugins` field of its `prompt.md`, for example `plugins: ["../../..", "../../../.deps/dev-essentials"]`. A case with no such list loads no plugin at all.
- `--extra-dep <name>` copies a plugin that the manifest does not list. Repeat it for more plugins. The trigger cases of `doc-styles` use it for `dev-essentials`, because `doc-styles` must stay free of dependencies.
- It copies each folder of `tests/evals/stubs/` into `eval-stubs/`. These are stand-in plugins, for example of the GitHub server and of the `gh` CLI. A `run` uses the stand-ins of the head commit on both sides.

To make sure that the `.deps` copy loads, run the probe `probe-reload-plugins` of `dotnet-backend-dev` through the compare script. It costs nothing. See [Probes](#probes).

## Trigger cases

The trigger cases are in `evals/triggers/` of each plugin, with the tag `triggers`. A trigger case tests that the right unit starts for its words. A near-miss case tests that a unit does not start for the words of a neighbor unit. The trigger cases grant no shell tool, so they also run on native Windows. The start cases of `engineering-discipline` are in its behavior suite `evals/engineering-discipline/` instead. Each of their runs needs a repository and the tools to fix code. The near-miss case `mp-near-miss-review` is in the suite `merge-pr`, because it needs the stand-in `github`. The command below cannot load a stand-in.

To run the trigger cases of `dev-essentials`, run this from the repository root:

```bash
claude plugin eval essentials/dev-essentials --ablation none --trust-plugin --no-publish --model <model id> --judge-model <model id> --tag triggers
```

The run writes its results into `evals/results/` of the plugin. Git ignores this folder. To compare only the trigger cases at two commits, add `--tag triggers` to `compare_versions.py run`.

## Behavior suites

A behavior suite is a set of eval cases that runs a workflow skill on a small planted repository. The graders test the result: the files, the commits, the pushes, and the final message. Each suite is in `evals/` of its plugin, and the tag of its cases is the name of the suite.

| Plugin | Suite tags | Where it runs |
| --- | --- | --- |
| `dev-essentials` | The name of each skill or command with a folder in `evals/`, such as `review-loop`, `feature-pipeline`, and `merge-pr`. The tag `composers` covers `compose-pr`, `compose-task`, and the guide draft of `create-documentation`. The tag `create-documentation` selects the other cases of that skill. The tag `compact-hook` selects the case of the `PreCompact` hook | WSL2 or Linux. `create-html-artifact` grants no shell tool, so `cha-30-findings` also runs on Windows. Its `cha-flow-*` and `cha-narrow-*` cases ran only in WSL2, and they need `--scaffold` and `--allow-tools Write Edit` |
| `dotnet-backend-dev` | `write-tests` and `build-guidance` | WSL2 or Linux. The build handoff uses the logs in the prompt and needs no shell |
| `interface-design` | `design-interface`. The tag `di-tuning` selects the cases for an edit of the text, and `di-hidden` the cases for the last comparison | WSL2 or Linux. Run them with `--allow-tools Write Edit`, because each case writes a file. The trigger cases also need `--extra-dep dev-essentials --extra-dep doc-styles` |
| `meetings` | `prepare-meeting` | WSL2 or Linux, because the cases grant `Bash`. Run them with `--scaffold` and `--allow-tools Bash Write Edit` |
| `doc-styles` | `write-for-readers`. The tag `wfr-tuning` selects the cases for an edit of the text, and `wfr-hidden` the cases for the last comparison | WSL2 or Linux. The cases grant no shell tool and write no file |
| `doc-styles` | `style-compare-openbsd`, `style-compare-se`, `style-compare-both`, or `style-compare` for all three | WSL2 or Linux, because the hooks need `python3`. Run them with `--allow-tools Write Edit`, because most cases write a file |

A suite tag also selects the trigger cases of its skill. The tag `composers` selects only the behavior cases. The trigger cases of its skills carry the name of each skill as the tag.

The `create-documentation` suite includes the [Pickup cases](eval-cases.md#mocks-and-prompts). To keep the tested permissions, run the two groups separately with the scaffold and mocks.
Run `pickup-direct` without `Edit` for the publication cases. Run `pickup-control` with `--allow-tools Edit` for the local draft.
The draft must contain only the requested change. Any Pickup call fails the control.

The tag `worktree` selects the cases that make or remove a git worktree, or try to: `gwm-create-include`, `gwm-create-blocked`, `gwm-remove-left-folder`, `it-in-worktree`, `ib-in-worktree`, and `fp-in-worktree`.

A suite that grants `Bash` needs the sandbox of Claude Code, and native Windows has no sandbox. So run such a suite in WSL2 or on Linux. Run it through the compare script, because many cases use a stand-in or a dependency.

## Prepare WSL2

Do these steps one time before the first suite run:

1. Install `bubblewrap` and `socat`. The sandbox needs both.
2. For the `feature-pipeline` and `write-tests` suites, install the .NET SDK 10 outside your home folder. The sandbox cannot read your home folder, so an SDK in `~/.dotnet` does not work. On Ubuntu 26.04, the package `dotnet-sdk-10.0` works. The scaffolds also need `flock` from util-linux, which Ubuntu installs by default.
3. Set `TMPDIR` to a folder outside `/tmp`, `/var/tmp`, `/dev/shm`, and `/run/shm`, and make that folder. The sandbox denies these four folders, and the run folder follows `TMPDIR`. This is a bug of Claude Code ([anthropics/claude-code#104631](https://github.com/anthropics/claude-code/issues/104631)). The compare script stops with a message for such a `TMPDIR`.
4. For the `doc-styles` suites and probes, install Python 3 as `python3` in Linux.
5. Keep the clone for the eval runs in the Linux file system, for example in `~/src`. A file access below `/mnt/c` is slow. See [File storage and performance across file systems](https://learn.microsoft.com/en-us/windows/wsl/filesystems#file-storage-and-performance-across-file-systems).

After an update of Claude Code, you can test for a fix of the `TMPDIR` bug. Run the probe `probe-git-sandbox` one time with no `TMPDIR`, from the repository root, outside the compare script. With the bug, Bash cannot write in the run, and the probe scores 0.50. With `TMPDIR` set, it scores 1.00. So a score of 1.00 with no `TMPDIR` shows that the bug is gone. A run costs about 0.20 to 0.30 USD with an agent of the Opus family.

```bash
env -u TMPDIR claude plugin eval essentials/dev-essentials --case probe-git-sandbox --scaffold --runs 1 --ablation none --trust-plugin --no-publish --allow-tools Bash Write Edit --model <model id>
```

A `wsl.exe` command from Windows starts in the current Windows folder. So start each such command in the Linux home folder. If a command such as `git clone` starts in a Windows folder, WSL also shows a performance tip in Windows.

- In Git Bash or PowerShell, write `wsl.exe --cd '~' -e bash -lc '<command>'`. Keep the quotes around `~`, because Git Bash changes a bare `~` to the Windows home folder.
- In `cmd.exe`, write `wsl.exe --cd ~ -e bash -lc "<command>"`.

To get a branch of a Windows clone into the Linux clone, use a git bundle:

```bash
# In Git Bash, in the Windows clone:
git bundle create //wsl.localhost/<distribution>/home/<user>/work.bundle main <branch>
# In the Linux clone:
git fetch ~/work.bundle '+refs/heads/*:refs/remotes/win/*'
```

The fetch puts the branch at `win/<branch>`. Pass that name to `--commit`, `--base`, or `--head`. Do not pass a plain name such as `main`, because the fetch does not move a local branch of the Linux clone. The scripts in `tools/wsl/` do these steps for you: see [Maintainer tools](tools.md#run-the-unit-suite-and-eval-runs-in-wsl2).

## Run a suite

This example runs the `review-loop` suite in WSL2:

```bash
export TMPDIR=$HOME/.cache/plugin-evals/tmp
mkdir -p "$TMPDIR"
python3 tests/evals/compare_versions.py baseline --plugin essentials/dev-essentials --commit <branch> --model <model id> --judge-model <model id> --scaffold --runs 3 --concurrency 3 --max-cost-usd <usd> --tag review-loop --out <folder> --allow-tools Bash Write Edit
```

- `--scaffold` makes each case build its repository with its `scaffold.sh`.
- `--allow-tools` grants the tools, because a run asks for no permission and grants no shell tool by default.
- If the shell does not find `claude`, pass its path with `--claude`.
- The case `rl-workflow-request` needs the grant `Workflow`. Run it with its own command, with `--case rl-workflow-request` and `--allow-tools Bash Write Edit Workflow`. In the suite run above, it tests only the request in words.

## Cost ceiling of a queue

`--max-cost-usd` sets a cost ceiling for one `claude plugin eval` command. The eval tool tests the ceiling before each run starts, so the runs that already started finish. So the spend can go over the ceiling by at most the runs in flight: one run, or up to `--concurrency` runs. A run that goes over gets no paid grader (`llm` or `baseline`), and the free graders still score it. Then the tool starts no new run and exits with code 2. Its result holds the finished runs, with `"partial": true` and `"partialReason": "cost_ceiling"`.

So one command can run a whole queue of runs under a cap. A headroom keeps the overrun inside the cap. The headroom is the concurrency times the unit cost. The unit cost is the highest cost of one run of the cases of the command, not the mean.

1. Find the unit cost of each case of the command, for example in an earlier result file with `python3 -I tools/eval_results.py runs <file>`.
2. Compute the ceiling. Give the cap of the queue, the unit cost, the concurrency of the command, and the result files of the queue so far:

   ```bash
   python3 -I tools/eval_results.py ceiling --cap <USD> --unit <USD> --concurrency <n> <results folder>/*/*.json
   ```

   The script prints the line `--max-cost-usd <value>`. The value is the cap minus the spend so far, minus the headroom. If no room is left, the script exits with code 3.
3. For `compare_versions.py run`, also pass `--sides 2`, because the ceiling holds for each side. The script then splits the rest of the cap between the two sides, and gives each side its own headroom.
4. Pass the printed value as `--max-cost-usd` of the command.

The report of `compare_versions.py run` can print commands that run the unclear cases again. Each one repeats the `--max-cost-usd` of the first command. Before you run such a command, compute the ceiling again, and replace that value.

If the ceiling stops a `compare_versions.py baseline` command, the script names the stop and exits with code 2. The result file holds the finished runs, and `eval_results.py runs` prints a `PARTIAL` line for it. A `run` command names a side that stopped early, and still writes its report. The report compares only the cases with scored runs on both sides. If the head side stopped before a case that the base side scored, the report gives no verdict, and `--fail-if-worse` exits with code 1.

## Run the main cases on a new model

When a new model comes out, [`AGENTS.md`](../AGENTS.md) asks for this run. The run shows which units start for the wrong request or fail on that model. It compares no two commits, so it needs no base.

The main cases are:

- Each trigger case of each plugin, with the tag `triggers`, and `mp-near-miss-review`.
- One case of each main workflow: `rl-off-by-one`, `rirr-retry-limit`, `ppc-autonomous-push`, `fp-e2-fork-pr`, `it-no-worktree`, `ib-no-worktree`, and `bh-flow`.

Run each case one time with `baseline`. For a new eval agent or a new main model of sessions, pass the new model as `--model`. For a new judge, pass it as `--judge-model`. Give the other option the model of the last run:

```bash
python3 tests/evals/compare_versions.py baseline --plugin <plugin folder> --commit main --model <agent model id> --judge-model <judge model id> --scaffold --keep-temp --runs 1 --case <case> --out <results folder>/<plugin>-<case>
```

- A workflow case also needs `--allow-tools Bash Write Edit`.
- A trigger case of `doc-styles` also needs `--extra-dep dev-essentials`. See [Dependencies and stand-ins](#dependencies-and-stand-ins).
- To keep the spend under a cap, give each command a ceiling, as [Cost ceiling of a queue](#cost-ceiling-of-a-queue) says.
- Two plugins can have a trigger case with the same name. So name each `--out` folder by the plugin and the case.
- A case that scores 1.00 is done. Give a case with a lower score one more run.
- If a case fails two times, run it one time with the old model at the same Claude Code version. If that run fails too, the case is stale, and the model is not the cause.
- Before a verdict on a failed grader of a long run, replay it. See [Replay graders on kept runs](eval-cases.md#replay-graders-on-kept-runs).

The first model run was in November 2026. Its agent was a model of the Fable family, and its judge was a model of the Sonnet family. Each case scored 1.00.

| Part | Runs | Cost (USD) | Time of the runs |
| --- | --- | --- | --- |
| The trigger cases | 52 | 23.33 | About 17 minutes |
| The workflow cases | 7 | 19.37 | About 27 minutes |

A trigger run cost 0.21 to 1.35 USD. A workflow run cost 1.42 to 4.36 USD and took 73 to 431 seconds. Three of the workflow cases also ran with an agent of the Opus family at the same commit. Those runs cost about half as much, and each one took as long or longer.

## Probes

The probes are cheap cases that test the run environment, not a skill. They are in `evals/probes/` of each plugin, with the tag `probe`. Before the first paid suite run on a new machine, run them with the same command and `--tag probe`.

The probes `probe-reload-plugins` of `dev-essentials` and `dotnet-backend-dev` cost nothing and take a few seconds. Their prompt is the built-in command `/reload-plugins`, which runs with no model call. The reply counts the loaded plugins, skills, and agents.

- The probe of `dev-essentials` reads the counts. So if a skill, a command, or an agent of the plugin does not load, a grader fails. The skill count also holds the commands, and the agent count also holds the built-in agents of Claude Code. `ReloadProbeTests` in `tests/test_eval_cases.py` keeps the counts of the graders equal to the files of the plugin. So after you add or remove a skill, a command, or an agent of `dev-essentials`, change the counts in its graders.
- The probe of `dotnet-backend-dev` loads the `.deps` copy of `dev-essentials`. Its graders read only the plugin count and a load error line, with the pattern `errors? during load`. If the copy does not load, the reply counts no plugin and names a load error.
- `BUILT_IN_AGENTS` in `tests/test_eval_cases.py` holds the count of the built-in agents of Claude Code. If an update of Claude Code changes that count, the agent grader of `dev-essentials` fails with no defect of the plugin. Then change that constant and the agent count in the grader. A run of the probe with `--ablation with-without` shows the count of the built-in agents in the reply of its arm with no plugin.
- A `compare_versions.py run` gives the cases of the head to both sides. If a branch adds or removes a unit of `dev-essentials`, the base side fails the count graders. That change of score is expected.

The probe `probe-regex-pool` of `dev-essentials` also costs nothing. Its scaffold writes a text of 3,000,000 characters, so pass `--scaffold`. It shows that the engine of the regex graders finds a match on that text. The grader `short-text` must always pass. With Claude Code 2.1.334, `long-text` failed with the default memory pool of the engine. With 2.1.358, it passes with 1 MiB, 192 MiB, and 1 GiB. So on this version, the probe does not show whether the variable of the pool has an effect. To try another pool, set the variable in the Linux shell of the compare script:

```bash
BUN_JSC_maxRegExpStackSize=201326592 python3 tests/evals/compare_versions.py baseline --plugin essentials/dev-essentials --commit HEAD --model <model id> --judge-model <model id> --case probe-regex-pool --scaffold --runs 1 --out <folder>
```

For a run through `run-eval.sh` in Git Bash, also set `WSLENV=BUN_JSC_maxRegExpStackSize`. Without it, WSL2 does not get the variable. [Long traces](eval-cases.md#long-traces) has the limits that the pool moves and the limits that stay.

Run the probes of `doc-styles` in WSL2 or on Linux. On native Windows, its Python hooks gave no message in a run. Issue [#151](https://github.com/Vasar007/vasar-plugins-marketplace/issues/151) has the evidence.

## Clean the temp folder

The temp folder of your eval runs is the folder that `TMPDIR` names, for example `~/.cache/plugin-evals/tmp`. Nothing cleans this folder. `claude plugin eval` makes one `claude-eval-*` run folder in it for each run, and deletes it at the end of the run. With `--keep-temp`, it keeps the run folder and prints its path. A kept run folder holds the trace of the run in `out/trace.jsonl`. The kept folder is read-only, and its `sealed/` folder has no permissions, so a plain `rm -rf` cannot delete it.

The folder also collects leftovers: the run folders of stopped runs, the `compare-versions-*` copies of the compare script, and temporary files of .NET, NuGet, and Python. After some weeks, it can hold thousands of entries and several GB.

The steps below keep each entry that one of your notes names, and delete each other entry. A note is a `.md` or `.txt` file in which you wrote the path of a run folder, for example to read its trace later. The steps do not follow a link, and they read only UTF-8 text. A name that touches a letter, a digit, or `_` in a note does not count.

Do these steps in one shell of WSL2 or Linux:

1. Set the three folders. `EVAL_TMP` is the temp folder of your eval runs. `NOTES` is the folder of your notes. `LISTS` is a folder for the lists of the cleanup, outside `EVAL_TMP`.

   ```bash
   EVAL_TMP="$HOME/.cache/plugin-evals/tmp"
   NOTES="$HOME/eval-notes"
   LISTS="$HOME/.cache/plugin-evals/clean"
   ```

2. Make sure that no eval run is active. If the command prints a process, wait until that process ends.

   ```bash
   pgrep -af '[p]lugin eval|[c]ompare_versions\.py (run|baseline)' || echo "No eval run is active."
   ```

3. Make the lists. First the command deletes the lists of an earlier cleanup. `keep.txt` holds the entries that stay, and `delete.txt` holds the entries that go. If `EVAL_TMP` holds no `claude-eval-*` folder, the command stops. If `EVAL_TMP` is `/`, your home folder, or a system temp folder, the command also stops. The lists leave out a name with a line break. If the command prints the `Stop:` line, do not do steps 4 and 5.

   ```bash
   rm -f -- "${LISTS:?}/all.txt" "$LISTS/keep.txt" "$LISTS/delete.txt"
   if [ -n "$(find "${EVAL_TMP:?}" -maxdepth 1 -name 'claude-eval-*' -print -quit)" ] && [ -d "${NOTES:?}" ] \
     && ! printf '%s\n' / /tmp /var/tmp /dev/shm /run/shm "$(realpath -- "$HOME")" | grep -qxF -- "$(realpath -- "$EVAL_TMP")"; then
     mkdir -p "${LISTS:?}"
     find "$EVAL_TMP" -mindepth 1 -maxdepth 1 ! -name "$(printf '*\n*')" -printf '%f\n' | sort > "$LISTS/all.txt"
     grep -rhoFw -f "$LISTS/all.txt" --include='*.md' --include='*.txt' "$NOTES" | sort -u | comm -12 "$LISTS/all.txt" - > "$LISTS/keep.txt"
     comm -23 "$LISTS/all.txt" "$LISTS/keep.txt" > "$LISTS/delete.txt"
     wc -l "$LISTS/keep.txt" "$LISTS/delete.txt"
   else
     echo "Stop: EVAL_TMP is not the temp folder of your eval runs, or NOTES is not a folder."
   fi
   ```

4. Read `keep.txt` and `delete.txt`. This command prints the size of the entries in `delete.txt`. The command cannot read the `sealed/` folders, so the real size is larger.

   ```bash
   (cd -- "${EVAL_TMP:?}" && tr '\n' '\0' < "${LISTS:?}/delete.txt" | du -sch --files0-from=- 2>/dev/null | tail -n 1)
   ```

5. Delete the entries in `delete.txt`. The command works only in `EVAL_TMP`. If an eval run is active, the command stops. It gives each listed folder write permission, and then it deletes the folder. It does not follow a symbolic link out of `EVAL_TMP`.

   ```bash
   (
     cd -- "${EVAL_TMP:?}" || exit 1
     if pgrep -f '[p]lugin eval|[c]ompare_versions\.py (run|baseline)' > /dev/null; then echo "An eval run is active. Nothing is deleted."; exit 1; fi
     while IFS= read -r name; do
       if [ -d "$name" ] && [ ! -L "$name" ]; then chmod -R u+rwX -- "$name"; fi
       rm -rf -- "$name"
     done < "${LISTS:?}/delete.txt"
   )
   ```
