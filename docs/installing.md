# Installing and updating

For the short steps, see the [README](../README.md#install).

- Codex: [install, update or remove](#install-in-codex)
- Claude Code: [review a plugin](#review-a-plugin-first), [install it](#install-one-plugin), [enable it for a project](#enable-plugins-for-a-project), [update it](#update-the-plugins) or [turn on automatic updates](#update-the-plugins-automatically)

In either client, install the whole plugin. Do not copy a skill folder alone, because a skill can read files from the root of its plugin.

## Install in Codex

Run these commands in a shell with the Codex CLI. For another plugin, use its name from the [plugin table](../README.md#plugins).

```sh
codex plugin marketplace add https://github.com/Vasar007/vasar-plugins-marketplace.git
codex plugin add dev-essentials@vasar-plugins-marketplace
codex plugin list --marketplace vasar-plugins-marketplace --json
```

Look for the plugin in `installed`. Then start a new session and look for its skills in the skill list.

- Install `dev-essentials` before `dotnet-backend-dev`.
- To update, run `codex plugin marketplace upgrade vasar-plugins-marketplace`. Then repeat the `add` command for each of your plugins.
- To remove a plugin, run `codex plugin remove <plugin>@vasar-plugins-marketplace`.

Codex reads the same skills. It does not run the commands, the agents and the hooks of Claude Code. The [Codex workflow guide](../essentials/dev-essentials/CODEX.md) shows how to use the command files. Add this rule to your Codex instructions, so that a session finds the present copy after an update:

> Read `CODEX.md` beside the `skills` folder of the active `dev-essentials` plugin. Do not save a versioned cache path.

By default, Codex shows the model only the name of a skill and not its description. So a skill whose name does not repeat your words seldom starts on its own. Name the skill in your request. Or add a line for it to your Codex instructions, for example:

> Before an email, a report, an announcement or another text for people, load `doc-styles:write-for-readers`. Before a screen, a dashboard, a form or an alert script, load `interface-design:design-interface`.

Two plugins need a local setup after the install: [`kb`](../knowledge/kb/README.md#codex) and [`desktop-sounds`](../essentials/desktop-sounds/README.md).

In a managed workspace, an administrator can [sync a GitHub marketplace](https://learn.chatgpt.com/docs/enterprise/plugin-management).

## Review a plugin first

1. Open the folder of the plugin from the [plugin table](../README.md#plugins). If it has the file `hooks/hooks.json`, read which commands it runs.
2. Follow the [source review guide](https://code.claude.com/docs/en/plugins/security#review-a-plugin-before-you-install).
3. In Claude Code, run `/plugin marketplace add Vasar007/vasar-plugins-marketplace`. This installs no plugin.
4. Type `/plugin install dev-essentials` and select no suggestion. In the details pane, make sure that the marketplace is `vasar-plugins-marketplace`. Then choose a scope: your user account, the project, or only your copy of the project.

## Install one plugin

The rest of this page is for Claude Code. In a session, add the marketplace once, and then install each plugin that you need:

```text
/plugin marketplace add Vasar007/vasar-plugins-marketplace
/plugin install <plugin>@vasar-plugins-marketplace
```

In Claude Code v2.1.339 or later, this command installs the plugin for your user account with no question.

The last line of the summary says whether the plugin is active. A pending plugin becomes active in the next session. To activate it now, run `/reload-plugins --force`. The next request then cannot reuse the prompt cache.

If you install `dotnet-backend-dev`, Claude Code also installs `dev-essentials` at the same scope.

In a shell, one command does both steps. It needs Claude Code v2.1.292 or later:

```bash
claude plugin install dev-essentials --marketplace Vasar007/vasar-plugins-marketplace
```

## Enable plugins for a project

To enable a plugin in one project and only for you, use `.claude/settings.local.json` of the project. Make sure that git ignores the file. Add the marketplace and the plugins to it:

```json
{
  "extraKnownMarketplaces": {
    "vasar-plugins-marketplace": {
      "source": {
        "source": "git",
        "url": "https://github.com/Vasar007/vasar-plugins-marketplace"
      }
    }
  },
  "enabledPlugins": {
    "dev-essentials@vasar-plugins-marketplace": true
  }
}
```

Claude Code reads this file only after you accept the trust dialog of the folder. In a running session, run `/reload-plugins`. If the plugin does not load, [install it on your machine](https://code.claude.com/docs/en/plugins/loading#enabled-in-project-settings-but-not-installed).

## Update the plugins

A push to `main` does not change your plugins. An update comes with a new `version` of the plugin. See the [versioning policy](../AGENTS.md#versioning-policy).

1. In a session, run `/plugin`. Open the "Marketplaces" tab, select `vasar-plugins-marketplace`, and select "Update marketplace". Or run `claude plugin update <plugin>@vasar-plugins-marketplace` in a shell for each plugin.
2. Run `/reload-plugins`, or start a new session.

Do not use `claude plugin marketplace update` for this. It refreshes the listing and leaves your plugins at their versions.

## Update the plugins automatically

Automatic updates are off by default for this marketplace. To turn them on, run `/plugin`, open the "Marketplaces" tab, select `vasar-plugins-marketplace`, and select "Enable auto-update". In a configuration file, add `"autoUpdate": true` next to `source` in the entry of `extraKnownMarketplaces`.

An update comes up to ten minutes after your first message in a session. That session keeps the old versions until you run `/reload-plugins` or start a new session. The official page says [when an update runs](https://code.claude.com/docs/en/plugins/loading#when-auto-update-runs).

## Official documentation

- Codex: [Package your plugin](https://developers.openai.com/plugins/build/plugins)
- [Install and manage plugins](https://code.claude.com/docs/en/plugins/install)
- [Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace)
- [Marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference)
- [Plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference)
- [Plugin loading reference](https://code.claude.com/docs/en/plugins/loading)
- [Plugin commands reference](https://code.claude.com/docs/en/plugins/cli-reference)
- [Configuration reference](https://code.claude.com/docs/en/settings-reference#extraknownmarketplaces)
