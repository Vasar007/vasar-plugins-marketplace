# vasar-plugins-marketplace

[![Tests](https://github.com/Vasar007/vasar-plugins-marketplace/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Vasar007/vasar-plugins-marketplace/actions/workflows/tests.yml) [![Latest release](https://img.shields.io/github/v/release/Vasar007/vasar-plugins-marketplace)](https://github.com/Vasar007/vasar-plugins-marketplace/releases/latest) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE) [![Claude Code plugin marketplace](https://img.shields.io/badge/Claude%20Code-plugin%20marketplace-D97757.svg)](https://code.claude.com/docs/en/plugin-marketplaces)

Claude Code and Codex share these plugins. They cover development workflows, technical writing, .NET backends, a personal knowledge base, meeting preparation and desktop sounds.

The plugins are generic, except `dotnet-backend-dev`. It is for a .NET backend, and most of its templates assume a private shared framework of guard and wrapper types.

## Install

For Codex, follow [Install in Codex](docs/installing.md#install-in-codex). If you use `kb`, [set up the note guards](knowledge/kb/README.md#codex).

Run these commands in a Claude Code session. In v2.1.339 or later, the second command installs the plugin for your user account without asking you first. To inspect the source or choose a different scope, [review the plugin before installation](./docs/installing.md#install-one-plugin).

```text
/plugin marketplace add Vasar007/vasar-plugins-marketplace
/plugin install dev-essentials@vasar-plugins-marketplace
```

If Claude Code leaves the plugin pending, run `/reload-plugins --force` to activate it now. To install another plugin, use its name from the table below. The page [Installing and updating](./docs/installing.md) gives the shell form and the configuration file for a project.

## Plugins

| Plugin | Group | Version | Purpose |
|---|---|---|---|
| [`desktop-sounds`](./essentials/desktop-sounds) | `essentials` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fessentials%2Fdesktop-sounds%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Plays a different local sound for each client after setup on a Windows desktop. |
| [`dev-essentials`](./essentials/dev-essentials) | `essentials` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fessentials%2Fdev-essentials%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Cross-stack workflows to plan, implement, review, and document changes, and to keep git and pull requests in order. A hook asks each compaction summary to keep the results of the checks and the facts with no proof. |
| [`doc-styles`](./essentials/doc-styles) | `essentials` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fessentials%2Fdoc-styles%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Writes and rewrites Markdown docs in the style of the OpenBSD manual pages. Name the style to start it, for example "OpenBSD style". A hook lints each such document after a write. |
| [`dotnet-backend-dev`](./dotnet/dotnet-backend-dev) | `dotnet` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fdotnet%2Fdotnet-backend-dev%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Skills, a command, and an agent for .NET backend services with Clean Architecture, DDD, and EF Core. They create the usual parts of a service and its tests, and follow its backend conventions. It declares `dev-essentials` as a dependency. |
| [`kb`](./knowledge/kb) | `knowledge` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fknowledge%2Fkb%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Wiring for a personal knowledge base kept in git. Hooks sync the knowledge base, print its indexes, guard note writes, approve read-only commands, check each edited note, and brief subagents. Skills capture a solved problem and close a task. |
| [`meetings`](./workplace/meetings) | `workplace` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fworkplace%2Fmeetings%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Prepares a work meeting in the format that you pick, and writes its follow-up from the transcript or your notes. It covers team meetings, 1:1s, a look back on a period, assessment talks, and other people meetings. |

## Try it

After you [install `dev-essentials` in Codex](./docs/installing.md#install-in-codex), open a clone of the repository that holds the pull request. For your first review, send Codex this request with the GitHub URL. The [Codex workflow guide](./essentials/dev-essentials/CODEX.md#find-a-tool-or-file) explains how Codex uses the command file.

> Read `CODEX.md` beside the `skills` folder of the active `dev-essentials` plugin. Follow `commands/help-review-pr.md` as instructions with `<pull request URL>` as the argument. Write the HTML review without editing code or posting comments.

In Claude Code, try one of these examples. None of them pushes or deletes. A step that writes a file says so.

| Plugin | First step | Result |
|---|---|---|
| `desktop-sounds` | [Preview local setup](./essentials/desktop-sounds/references/windows.md) | See which events can play a sound. The preview writes no files. |
| `dev-essentials` | `/dev-essentials:prove-algorithm Does this loop terminate for every unsigned byte?` | Supply the code or pseudocode. The skill gives an argument, a counterexample or a reason the claim remains open. |
| `dev-essentials` | `/dev-essentials:create-html-artifact Update the illustrated guide from the local notes. Save it as guide.html.` | The skill writes a local HTML file with the steps and dated examples. |
| `dev-essentials` | `/dev-essentials:help-review-pr <pull request URL>` | Run it in a clone of the repository of the pull request. Claude writes an HTML review and edits no code. With `--post=all`, it also posts the findings as comments. |
| `doc-styles` | "Review this document against the OpenBSD style." | Claude reports each difference from the style. |
| `dotnet-backend-dev` | "Review this controller against the .NET backend conventions." | Claude loads the hub of conventions and compares the controller. |
| `kb` | `/kb:setup` | Claude scans the setup, changes nothing, and lists each missing piece. It shows each change and waits for your yes. |
| `meetings` | "Prepare the design review of the cache change on Thursday. I organize it." | Claude shows the formats of a design review and waits for your pick. Then it writes one prep file. |

## Requirements

Use either Codex or Claude Code. The tools you need depend on the plugin and the task.

- `desktop-sounds`: Use a Windows desktop with Windows PowerShell 5.1 and Python 3.11 or later. [Set up local sound packs](./essentials/desktop-sounds/references/windows.md) separately for each client.
- `dev-essentials`: Pull request reviews need Git and access to GitHub. In Codex, see [GitHub tools](./essentials/dev-essentials/CODEX.md#find-a-tool-or-file). In Claude Code, `/plugin install github@claude-plugins-official` adds the GitHub MCP server. Some workflows, such as `bug-hunt`, `review-loop`, and `merge-worktree-projects`, need Python 3 and a POSIX shell (Git Bash on Windows).
- `doc-styles`: The style checker needs `python3` on `PATH`. In Codex, run it by hand. Without `python3`, the Claude Code hook skips the check.
- `dotnet-backend-dev`: Builds and tests need the .NET SDK. In Codex, install `dev-essentials` first. Claude Code installs that dependency for you.
- `kb`: You need Bash (Git Bash on Windows), Git, and a local clone of the knowledge base. The Codex hooks also need Python 3.10 or later. See the [README of `kb`](./knowledge/kb/README.md) for the setup in each client.

## Updating the plugins

For Codex, follow the [catalog update steps](./docs/installing.md#install-in-codex).

In Claude Code, a push to `main` does not change the plugins that you installed. Only a new `version` in the `plugin.json` of a plugin reaches you, and automatic updates are off by default. See [Versioning Policy](./AGENTS.md#versioning-policy).

After a new release, open the "Marketplaces" tab of `/plugin`, select `vasar-plugins-marketplace`, and select "Update marketplace". Or run `claude plugin update <plugin>@vasar-plugins-marketplace` in your shell. Then run `/reload-plugins`. The page [Installing and updating](./docs/installing.md#update-the-plugins) gives the details.

## Safety

A plugin can run hooks and MCP servers on your computer, so read what a plugin adds before you install it. Anthropic reviews the plugins of its own plugin directory. That review does not cover a plugin that you add from a marketplace URL, such as this marketplace. So add such a plugin only from a source that you trust. Read [Plugin security and trust](https://code.claude.com/docs/en/plugins/security) and [Before you add a plugin](https://claude.com/docs/plugins/overview#before-you-add-a-plugin) for the details.

Some skills push, and some say never to force-push or to pass `--no-verify`. These rules are only text, because a plugin cannot ship permission rules. To enforce them, add the rules in [`docs/permissions.md`](./docs/permissions.md) to your own configuration file, for example `~/.claude/settings.json`.

## Documentation

| Page | What it covers |
|---|---|
| [Installing and updating](./docs/installing.md) | The shell form, the configuration files, and the steps for updates. |
| [Working across sessions](./docs/workflows.md) | The work modes of the workflows, one session or a new one, and the costs that evals measured. |
| [Rules for push, force push, and `--no-verify`](./docs/permissions.md) | The permission rules for the push rules of the skills. |
| [Authoring reference](./docs/authoring.md) | The folders, the rules for `marketplace.json` and `plugin.json`, and the validator. |
| [Testing](./docs/testing.md) | How to run the tests, what they cover, and what CI runs. |
| [Maintainer tools](./docs/tools.md) | The scripts in `tools/` for a merge of `main`, a release, the eval results, and the runs in WSL2. |
| [Evals](./docs/evals.md) | How to run the eval cases and compare two commits, and how to set up WSL2 for them. |
| [Eval cases and graders](./docs/eval-cases.md) | How to write an eval case and its graders, and the known limits of the graders. |
| [Official documentation](./docs/installing.md#official-documentation) | The official pages about plugins. |

## Contributing

To change this marketplace or add a plugin, start with the [Authoring reference](./docs/authoring.md). Before you push, do these steps from the repository root:

1. Run `claude plugin validate .`, and `claude plugin validate ./<group>/<plugin>` for each plugin that you changed.
2. Run `git add` on each new `.md` file, because the linters read only the files that git tracks.
3. Run all tests with `python3 -m unittest discover -s tests -v`. See [Testing](./docs/testing.md).

CI does not run the evals, because each eval run calls a model on your account. See [Evals](./docs/evals.md).

See [`CHANGELOG.md`](./CHANGELOG.md) for the changes in each release.

## Algorithm proofs

The [proof skill](./essentials/dev-essentials/skills/prove-algorithm/SKILL.md) also reviews an earlier proof after a change to a caller.
For a proof by hand, it needs no external tool. A machine proof needs a suitable tool in the project.
The [research and example](https://github.com/Vasar007/vasar-plugins-marketplace/wiki/Research-Pstack-Algorithm-Proofs) draw on Lauren Tan’s [pstack](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills) under the MIT license.

## Interview method

The method follows the public skills `grilling` and `domain-modeling` of `mattpocock/skills` (MIT), in new words.
See Matt Pocock’s [grilling](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) and [domain modeling](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/SKILL.md) for the sources of `decision-interview`.

## License

MIT. See [LICENSE](./LICENSE).
