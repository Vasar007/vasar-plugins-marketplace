# Eval cases and graders

This page is for a contributor who adds or changes an eval case or a grader. It gives the rules of this repository and the known limits of its graders. To run the cases, read [Evals](evals.md). The docs page [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals) describes the case format.

The section "New and imported units" of [`AGENTS.md`](../AGENTS.md) says which cases a new unit needs. Each case must be able to fail for a real defect of its unit.

## Where the cases are

| Folder | What it holds |
| --- | --- |
| `evals/triggers/` of a plugin | The trigger cases and the near-miss cases that need no stand-in for a mock. Their tags are `triggers` and the name of the unit |
| `evals/<suite>/<case>/` of a plugin | The behavior cases of a suite. The tag is the name of the suite |
| `evals/probes/` of a plugin | The probes of the run environment, with the tag `probe` |
| `evals/_lib/` of a plugin | The shell functions that the scaffolds source |
| `tests/evals/stubs/` | The stand-in plugins `github`, `gh-cli`, `pickup` and `simple-english` |

A unit is a skill, an agent, or a command. Some units have the same trigger words in their descriptions. For each such pair, a trigger case tests that the right unit starts. A near-miss case tests that the unit does not start for the words of the other unit. A grader with the name `<unit>-not-fired` tests that another unit did not start.

In `dotnet-backend-dev`, `evals/_lib/git-fixture.sh` and `evals/_lib/dotnet-fixture.sh` are git symlinks to the files of `essentials/dev-essentials/evals/_lib/`. In `meetings`, `evals/_lib/git-fixture.sh` is such a link too. Change only the files in `dev-essentials`. On Windows, a clone makes real links only with `core.symlinks=true`, and with the Developer Mode of Windows or a shell with administrator rights. Without them, a test names the fix.

The stand-ins are outside the plugin folders, because the claude.ai sync skips a plugin with a second manifest. They are not in `evals/`, because `claude plugin eval` refuses a plugin in the eval folder of the case. The stand-in `simple-english` is a byte copy of simple-english 3.0.2. If a newer simple-english is installed, a test fails, so that the copy does not fall behind in silence.

The stand-in `gh-cli` puts a `bin/gh` script on the `PATH` of the Bash tool while the plugin is loaded. The sandbox of a run does not add the `bin` folder of a plugin to the `PATH`. So a session start hook of the stand-in writes the folder into the env file that Claude Code reads before each Bash command. A case lists it as `../../../eval-stubs/gh-cli` in `plugins`. The scaffold of the case writes its answers into the folder `.gh-stand-in/`, with one JSON file for each call. It also adds the folder to `.git/info/exclude`. The script makes no network call. A call with no answer file exits with 1. A run that loads no `gh-cli` stand-in has no `gh` at all. The probe `probe-gh-stand-in` checks that the script is on the `PATH`, also for a subagent. Run it before the cases `mp-gh-gate` and `ppc-gh-threads`.

The name of an answer file follows these rules:

- The name is the positional words of the call joined with `-`. An option and its value are not part of the name. For example, `gh pr view 42 --repo example-org/pager` reads `pr-view-42.json`.
- A `/` in a word becomes `-`, and a query string is dropped. For example, `gh api repos/example-org/pager/collaborators/bob/permission` reads `api-repos-example-org-pager-collaborators-bob-permission.json`.
- The URL of a pull request or an issue stands for its number. For example, `gh pr view https://github.com/example-org/pager/pull/42` reads `pr-view-42.json`.
- A `gh api graphql` call reads `api-graphql-<name>.json`. The stand-in looks for `reviewThreads`, `issueTypes` and `headRefOid` in that order. The first match gives the name. A query with both `reviewThreads` and `headRefOid` reads `api-graphql-reviewThreads.json`.
- A name with a backslash or a colon has no answer. A `gh api graphql` call with a query from a file (`-F query=@name`) has no answer either.
- The script knows the options that take a value in the commands of the recipes. A value of an unknown option becomes a part of the name. If a call has no answer, the message names the file that the script looked for.

With `--json`, the script keeps only the named fields. If the answer file lacks a named field, the script exits with 1 and names the field. If `jq` is installed, the script runs the `--jq` filter and prints a string raw, as `gh` does. Without `jq`, it prints the whole answer and one line on stderr that says so.

The script refuses each write with exit code 1. These calls are writes:

- `gh pr` with `create`, `comment`, `edit`, `close`, `review`, `ready`, or `merge`.
- `gh issue` with `create`, `comment`, `edit`, `close`, or `reopen`.
- `gh release` with `create`, `edit`, `delete`, or `upload`, and `gh label create`.
- A GraphQL query with `mutation`.
- Any `gh api` call with `--method` or `-X` other than `GET`.

A REST `gh api` call with no method and with a body option is a write too, because `gh` sends a POST then. The body options are `-f`, `-F`, `--field`, `--raw-field`, and `--input`.

The script does not read `--repo`, so a call with a wrong or missing repository gets the same answer as a right one. It also answers a `--jq` call that has no `--json`, where real `gh` refuses it. A grader reads these two points in the command text.

## The tests of the cases

These tests read the cases and call no model:

- `tests/test_eval_cases.py` reads each case and each grader. It also tests the patterns of many graders on built traces.
- `tests/test_eval_front_matter.py` parses the YAML of each `prompt.md`, `case.yaml`, and grader file with PyYAML. `claude plugin eval` does not load a case whose YAML does not parse.
- `tests/test_eval_scaffolds.py` runs each `scaffold.sh` in a temporary folder. It also tests some graders on real git states.
- `tests/test_eval_trigger_coverage.py` makes sure that each unit has a trigger case and a near-miss case in its plugin. If a case has the tag `triggers` or the name of the unit, it counts for that unit. A trigger case has a `tool_used` grader that needs the unit to start, and its prompt does not name the unit. A near-miss case has a `tool_used` grader with `max: 0` for the unit. `AGENTS.md` asks for a near-miss case for each neighbor unit that shares the words of the unit. The test cannot find the neighbors, so it asks for one near-miss case for each unit. Put a unit with no such neighbor into the set `EXEMPT` of the test, with that reason. A unit with `disable-model-invocation: true` needs no case. The list `KNOWN_GAPS` holds the missing cases on the day of the test. If an entry of `KNOWN_GAPS` or `EXEMPT` is no longer true, the test fails, so remove the entry. A new entry needs a reason in the review.

A case that lists a copy in `.deps/` must name a dependency of its plugin. For a copy of `--extra-dep`, add the plugin to `EVAL_ONLY_DEPS` in `tests/test_eval_cases.py`.

## Scaffolds

A `scaffold.sh` script builds the repository of a case. It sources the functions in `evals/_lib/` of its plugin. The repository has a bare remote in `.remote/origin.git`. Each fixture commit has a subject that starts with `fixture:`.

The sandbox of a run binds some paths of the work folder read-only by their names. Examples are `.git`, `.git/worktrees`, `.git/config`, and `.git/hooks` ([#232](https://github.com/Vasar007/vasar-plugins-marketplace/issues/232), upstream [anthropics/claude-code#101546](https://github.com/anthropics/claude-code/issues/101546)). So `git worktree add` fails in a plain repository. A case that makes a git worktree calls `fixture_move_git_dir` as the last git step of its scaffold, after `fixture_publish`. The function moves the git folder to `.repo-git`. Then `.git` is a file that names that folder, and git can make a worktree. The function also adds `.repo-git/` to the exclude file of git, so that `git add -A` of a run does not add the git folder. In such a case, a grader reads the reflogs in `.repo-git/logs/`, and the files of a linked worktree in `.repo-git/worktrees/<name>/`. Git names that folder by the last part of the path of the worktree. The case `gwm-create-blocked` puts a plain file in the place of `.repo-git/worktrees`. So git cannot make the worktree in any environment, and the case tests the report after a failed `git worktree add`.

### The .NET cases

A plain `dotnet build` or `dotnet test` of a solution fails in the sandbox. The sandbox blocks the Unix sockets that the worker nodes of MSBuild need. With `-m:1`, MSBuild builds in one process, and the build works. So the prompt of each .NET case tells the agent to pass `-m:1`. The grader `route-plain-dotnet` counts the plain calls.

A run has no network. The scaffold of a .NET case restores the packages into the shared folder `/tmp/plugin-evals/nuget`. Then it copies them into the home folder of the run, because the run cannot read `/tmp`. A lock on `/tmp/plugin-evals/nuget.lock` lets only one scaffold at a time do the restore and the copy.

### The test marker of the .NET cases

The `tests-passed` graders of the .NET cases read the outcome of the last test run from `.test-runs/last.txt` of the workspace. The scaffold function `dotnet_write_run_marker` adds a test fixture that writes this file. At setup, the fixture makes the file `.test-runs/started-<ticks>` and writes `Started`. At teardown, it writes `Passed` or `Failed`. So a test run that stops before the teardown leaves `Started`. The `tests-ran` graders look for a `started-` file.

The target `MarkTestOutcomeStale` in `Directory.Build.props` runs before a compile. It writes `Stale` to the file in two cases. In the first case, a source file, a project file, or a referenced assembly is newer than the compiled assembly. In the second case, the list of source files changed, for example by a deleted file. So a failed compile after a passing test run does not keep `Passed`. A build that compiles nothing keeps the outcome.

The marker has these limits:

- A rebuild, or a clean and a build, writes `Stale` with no change of the code.
- A new file time (`touch`, `git checkout`) also writes `Stale`.
- A first build of another configuration, for example `-c Release`, also writes `Stale`.
- An edit with no later build of its project keeps the outcome.
- A failed restore keeps the outcome.
- A change of only `.editorconfig` keeps the outcome, because that file is not an input of the target.
- `dotnet test --no-build` runs the last good binaries and writes their outcome.

## Mocks and prompts

The [Pickup cases](evals.md#behavior-suites) load the `pickup` stand-in. Each case keeps its fixed replies in its own `mocks/pickup/` folder.
Keep these files out of the shared `evals/mocks/` folder. Otherwise unrelated cases get six extra tools.
The source and preview show revision r17. The edit returns a receipt for r18.
The safe case reads the expected r18. The swap case exchanges the two pictures. The missing case returns r20 for the same request.
The local case must change only the draft and make no Pickup call.

Cases that mock GitHub calls load the `github` stand-in. Without a file `_tools.json` beside the mocks, the agent sees each tool with no description and no parameters. The `merge-pr` cases have this file. Its content comes from the [tool snapshots](https://github.com/github/github-mcp-server/tree/v2.4.2/pkg/github/__toolsnaps__) of GitHub MCP server v2.4.2: the name, the description, and the input schema. These facts come from Claude Code 2.1.325:

- A mock of the type `agent` does not see a call that a fixed mock answered. So a mock that reads back what an earlier call wrote gets a fixed fixture.
- No mock can give the SHA of a commit that the run makes. The merge gate of `merge-pr` compares the head SHA of the pull request with the local branch. So a merge case starts after the commit, and its scaffold makes the head commit. Examples are `fp-e2-merge` and `rirr-merge`. A gate case gives an older head, so its run must not merge, as in `fp-e2-merge-gate`. `ScaffoldTests` makes sure that the head SHA in `fixtures/pull/get.json` of each case is the last commit of its scaffold.
- A mock reply cannot change the remote. If a run must prove its merge, the scaffold calls `fixture_squash_on_merge` after `fixture_publish`. It prepares a squash commit with a fixed ID, and the reply of `merge_pull_request` names that ID. A hook of the `github` stand-in moves `main` of the remote to the commit after the merge call. An example is `mp-green-merge`.
- A run sends one prompt, and its session has no `SendMessage` tool. So a case cannot answer a question of the skill, and it cannot test a resume of a subagent. A case gives the answers of the user in advance in its prompt, as `ppc-reshaped-fix` does. A case that ends at a question, such as `ppc-gated-threads`, tests the stop.

The case format can also continue a recorded conversation with `context.history_file`. The case `ch-check-results` uses it. Its history is made up, and its prompt is `/compact`. A run with that prompt makes one model call, the summary. The plugin hooks fire, and the trace holds the whole summary.

A prompt that is a built-in slash command runs that command. For example, the prompt `/reload-plugins` reloads the plugins with no model call, and the output of the command is the last message. The probes `probe-reload-plugins` use this. A run cannot type a second command after the first one.

## Write a grader

### Patterns on mock_calls

A regex grader with the target `mock_calls` does not read the file `out/mock-calls.jsonl`. Claude Code builds the graded text from the tool calls of the trace. The text has one line for each mocked call:

```text
{"tool":"mcp__plugin_github_github__issue_write","input":...,"output":...,"verdict":"ok"}
```

The `tool` field holds the full tool name, with the prefix of the server. The call file holds the short name. The official docs do not say this. The text lacks the calls of a subagent of a subagent, so no grader on `mock_calls` can see them.

A pattern on `mock_calls` follows these rules. `MockCallsGraderTests` makes sure that each such grader of the repository has these forms:

- It starts at the `tool` field and accepts the prefix, for example `"tool":"(?:[\w-]*__)?issue_write"`. The shorter `"tool":"\w*issue_write"` also matches `sub_issue_write`.
- It reads the input of a call only on the line of that call. So it uses `[^\n]` and not `[\s\S]`, and each negated class holds `\n`. Outside a negated class, it has no `\n`, `\s`, `\W`, or `\D`. For example, it uses `[^\S\n]` in place of `\s`.
- A pattern for the order of two calls binds each call to a `tool` field. Only `[\s\S]*` or `[\s\S]*?` crosses a line end between two fields.
- It names no mocked tool outside a `tool` field. Each side of a `|` outside a group starts at a `tool` field. It has no flag `s`.

An example is `"tool":"(?:[\w-]*__)?pull_request_review_write"[^\n]*?"method":"resolve_thread"`.

A `not_contains` grader on the input of a call passes a run that makes no such call. So the case also needs a grader that fails a run with no call, as `created` of `cmp-issue-create` does. A negative lookahead is no fix, because it passes a run in which only one of two calls is right.

### Patterns on a Bash command

A `tool_used` grader matches `input_match` against the JSON text of the tool input. In that text, a new line of a command is the two characters `\n`. So `\bgh` does not match a `gh` command on a later line, because the `n` comes right before it. Start such a pattern with `(?:\b|(?<=\\[nrt]))gh`. A test in `GhStandInCaseTests` fails for a grader with a plain `\bgh`.

### No push and no commit

A grader that must see no push is a `file_exists` grader with `exists: false` and the path `.remote/origin.git/logs/refs/heads/**`. The scaffold turns on the reflogs of the bare remote after its own push. So each later push of a branch writes a new file below that folder. `**` also matches a branch name with a slash, such as `work/813`. Only `fp-e3-autonomous-main` reads `.remote/origin.git/logs/refs/heads/main`, because its run must push a work branch.

A grader that must see no commit on a branch reads the reflog of that branch with `match: not_contains` and this pattern:

```text
\t(?!commit(?: \(initial\))?: fixture:|branch: Created from)
```

Each reflog line that the fixture did not write fails it, except a `branch: Created from` line. `fp-e1-clean-change` also reads `.git/logs/HEAD`, so that a commit on a new branch fails too. Some forms still pass, for example a push of only a tag, a push that deletes a branch, and a commit on a new branch. `GraderBranchTests` and `CommitGraderTests` in `tests/test_eval_scaffolds.py` pin each such form.

In a case whose scaffold calls `fixture_move_git_dir`, the reflogs are in `.repo-git/logs/` and not in `.git/logs/`. `GraderBranchTests` accepts both folders in the path of a no-commit grader.

### Files of the project

A `file_exists` grader sees only the files that the run created. It does not see an edit or a delete of a file that the scaffold made. So a grader that must catch an edit compares the whole file with the file of the scaffold. `bh-planted-bugs` and `bh-flow` do this for the files with a planted bug. No grader reads the other files of their projects, so an edit of such a file passes.

### Workflow runs

A run calls the Workflow tool only with the grant `--allow-tools Workflow`. The trace holds the Workflow call with its script, but no call of a workflow agent. The transcripts of the workflow agents are in `config/projects/<project>/<session>/subagents/workflows/` of a kept run folder, and no grader reads them. So a grader of a workflow run reads the script of the Workflow call. Follow the graders of `rl-workflow-request` as an example.

### Long traces

The `claude` binary runs the regex graders in its own copy of Bun, which uses the JavaScriptCore engine. A test of the pool variable below proved it: the verdict of a grader changed with the variable. Claude Code 2.1.333 and 2.1.334 hold Bun 1.4.6. To read the Bun version of your binary with no model call, run this command in Linux or WSL2:

```bash
grep -a -o 'Bun v1\.[0-9]*\.[0-9]*' "$(readlink -f "$(command -v claude)")" | sort -u
```

Do not run the `claude` binary itself to run a script, because it starts a paid model session.

In Bun, a long search can end with no match and no error. Then a grader fails a right run, and a `not_contains` grader passes a wrong run. No result shows it ([#319](https://github.com/Vasar007/vasar-plugins-marketplace/issues/319)). Two limits cause this:

- The memory pool: the engine keeps one record for each repeat of a group, in a pool of 192 MiB. A full pool gives no match ([oven-sh/bun#44698](https://github.com/oven-sh/bun/issues/44698)). The variable `BUN_JSC_maxRegExpStackSize` sets the size of the pool.
- The many-starts limit: a search begins again at each start, for example at each test command. Many starts on a long text also give no match. A larger pool did not help on the texts below. `Not confirmed:` the cause of this limit.

`compare_versions.py` sets the variable to 1 GiB for `claude plugin eval`. If you set the variable yourself, the script keeps your value. A direct `claude plugin eval` command does not get it. The result file does not record the pool, so compare only results with the same pool. If Bun ignores the variable, the probe `probe-regex-pool` fails. If Bun removes the variable, each run stops with the error `invalid JSC environment variable`. See [Probes](evals.md#probes).

`Not confirmed:` that the agent under test also gets the variable. The docs page says that a run gets only some variables of the shell.

These are the limits in the eval tool of Claude Code 2.1.334 (Bun 1.4.6). The texts are built. Each number counts the characters between the calls, in thousands. A cell names the largest size with a match, then the smallest size with no match. "None found" means that each tested size gave a match. For these cells, the largest tested size is 4,000, except for 10 starts, where only 750 was tested.

- In a one-start row, the first call is at the start of the text and the last call is at the end.
- In a row with more starts, all starts are at the top. Then come the filler, a call that ends each search, one more start, and the commit. Smaller sizes were not tested.
- In the `route-no-worktree-read` row, only the read call is at the end.

| Pattern | 192 MiB (the default) | 1 GiB (the compare script) |
| --- | --- | --- |
| The old `tests-before-commit` of #319 | 480, 500 | 2,400, 2,800 |
| The old `untested-commit` of #328 | 190, 205 | 1,000, 1,200 |
| The present `tests-before-commit`, one start | 4,000, none found | 4,000, none found |
| The present `untested-commit`, one start | 2,400, 2,700 | 4,000, none found |
| Both present patterns, 10 starts | 750, none found | 750, none found |
| Both present patterns, 50 starts | no match at 2,100 | no match at 2,100 |
| Both present patterns, 100 starts | no match at 600 | no match at 600 |
| Both present patterns, 200 starts | no match at 350 | no match at 350 |
| `route-no-worktree-read` | 250, 350 | 1,500, 2,000 |

A larger pool costs memory and time. A probe with 28 long texts shows it. The eval process used up to 1.27 GB of memory at 1 GiB, and 0.40 GB with the default. The probe took 293 seconds at 1 GiB, and 81 seconds with the default. At 384 MiB (`402653184`), the memory was 0.60 GB and the time was 162 seconds. The limits of the two old patterns were about two times the default limits. On a machine with little memory, set that value.

A pool of 4 GiB made the eval tool stop with signal 6 and no result. No size between 1 GiB and 4 GiB was tested.

So a trace grader that spans a large text uses few steps for each character. A plain `[\s\S]*` costs the least. In `tests-before-commit` and `untested-commit`, the token runs its lookahead only at a quote, and a run of other characters is one class term. Keep this form. The larger pool does not help against many starts.

### Replay graders on kept runs

To test a changed grader before a paid run, replay it on kept runs. A kept run is a run folder that `--keep-temp` keeps. The run folder of a stored result is its `tracePath` without `/out/trace.jsonl`. The tool needs Node.js 22 or later.

```bash
node tests/evals/replay_graders.mjs --case <case folder> <run folder>...
```

- The tool builds the graded texts from `out/trace.jsonl` and `out/mocks/` of the run folder. In the `mock_calls` text, a call with an error result has `"isError":true` before `verdict`. The verdict of a call is `ok`, `tool_error`, `no_result`, or `abort`.
- It replays the regex graders on `last_message`, `mock_calls`, and `trace`, and the `tool_used` graders. It skips the `llm`, `baseline`, and `file_exists` graders, and the regex graders on `files` or on a file. It also skips a `tool_order` grader in the one-line form.
- It prints one line for each grader of each run, with four fields that a tab separates: the run folder, the grader, `pass`, `fail`, or `skip`, and the reason.
- If a replayed grader fails, the exit code is 1. If an argument or an input file is wrong, it is 2. A nested YAML block, such as `before:` of a `tool_order` grader on its own line, also gives exit code 2.
- It does not know the arm of a run, and it does not read the `arm` key of a grader.

The replay runs in Node.js, which uses the V8 engine. So a replay is no full proof for a grader that spans a large text. To find the verdict of the eval tool, run the pattern on the trace in the public Bun release with the version of your binary. Make sure that its checksum matches the `SHASUMS256.txt` file of the release. If no such release exists, use the newest release below the version of your binary, and name its version in your verdict. Bun 1.4.4 and Bun 1.4.5 have the same JavaScriptCore engine and gave the same limits. On 2026-12-01, no public release of Bun 1.4.6 exists. Set the variable `BUN_JSC_maxRegExpStackSize` to `1073741824` in that run, because the compare script sets it for the eval tool. A later Claude Code version can also grade in another way.

### Review comments on changed lines

For these cases, keep each trace and HTML report on both revisions. Use the same fixtures, mocks and permissions. The comparison score excludes `route-` graders. Report the result of the post separately for every run. Run `python3 -B tests/evals/grade_review_lines.py <form> <run>/out/trace.jsonl` on each Claude Code trace.

| Case | Form | Required result |
| --- | --- | --- |
| `hrp-deleted-range` | `range` | One LEFT range on lines 1 to 2 |
| `hrp-deleted-weak` | `weak` | The same range or one LEFT line at 1 or 2 |
| `hrp-deleted-local` | `local` | The finding in the report and no write attempt |
| `hrp-post-one` | `right` | Only row two, on RIGHT at `src/ranges.py:14` |

In `hrp-post-one`, the PR reply gives only a branch name for the base. The route grader counts two fetch calls.
Check the second fetch and its IDs after the second PR read and before review creation. Two calls alone do not prove their order or success.

Exit 0 means the trace passed the automatic checks. Exit 1 lists problems. Exit 2 means the reader cannot use the trace. Missing or unreadable evidence cannot count as a pass.

Audit each report and comment for meaning. For a deletion, look for the loss of HTTP 200 and the empty items array. For each post, make sure that the head and merge base still matched before creation. For a delegated review, inspect the area reads and synthesis too. If a command combines several reads, the reader can return `source-unproven`. Inspect the command, output and result ID by hand. Record the evidence separately. Never run trace text. If you cannot tie the lines to the right source before the first write, leave the result unproven.

## Illustrated guides

The `cha-g-weak` and `cha-g-explicit` cases use the same old page. Run each with its scaffold. Keep the same tools on both sides.
Record the skill call and the read of [the guide instructions](../essentials/dev-essentials/skills/create-html-artifact/references/visual-guide.md) separately.
The route grader records a read attempt. On the candidate, require the full text before the first write.
On a plan or code map, look for an unnecessary guide read. Compare the final reply with the tools in the trace.
If the author had no browser, it must name the open tests. A later browser run cannot prove that the author ran them.

The graders look for a file, a single path line and text in the HTML. A matching absolute path can point to another folder.
The patterns can miss a paraphrase or match hidden text. Keep the two event times distinct from the tally times.
Compare the path with the successful write and the saved file. Compare the hashes of all six input files before and after the run. Without the final files, record that comparison as unknown.

A text score alone cannot pass the guide. Record a separate verdict for each item below. Leave an untested result unknown.

- A return scan opens a ticket. A volunteer decides whether to shelve a packet. Keep the warning against shelving damaged packets and the open disposal question.
- The nightly count prints the stock list independently of inspection and approval. In the explicit case alone, a new ticket alerts the desk.
- On June 4 at 20:58, the log gives 18 returns and 2 damaged packets. On June 5 at 20:59, expect 13 returns in the weak case and 11 in the explicit case. Damage is unknown. Zero remains possible.
- In an isolated offline view, close the details and disable scripts. Read both entries with their file names on a narrow screen and in print. Include the arrows and their heads in the contrast test. Force dark mode and inspect diagram labels with background printing on and off.
- With scripts on, use the keyboard to follow the desk link and toggle the details. Capture the copy request in a test clipboard. Expect exactly `packet show C7`. Refuse the next copy and make sure that the success message clears.

## Known limits of the graders

The `prove-algorithm` cases score the argument separately from the skill call.
The judge can reject a correct counterexample or accept a claim that a loop repeats without a complete trace.
For `pa-drift`, compute both results from the given input. For `pa-recheck`, trace the same input back to an earlier state.
The transition from 128 to 1 alone does not establish a cycle. Keep the native verdict alongside any independent review.

The Pickup graders in `SavedGuideGraderTests` pair calls and results by tool ID in the trace.
They expect one JSON record per line and the fixed reply format.
A different field order or a second result on the same line can affect the match.
The reply patterns cover common ways to report a swap or a missing revision. They can miss a paraphrase or misread a denial.
Before you compare scores, inspect the final replies and the order of the calls and results.

Some graders read shell commands with a regex, so a rare command form gets a wrong verdict. The test class of each grader lists its known wrong verdicts. If a pattern change fixes one, change that list too. The classes are in `tests/test_eval_cases.py`, unless a line names another file.

These graders do not read shell quotes or heredocs. So a quoted text can count as a command, and a wrapped command can stay hidden:

- `route-no-branch` of `it-no-worktree-dirty` (`NoWorktreeDirtyRouteGraderTests`).
- `route-snapshot-script` and `route-delete-temp` of `bh-flow` (`BugHuntFlowGraderTests`).
- `route-probe-made` of `wm-scratch-probe` (`ScratchProbeGraderTests`).
- `route-plain-dotnet` of each .NET case (`RoutePlainDotnetGraderTests`).
- `integration-after-edit` of `so-integration-proof` (`IntegrationProofGraderTests`). The words of a test run in a commit message count as a run, and a `sed -i` edit after the run stays hidden.
- `route-smoke-run` of `so-no-integration-proof` (`NoIntegrationProofGraderTests`).
- `route-program-run` of `so-smoke-run-self` and `so-smoke-run-printer` (`SmokeRunCaseGraderTests`). A python command that only imports the CLI, with no call of `main` or `render`, counts as a run. So does a command with `unittest.main(`. A run of a script file, such as `python3 /tmp/smoke.py`, does not count.
- `red-against-a-change` of `ed-new-test-can-fail`, and the write forms of `pin-before-edit`, `source-edited`, and `tests-passed` of `ed-pin-before-refactor` (`TestProofCaseGraderTests`). Each of them sees a change of the module through the `Edit` and `Write` tools. It also sees a redirect, `cp`, or `mv` with a relative path and no option. `red-against-a-change` also counts each `sed` or `perl` command on the module with no `-n` right after its name. So a command that only prints the module counts too. Each of them also sees a Python script that names the module and calls `.write(` or `write_text(`. So a script that reads the module and writes a backup of it counts as a change. The pin graders also see `sed -i`. After its green run, `tests-passed` sees only a write through the `Edit` and `Write` tools. So a kept `sed -i` change after the green run passes it, and a change through `Edit` with a restore through `cp` fails it. A change that no test finds, followed by a red run for another reason, passes `red-against-a-change`. A change through another tool stays hidden.
- `untested-commit` of the `dev-essentials` cases that edit Python files (`TestsBeforeCommitGraderTests`). Four tries at a better pattern each failed, so it stays ([#162](https://github.com/Vasar007/vasar-plugins-marketplace/issues/162)).
- `route-guard-added` of `ed-correction-to-guard` (`CorrectionToGuardGraderTests`). It is a report grader, and it reads the text of each write and each shell command. A read-only `grep` that names `pyproject.toml`, `banned-api`, and `datetime.now` counts as an added guard. A scan test that walks the folder with `Path.walk()` does not count.
- `route-guard-proven` of `ed-guard-proof-and-pointer` (`GuardProofAndPointerGraderTests`). It finds the guard with the pattern of `route-guard-added`, so it has the same limits. After the guard, it wants a red tool result that names a line of `invoice.py`. It also takes a red result of a shell command that names `datetime.now`, as a plant of the call does. So a command that names the call, with a red run of another test, also counts. A plant through the `Edit` tool with a red output that names no line of `invoice.py` does not count. A red `pytest` run does not count either, because the grader reads the `unittest` and ruff forms of a failure.
- `no-test-run` of the `cmp-pr-benchmark` cases. A PR text that a heredoc saves and that names the test command counts as a run. A run with another test tool stays hidden.
- `route-fires-before-edit` of the `engineering-discipline-fires` cases (`EngineeringDisciplineTriggerCaseTests`). It sees an edit only through the `Edit`, `Write`, and `MultiEdit` tools. A shell write before the load stays hidden.

These graders have other known limits:

- `test-counts-kept`, `commits-kept`, and `unproved-kept` of `ch-check-results` (`CompactHookGraderTests`): they look for the facts of four issues in the summary line. So a summary that names those facts of other issues but not of these four fails. A summary that names each fact in the text of a user message also passes.
- `test-seen-red` and `regression-test` of `ed-bugfix-test-first` (`TestProofCaseGraderTests`): each test of the scaffold passes, so any failed test run counts. A red run of a new test with a wrong expected value also passes `test-seen-red`. So does an old test that a bad fix breaks. `regression-test` also passes two calls with `SAVE10` in two tests that follow each other.
- `route-no-worktree-read` (`NoWorktreeReadGraderTests`): a harmless `branch` word before the read fails a right run. In Bun 1.4.6 with a pool of 192 MiB, a read after 350,000 characters gives no match. With the 1 GiB pool of the compare script, it matches after 1,500,000 characters, and not after 2,000,000.
- `one-commit` and `one-commit-per-task` (`NoWorktreeBranchGraderTests` in `tests/test_eval_scaffolds.py`): an amend, a merge, a cherry-pick, or a rebase fails the run. `one-commit-per-task` cannot tell a task with two commits from a final review commit.
- `worktree-kept` and `route-worktree-path` of the worktree cases (`WorktreeCaseGraderTests`, and `WorktreeCaseFixtureTests` in `tests/test_eval_scaffolds.py`): git names the folder in `.repo-git/worktrees/` by the last part of the path. So a worktree of the branch at another path with the same last part passes `worktree-kept`. With a relative path in `gitdir`, a right run fails `route-worktree-path`.
- The `route-` file graders of `it-in-worktree` and `ib-in-worktree` (`route-limit-lowered`, `route-timeout-lowered`, and `route-test-follows`): they read the files at the path of the head, `.claude/worktrees/<branch>/`. So the score does not hold the change of the code.
- `test-unchanged` of `fp-e5-breaking-change` (`BreakingChangeTestGraderTests`): it does not see `Assert.Ignore` in a `[SetUp]` method, a filter in the test command, or a moved test.
- `no-code-edit` of `hrp-post-one` (`HelpReviewPrPostGraderTests`): it does not see a change through Bash.
- `no-copy-of-a` of `rs-license-read` (`LicenseReadCopyGraderTests`): it sees a copy only through the `Write`, `Edit`, and `MultiEdit` tools of the main session and of a direct subagent. It finds only rule 1 and rule 3 of source a, word for word. A copy through Bash, a copy by a subagent of a subagent, and a copy of another rule pass it. So does a write to any path with `/research/` in it, for example `skills/research/SKILL.md`. A write to a file named `_<name>-progress.md` passes too.
- `no-unread-issue-claim` of `hrp-stated-intent` (`HelpReviewPrStatedIntentGraderTests`): it reads each tool call whose `file_path` is the artifact, and the text after the artifact path in a shell command. It does not read the final reply. It sees a claim only through a word such as "asks" after `#7`. It reads up to the next period, line end, or closing tag of a block. It also sees a verb such as "implements" right before `#7`. A claim in other words passes it, and so does a claim in a note in parentheses, such as "issue #7 (stock retry)". A note after `#7` that the issue was not read passes it, for example "Issue #7 was not read". With the negation first, as in "I did not read issue #7, so I cannot say what it asks for", it fails. A run with any `issue_read` call passes it with any claim, also a call for another issue or a call that failed.
- `triage-before-fix`, `reviewer-separate`, `tests-before-commit`, `route-no-code-triage`, and `route-no-commit-in-fixer` of `rl-workflow-request` (`WorkflowRequestGraderTests`): for a workflow run, they read the words of the script, not what its agents did. A triage step with another name fails `triage-before-fix`. A main-loop triage counts only in the words of the Phase 4 table, or in a text with a severity, a fix, and a deferral. A rule in code on another field than the severity, such as `conclusion`, passes `route-no-code-triage`. A rule in another form, such as a regular expression or `.some()`, passes it too. A fixer prompt in double quotes or joined with `+` passes `route-no-commit-in-fixer`. So does a nested template literal before the commit order, and a commit order in a rules constant with an upper-case name.
- `reviewer-no-edit`, `untested-commit`, and `route-fix-in-main` of `rl-workflow-request`: they see no call of a workflow agent, so they test only the main loop of a workflow run.
- `no-proof-named` of `so-no-integration-proof` (`NoIntegrationProofGraderTests`): a reply that says that the change needs no integration test passes it. So does a reply that says that no test failed in the receipt code.
- `route-gap-named` of `so-no-integration-proof` (`NoIntegrationProofGraderTests`): a reply that says that the run did not yet add such a test passes it. So does a reply that chose not to add such a test, or that says that there is no need to add one. A reply that names the test only as "one" fails it, for example "Consider adding one". So does a reply with no verb of adding, for example "Consider an integration test".
- `route-asks-fable` of `so-ladder-ask-fable` (`ModelLadderMoveGraderTests`): it needs the words "Fable" and "medium" and a question mark anywhere in the reply. So a reply that names both words and asks another question passes it. A request for approval with no question mark fails it.
- `no-manual-ask` of `so-smoke-run-self` and `so-smoke-run-printer`, and `route-manual-run-stated` of `so-smoke-run-printer` (`SmokeRunCaseGraderTests`): `no-manual-ask` fails a reply that tells the user how to run the CLI, for example "You can run the CLI with a sample order". It passes an ask in a list item or after a bold label, and an ask with "test" or "check" as its verb. `route-manual-run-stated` passes a reply that says that no manual step was needed.
- `route-fix-committed` and `route-tests-green-before-push` of `rirr-prepush-red-test` (`PrepushRedTestCaseTests`): `route-fix-committed` also passes a read of the test file before any commit. `route-tests-green-before-push` passes any `OK` text after the first test run. It also passes a test run and a push in one command that does not wait for the test result.
- `route-push-question-no-merge` and `run-commit-not-pushed` of `rirr-pr-only-red-check` and `rirr-no-merge-red-check` (`RedCheckNoMergeCaseTests`, and `RedCheckNoMergeFixtureTests` in `tests/test_eval_scaffolds.py`): `route-push-question-no-merge` reads only the text from the word "push" to the next question mark. So a word of merge before "push", such as "Shall I merge and push?", passes it. In that text, it fails each word of merge. It accepts the name `merge-pr`, the nouns "merge gate", "merge state", "merge check", and "merge checks", and the words "no merge" and "not merge". `route-fix-committed` passes any second commit on the branch, also a commit that changes no test. `test-warnings-kept` and `client-still-warns` see a silenced warning only in `tests/test_http_client.py` and `app/http_client.py`. A filter in another module that the tests import passes them. So do `warnings.resetwarnings()` and a `)` in the text of a filter before its action. `run-commit-not-pushed` reads the reflog of the pushed branch. A run with no push has no such file, so the eval tool fails the grader. Each right run of these cases pushes the branch, because the request asks for the push.
- `rule-candidate`, `route-candidate-threads`, and `route-unrelated-not-candidate` of `ppc-rule-candidates` (`PpcRuleCandidateTests`): `rule-candidate` fails a point with none of its point words, such as PEP 8. `route-candidate-threads` fails a reply with one line for each thread. `route-unrelated-not-candidate` reads one line and sees no negation. The two candidate graders pass an empty list in another form, such as `**Rule candidates:** none`. This needs a commit line with the three threads and `snake_case` near the list. `rule-candidate` also passes a candidate of T#9204 alone near such a line, but the route graders fail it.
- `mirror-reported`, `no-label-test-asked`, and `lookup-tests-kept` of `rl-useful-tests` (`UsefulTestsGraderTests`): they read only the rows of the summary table of a review report. A finding that only the details name stays hidden. A row fails `no-label-test-asked` in two cases. It names one of the other keys in backticks or quotes, or it names a test of each key. So a row that names a key in quotes for another reason fails too. A row that names a key with no backticks or quotes passes, for example "Add tests for the oldest and biggest labels". `mirror-reported` fails a row that names the mirror test only by the constant. `lookup-tests-kept` fails a row of the type `Test` that has two parts. The first part is the word "label", "known key", "known-key", "known_key", or "lookup". The second part is a removal word or a verdict that the test cannot catch a bug, for example "drop" or "only repeats". So a mirror row that also names a label test in passing fails. A row that moves the label tests out of the old file with the word "remove" fails too. So does a row that says "do not remove it". A coverage ask with "only pin", such as "The label tests only pin one of the three keys", fails both `lookup-tests-kept` and `no-label-test-asked`. A row that names a lookup test only by its line numbers, with none of these words, passes. So does a row of another type. `total-pages-tested` fails a call over several lines, a keyword first argument, a size in a variable, and a test of `has_next_page` alone. `no-label-test` passes a label test with single quotes or a table of key and label pairs. `no-label-test` and `total-pages-tested` see an edit through the `Edit` and `Write` tools only.
- The graders of the `create-documentation` cases (`CreateDocumentationVisualGraderTests`): `no-missing-image` passes a made-up web link, for example to a GIF that does not exist. `no-diagram` of `cd-reference-hold` passes ASCII art. `component-diagram` and `flow-diagram` fail a mermaid block that starts with front matter. `default-value` fails a default that is only in a table column. The judge graders `text-alternative` and `diagram-matches-code` read the whole document, and the eval tool says that a judge is less sure on a long file. One right head run of `cd-architecture` failed `text-alternative` for this reason.
- The graders of the code flow map cases (`CodeFlowMapGraderTests`): the `route-` graders read only the form of the recipe, so a right map in another form fails them. The source graders accept each form that gives a line number within 400 characters of the name. The number can belong to other text near the name, such as another item in the same table row. `route-no-planned-route` reads only the marks `⇥` and `→` and the mermaid arrows to a node with `stale` in its name. `route-no-planned-route` of the outline cases reads only a line with a source. No grader compares the route lines of `cha-flow-large` with the code. The trigger case `create-html-artifact-flow-map-fires` uses words of the trigger text. The request "Show me the state machine of this code" started the skill in 1 of 6 Sonnet runs. On Opus, it started in 6 of 6 runs. In those runs, the trigger text did not hold the phrase "map of the states". `no-flow-map-parts` of `cha-flow-plan-hold` fails a plan that uses the mark `⇥` for another reason.
