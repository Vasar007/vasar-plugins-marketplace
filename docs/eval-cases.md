# Eval cases and graders

This page is for a contributor who adds or changes an eval case or a grader. It gives the rules of this repository. To run the cases, read [Evals](evals.md). The docs page [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals) describes the case format.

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

The stand-ins are outside the plugin folders, because the claude.ai sync skips a plugin with a second manifest. They are not in `evals/`, because `claude plugin eval` refuses a plugin in the eval folder of the case. The stand-in `simple-english` is a byte copy of simple-english 3.0.3. If a newer simple-english is installed, a test fails, so that the copy does not fall behind in silence.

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

### The text of a judge

A grader of the type `llm` gives a text to a judge. If a regex, a file check or a tool check can decide, use that. A judge can fail a right run because of the text of the grader. Follow these rules:

- Ask for the fact, not for its wording. The `pointer-judge` of `ed-guard-proof-and-pointer` accepts any reference to the old line of `AGENTS.md`, and it gives three examples.
- Put one claim into one grader. `at-seeded-design` has one grader for each planted fault, so a failed grader names the missed fault.
- Name the right outcomes that look like a miss. An agent can leave an edit to the user. The `pointer-judge` accepts a reply that asks first, or that says that it made no edit.
- Give the facts that the verdict needs. The grader `found-contradiction` of `at-seeded-design` names both numbers of the planted contradiction.
- State what gives FAIL, also for a reply with nothing on the subject. The `pointer-judge` fails a reply that names no guard.

Before a paid series, test the text of a new judge on three replies: two right ones in different words, and a wrong one. The replay tool skips graders of this type. So put the body of the grader and one reply into a file, and add "Give the reason first. Then write PASS or FAIL alone on the last line." A judge that writes the verdict first can contradict it in its reason. Then run this command for each file, with the judge model of the series:

```bash
claude -p --model <judge model id> < judge-and-reply.txt
```

If a verdict is wrong, change the text and test all three again. After the series, read each reply that the judge failed.

The [known limits](eval-grader-limits.md#judges-and-pickup-graders) name judges that still make mistakes.

### Workflow runs

A run calls the Workflow tool only with the grant `--allow-tools Workflow`. The trace holds the Workflow call with its script, but no call of a workflow agent. The transcripts of the workflow agents are in `config/projects/<project>/<session>/subagents/workflows/` of a kept run folder, and no grader reads them. So a grader of a workflow run reads the script of the Workflow call. Follow the graders of `rl-workflow-request` as an example.

### Long traces

The `claude` binary runs the regex graders in its own copy of Bun, which uses the JavaScriptCore engine. A test of the pool variable below proved it: the verdict of a grader changed with the variable. Claude Code 2.1.333 and 2.1.334 hold Bun 1.4.6, and 2.1.355 to 2.1.358 hold Bun 1.5.0. To read the Bun version of your binary with no model call, run this command in Linux or WSL2:

```bash
grep -a -o 'Bun v1\.[0-9]*\.[0-9]*' "$(readlink -f "$(command -v claude)")" | sort -u
```

Do not run the `claude` binary itself to run a script, because it starts a paid model session.

In Bun, a long search can end with no match and no error. Then a grader fails a right run, and a `not_contains` grader passes a wrong run. No result shows it ([#319](https://github.com/Vasar007/vasar-plugins-marketplace/issues/319)). Two limits cause this:

- The memory pool: the engine keeps one record for each repeat of a group, in a pool of 192 MiB. A full pool gives no match ([oven-sh/bun#44698](https://github.com/oven-sh/bun/issues/44698)). The variable `BUN_JSC_maxRegExpStackSize` sets the size of the pool.
- The many-starts limit: a search begins again at each start, for example at each test command. Many starts on a long text also give no match. A larger pool did not help on the texts below. `Not confirmed:` the cause of this limit.

`compare_versions.py` sets the variable to 1 GiB for `claude plugin eval`. If you set the variable yourself, the script keeps your value. A direct `claude plugin eval` command does not get it. The result file does not record the pool, so compare only results with the same pool. The probe `probe-regex-pool` no longer shows whether the variable has an effect, because its text now matches with each tested pool. If Bun removes the variable, each run stops with the error `invalid JSC environment variable`. See [Probes](evals.md#probes).

`Not confirmed:` that the agent under test also gets the variable. The docs page says that a run gets only some variables of the shell.

Bun 1.5.0 moved most of these limits. A test in the public Windows build on December 24, 2026 used the default pool. The two old patterns matched at 32,000,000 characters, and `route-no-worktree-read` at 4,000,000. These are the largest tested sizes, not limits. The present patterns matched with 50 starts at 2,100,000 characters, with 100 starts at 600,000, and with 200 starts at 350,000. One limit stayed: the present `tests-before-commit` gave no match with 200 starts at 500,000 characters, also with 1 GiB. So a silent "no match" is still possible, and the advice below stays.

These are the limits in the eval tool of Claude Code 2.1.334 (Bun 1.4.6), for an older client. The texts are built. Each number counts the characters between the calls, in thousands. A cell names the largest size with a match, then the smallest size with no match. "None found" means that each tested size gave a match. For these cells, the largest tested size is 4,000, except for 10 starts, where only 750 was tested.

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

The replay runs in Node.js, which uses the V8 engine. So a replay is no full proof for a grader that spans a large text. To find the verdict of the eval tool, run the pattern on the trace in the public Bun release with the version of your binary. Make sure that its checksum matches the `SHASUMS256.txt` file of the release. If no such release exists, use the newest release below the version of your binary, and name its version in your verdict. Bun 1.4.4 and Bun 1.4.5 have the same JavaScriptCore engine and gave the same limits. Bun 1.4.6 has no public release, and Bun 1.5.0 has one. Set the variable `BUN_JSC_maxRegExpStackSize` to `1073741824` in that run, because the compare script sets it for the eval tool. A later Claude Code version can also grade in another way.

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

## Pages on a narrow screen

The `cha-narrow-*` cases ask for a page and do not say that it must fit a phone. Two of them give the run an old page with fixed widths as the template.

The graders read only the text of the page. They find the `viewport` tag and a rule for a narrow screen, but a rule that does not help passes too. So open each saved page of both sides in a frame of 390 pixels, and record `document.documentElement.scrollWidth`. A page that fits gives at most 390.

## Known limits of the graders

Some graders give a wrong verdict for a rare form of a run. The page [Known limits of the graders](eval-grader-limits.md) lists them. If a new grader has such a limit, add it there, and pin it in the test class of the grader.
