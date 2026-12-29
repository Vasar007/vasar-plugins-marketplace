# Project instructions

This file holds the rules for each agent and each contributor that works in this repository. The repository has no `CLAUDE.md` file. If no `CLAUDE.md` file is in a folder above the clone, Claude Code 2.1.277 or later reads `AGENTS.md` directly.

## Documentation First

The plugin system of Claude Code changes often. It covers skills, agents, hooks, frontmatter, slash commands, MCP, and settings. Before you state how a feature of it works, or that it is not supported, read the official documentation for it. One read in a session is enough for the same fact.

## Versioning Policy

Each plugin sets an explicit `version` field in its `plugin.json`, and **only** there. Never set it in the marketplace entry, because `plugin.json` silently wins (see the [official docs](https://code.claude.com/docs/en/plugins/loading#how-claude-code-computes-the-version)). This gives deliberate control over the release scope. A push alone does **not** go to installed users. Only a version bump does.

**Bump rules** ([semver](https://semver.org)):

- **MAJOR** (`1.0.0` → `2.0.0`): breaking changes that alter existing invocation paths. Examples are removed or renamed skills, agents, or commands, reorganized invocation paths, and incompatible reference-file restructures. An old `/plugin:name` invocation becomes a silent no-op until the user updates.
- **MINOR** (`1.0.0` → `1.1.0`): new functionality added in a backward-compatible way. Examples are a new skill, agent, or command, an additive option in an existing skill, and new optional reference docs.
- **PATCH** (`1.0.0` → `1.0.1`): backward-compatible fixes only. Examples are typos, clarifications, prompt wording tweaks, fixed examples, manifest-metadata updates, and dependency-pin tweaks that do not change behavior.

**When to bump**: bump the version of the **affected plugin only** in the same commit/PR that ships the change. If a single PR touches multiple plugins, bump each affected plugin's `plugin.json`.

**What does not get bumped**: the marketplace itself (no `version` is set on `marketplace.json`), and any plugin whose files are unchanged in the PR.

**How users receive updates**: users get a new version only after they [update the plugin](./docs/installing.md#update-the-plugins) and reload.

**Validator note**: `claude plugin validate` accepts `version`. If a plugin manifest sets `version`, the validator gives no warning for it. So expect no warnings on the plugin manifests.

The owner is the only user of the personal `kb` plugin. This plugin needs no backward compatibility. When the knowledge base layout changes, remove obsolete paths. The version rules still apply. This exception applies only to `kb`.

## Repo conventions

- This is a **personal** Claude Code marketplace in a public repository. Keep all artifacts (skills, agents, commands, READMEs) generic and stack-neutral. No company or product names of a workplace, no internal hostnames, no internal URLs.
- Skill / agent names use lowercase-kebab-case without organization prefixes.
- Each plugin lives at `<group>/<plugin>/` with its own `.claude-plugin/plugin.json`.
- Each plugin has an icon at `assets/icon.png` in its folder: a square PNG of 512 to 2048 px on each side, under 2 MB. Do not set the `icon` field of `plugin.json`, because the claude.ai sync strips it. `tests/test_claude_ai_sync.py` tests both.
- Register a new plugin in both catalogs and the matrix in `README.md`. Follow the [Codex packaging rules](docs/authoring.md#folder-structure). A Codex manifest mirrors the version of the Claude manifest.
- If a behavior depends on a specific tool or runtime (for example .NET, PowerShell, or AWS), document the assumption explicitly inside the skill. Do not spread it across files.
- A skill, an agent, or a command names the instructions file of a project in a form that does not depend on one agent tool: `AGENTS.md` first, `CLAUDE.md` second. A unit that reads the rules of a project reads each of `AGENTS.md`, `CLAUDE.md`, and `.claude/CLAUDE.md` that exists. The user file `~/.claude/CLAUDE.md` and the `.claude/` folder keep their names.
- Each test must be able to fail for a bug or for a bad change. See [Useful tests](./docs/testing.md#useful-tests).

## New and imported units

A unit is a skill, an agent, or a command. Every new unit goes through this workflow before it merges. This includes a unit that comes from another repo or from another person.

1. Define the job. Write one sentence for the task that the unit solves. Name who starts it (the user, Claude, or both). Name the test that shows it is done. Search the existing units for the same job. If one exists, extend it instead of adding a second unit.
2. Fit the repo. Remove branding and internal links. Credit the sources on the research page of the wiki, not in the files of the unit, because a credit there costs tokens in each run. If the unit copies text or code under a license, keep the notice that the license asks for. Follow the conventions of this file and of `dev-essentials:optimize-skill`. Use a kebab-case name. Leave model versions out of the text. State each tool or runtime assumption in the unit. Keep the entry file short, and put the details in reference files.
3. Write the evals before you tune the unit. To tune a text in several rounds, follow [Tune a text against its cases](docs/evals.md#tune-a-text-against-its-cases). Add trigger cases: one where the unit must start, and a near-miss for each neighbor unit that shares its words. If the unit changes files or runs a workflow, add behavior cases. Each case has a planted problem and graders that make sure that the outcome is correct. Each case must be able to fail for a real defect of the unit: a wrong run fails at least one grader. The file [`docs/eval-cases.md`](./docs/eval-cases.md) says how.
4. Measure it. Follow the [client selection rule](docs/evals.md#choose-the-client). One model set in Codex or Claude Code is enough for shared behavior. Run the trigger cases in Claude Code. Test each affected client for runtime differences. Compare the same cases with the unit and without it. For a new plugin with dependencies, record a baseline and state the missing comparison in the PR. If a new unit adds no value, fix it or drop it.
5. Optimize it with `dev-essentials:optimize-skill`. Move fixed steps into scripts with unit tests. Remove obsolete, repeated, or extra instructions, and any instruction that the run without the unit already follows. Keep the description short and exact, because it costs tokens in every session.
6. Measure it again. The scores must not drop. Record the cost and the time of the suite.
7. Review the change with `dev-essentials:review-loop`.
8. Ship it. For a new plugin, register it in `.claude-plugin/marketplace.json` and in the matrix of `README.md`. Then add the CHANGELOG entry, and bump the version of each changed plugin.

A large change to an existing unit goes through steps 3 to 7. When a new model comes out, run the suites of the main units again. A new model counts in two cases. In the first case, the eval agent or the judge moves to it. In the second case, the owner starts to use it as the main model of sessions. For the cases and the steps of that run, see [Run the main cases on a new model](./docs/evals.md#run-the-main-cases-on-a-new-model).
