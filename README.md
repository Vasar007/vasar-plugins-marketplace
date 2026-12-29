# vasar-plugins-marketplace

[![Tests](https://github.com/Vasar007/vasar-plugins-marketplace/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Vasar007/vasar-plugins-marketplace/actions/workflows/tests.yml) [![Latest release](https://img.shields.io/github/v/release/Vasar007/vasar-plugins-marketplace)](https://github.com/Vasar007/vasar-plugins-marketplace/releases/latest) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE) [![Claude Code plugin marketplace](https://img.shields.io/badge/Claude%20Code-plugin%20marketplace-D97757.svg)](https://code.claude.com/docs/en/plugin-marketplaces)

Plugins for Claude Code and Codex. They cover development workflows, technical writing, interface design, .NET backends, a personal knowledge base, meetings and desktop sounds.

The plugins are generic, except `dotnet-backend-dev`. Most of its templates assume a private shared framework of guard and wrapper types.

## Install

A plugin can run commands on your computer. If you do not know its source, [review it first](./docs/installing.md#review-a-plugin-first).

In Claude Code, run these commands in a session. The second one can install the plugin for your user account with no question.

```text
/plugin marketplace add Vasar007/vasar-plugins-marketplace
/plugin install dev-essentials@vasar-plugins-marketplace
```

If the plugin stays pending, run `/reload-plugins --force`.

In Codex, run these commands in a shell, and then start a new session. For other steps, see [Install in Codex](./docs/installing.md#install-in-codex).

```sh
codex plugin marketplace add https://github.com/Vasar007/vasar-plugins-marketplace.git
codex plugin add dev-essentials@vasar-plugins-marketplace
```

To install another plugin, use its name from the table. [Installing and updating](./docs/installing.md) covers scopes, project files and updates.

## Plugins

| Plugin | Group | Version | Purpose |
|---|---|---|---|
| [`desktop-sounds`](./essentials/desktop-sounds) | `essentials` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fessentials%2Fdesktop-sounds%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Plays a different local sound for each client on a Windows desktop. |
| [`dev-essentials`](./essentials/dev-essentials) | `essentials` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fessentials%2Fdev-essentials%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Plans, implements, reviews and documents changes. Keeps git and pull requests in order. |
| [`doc-styles`](./essentials/doc-styles) | `essentials` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fessentials%2Fdoc-styles%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Turns notes into an email, a report or an announcement that a reader can use. Writes and checks Markdown docs in the style of the OpenBSD manual pages. |
| [`dotnet-backend-dev`](./dotnet/dotnet-backend-dev) | `dotnet` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fdotnet%2Fdotnet-backend-dev%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Creates the usual parts of a .NET backend service and its tests, with Clean Architecture, DDD and EF Core. Needs `dev-essentials`. |
| [`interface-design`](./essentials/interface-design) | `essentials` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fessentials%2Finterface-design%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Builds and reviews screens, dashboards and alerts that answer the question of the person who opens them. |
| [`kb`](./knowledge/kb) | `knowledge` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fknowledge%2Fkb%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Connects a session to a personal knowledge base in git. Syncs it, guards its notes and checks them. |
| [`meetings`](./workplace/meetings) | `workplace` | ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVasar007%2Fvasar-plugins-marketplace%2Fmain%2Fworkplace%2Fmeetings%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version) | Prepares a work meeting in the format that you pick, and writes its follow-up. |

## Try it

None of these examples pushes or deletes. Only `/kb:setup` changes your configuration.

| Plugin | First step in Claude Code | Result |
|---|---|---|
| `dev-essentials` | `/dev-essentials:help-review-pr <pull request URL>`, in a clone of that repository | An HTML review. Your code stays as it is. With `--post=all`, the findings also become comments. |
| `dev-essentials` | `/dev-essentials:prove-algorithm Does this loop terminate for every unsigned byte?`, with the code | An argument, a counterexample, or the reason why the claim stays open. |
| `doc-styles` | "Turn these notes into an email to my manager." | A short email. The request and its limit stand first. |
| `doc-styles` | "Review this document against the OpenBSD style." | A list of the differences from the style. |
| `dotnet-backend-dev` | "Review this controller against the .NET backend conventions." | A comparison with the conventions. |
| `interface-design` | "Build a dashboard for our support team from this data." | A page that shows first what needs work now. |
| `kb` | `/kb:setup` | The missing pieces are added. Each change is in the report. |
| `meetings` | "Prepare the design review of the cache change on Thursday. I organize it." | The formats to pick from, and then one prep file. |
| `desktop-sounds` | [Preview the local setup](./essentials/desktop-sounds/references/windows.md) | The events that can play a sound. The preview writes no files. |

In Codex, open a clone of the repository of the pull request, and send this request:

> Read `CODEX.md` beside the `skills` folder of the active `dev-essentials` plugin. Follow `commands/help-review-pr.md` as instructions with `<pull request URL>` as the argument. Write the HTML review without editing code or posting comments.

The option `--mode` sets how often a workflow stops to ask you. See [Work modes](./docs/workflows.md#work-modes).

## Requirements

| Plugin | Needs |
|---|---|
| `dev-essentials` | Git, and the `gh` CLI with a sign-in for the GitHub workflows. Some workflows need Python 3 and Bash (Git Bash on Windows). |
| `doc-styles` | `python3` on `PATH` for the style check |
| `dotnet-backend-dev` | The .NET SDK. In Codex, install `dev-essentials` first. |
| `kb` | Bash, Git and a clone of your knowledge base. See its [guide](./knowledge/kb/README.md). |
| `desktop-sounds` | A Windows desktop with Windows PowerShell 5.1 and Python 3.11 or later |

## Safety

Anthropic reviews the plugins of its own directory, but not the plugins of this marketplace. Read [Plugin security and trust](https://code.claude.com/docs/en/plugins/security) before you add a plugin.

Some skills push. Their rules against a force push and `--no-verify` are only text. To enforce them, add the [permission rules](./docs/permissions.md) to your own configuration.

## Documentation

| Task | Page |
|---|---|
| Install or update a plugin, or remove it in Codex | [Installing and updating](./docs/installing.md) |
| Pick a work mode, find the notes, continue in a new session | [Working across sessions](./docs/workflows.md) |
| Block a force push | [Permission rules](./docs/permissions.md) |
| Use the workflows in Codex | [Codex workflow guide](./essentials/dev-essentials/CODEX.md) |
| Change or add a plugin | [Authoring reference](./docs/authoring.md) |
| Run the tests | [Testing](./docs/testing.md) |
| Merge `main`, release, read eval results | [Maintainer tools](./docs/tools.md) |
| Run evals | [Evals](./docs/evals.md) |
| Write an eval case | [Eval cases and graders](./docs/eval-cases.md) |
| Judge the verdict of a grader | [Known limits of the graders](./docs/eval-grader-limits.md) |
| See what changed | [Changelog](./CHANGELOG.md) |

## Contributing

Start with the [Authoring reference](./docs/authoring.md). Before you push, do these steps from the repository root:

1. Run `claude plugin validate .`, and `claude plugin validate ./<group>/<plugin>` for each plugin that you changed.
2. Run `git add` on each new `.md` file, because the linters read only the files that git tracks.
3. Run all tests with `python3 tools/run_tests.py`.

## Credits

- `prove-algorithm` draws on Lauren Tan’s [pstack](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills) (MIT). See the [research and example](https://github.com/Vasar007/vasar-plugins-marketplace/wiki/Research-Pstack-Algorithm-Proofs).
- `decision-interview` follows Matt Pocock’s [grilling](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) and [domain modeling](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/SKILL.md) (MIT), in new words.

## License

MIT. See [LICENSE](./LICENSE).
