# Installing and updating

For the short steps, see the [README](../README.md#install). Choose the instructions for your client.

- [Install or update plugins in Codex](#install-in-codex).
- In Claude Code, [add the marketplace](#add-the-marketplace), then [install one plugin](#install-one-plugin) or [enable plugins for a project](#enable-plugins-for-a-project).
- [Update Claude Code plugins](#update-the-plugins) or [turn on automatic updates](#update-the-plugins-automatically).

In either client, install the whole plugin. A skill can use a path relative to the plugin root. For example, `compose-pr` reads [`references/notes-root.md`](../essentials/dev-essentials/references/notes-root.md) from the root of `dev-essentials`. If you copy only the skill folder, that path no longer leads to the file.

The [desktop sounds plugin](../essentials/desktop-sounds/README.md) contains scripts only. In either client, enable, update and remove its local hooks separately.

## Install in Codex

Run these commands in a shell with the Codex CLI. Keep only the plugins that you need. Install `dev-essentials` before `dotnet-backend-dev`.

```sh
codex plugin marketplace add https://github.com/Vasar007/vasar-plugins-marketplace.git
codex plugin add desktop-sounds@vasar-plugins-marketplace
codex plugin add dev-essentials@vasar-plugins-marketplace
codex plugin add doc-styles@vasar-plugins-marketplace
codex plugin add dotnet-backend-dev@vasar-plugins-marketplace
codex plugin add kb@vasar-plugins-marketplace
codex plugin add meetings@vasar-plugins-marketplace
codex plugin list --marketplace vasar-plugins-marketplace --json
```

Look for each selected plugin in `installed`. For plugins with skills, start a new session and check the skill list.
To update the catalog, run `codex plugin marketplace upgrade vasar-plugins-marketplace`. Repeat the add commands for your plugins and check their versions.
To remove one, run `codex plugin remove meetings@vasar-plugins-marketplace` with its name.

Read [the Codex workflow guide](../essentials/dev-essentials/CODEX.md) before the first task.
In your Codex instructions, use this rule to find the current copy after an update.

> Read `CODEX.md` beside the `skills` folder of the active `dev-essentials` plugin. Do not save a versioned cache path.

Codex loads the same skill files. Claude Code commands and agent definitions are files that Codex can read. The [first review request](../README.md#try-it) uses `commands/help-review-pr.md` in the active plugin. Never run the Markdown file in a shell.

For notes, [set the trusted root and review the Codex hooks](../knowledge/kb/README.md#codex).
The Claude hooks for sync and style checks stay in Claude Code.
Run your checks before you save a result. Keep a separate sync job for a shared knowledge base.

For a managed workspace, an administrator can [sync a GitHub marketplace](https://learn.chatgpt.com/docs/enterprise/plugin-management).
The local commands above apply to one Codex home.

## Add the marketplace

The rest of the install and update steps apply to Claude Code. In a Claude Code session, run this command. The `owner/repo` form is the short form for a GitHub repository.

```text
/plugin marketplace add Vasar007/vasar-plugins-marketplace
```

The full URL works too:

```text
/plugin marketplace add https://github.com/Vasar007/vasar-plugins-marketplace
```

To add the marketplace in a configuration file, use `.claude/settings.local.json`:

```json
{
  "extraKnownMarketplaces": {
    "vasar-plugins-marketplace": {
      "source": {
        "source": "git",
        "url": "https://github.com/Vasar007/vasar-plugins-marketplace"
      }
    }
  }
}
```

Claude Code reads this entry only after you accept the trust dialog for the folder of the project.

## Install one plugin

To review a plugin first, type `/plugin install dev-essentials` in Claude Code without selecting a suggestion. In the details pane, make sure that the marketplace is `vasar-plugins-marketplace`.

The pane can omit the list of components. From the [plugin table](../README.md#plugins), open the plugin folder. Follow the [source review guide](https://code.claude.com/docs/en/plugins/security#review-a-plugin-before-you-install) before you install the plugin. If the plugin has a `hooks/hooks.json` file, read it to see which commands run. Then choose a scope for your user account, the project, or only your local copy of the project.

In Claude Code v2.1.339 or later, these commands install plugins for your user account without asking you first. Run only the commands for the plugins you need.

```text
/plugin install desktop-sounds@vasar-plugins-marketplace
/plugin install dev-essentials@vasar-plugins-marketplace
/plugin install doc-styles@vasar-plugins-marketplace
/plugin install dotnet-backend-dev@vasar-plugins-marketplace
/plugin install kb@vasar-plugins-marketplace
/plugin install meetings@vasar-plugins-marketplace
```

The last line of the install summary says whether the plugin is active. If Claude Code leaves the plugin pending to preserve the prompt cache, you can wait for the next session. To activate it now, run `/reload-plugins --force`. The next request cannot reuse the cached prompt.

`dotnet-backend-dev` uses skills and agents of `dev-essentials`, so it declares it as a dependency. If you install it, Claude Code also installs `dev-essentials` at the same scope.

In your shell, `claude plugin install <plugin>@vasar-plugins-marketplace` installs at user scope. With Claude Code v2.1.292 or later, this one command adds the marketplace and installs the plugin:

```bash
claude plugin install dev-essentials --marketplace Vasar007/vasar-plugins-marketplace
```

## Enable plugins for a project

To enable specific plugins for a project, extend the same `.claude/settings.local.json` file:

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
    "dev-essentials@vasar-plugins-marketplace": true,
    "dotnet-backend-dev@vasar-plugins-marketplace": true
  }
}
```

After you edit the configuration or install a plugin from your shell, run `/reload-plugins` in a running session. This loads the changes without a restart. A plugin that a project file enables can still need an install on your machine. The official page [Plugin loading reference](https://code.claude.com/docs/en/plugins/loading#enabled-in-project-settings-but-not-installed) explains this case.

## Update the plugins

A push to `main` does not change the plugins that you installed. Claude Code compares the `version` in the `plugin.json` of a plugin with the version of the installed copy. If the two versions are the same, the installed copy stays. For the rules of a new version, see [Versioning Policy](../AGENTS.md#versioning-policy).

After a new release, update the plugins in one of these ways:

1. In a session, run `/plugin`, open the "Marketplaces" tab, select `vasar-plugins-marketplace`, and select "Update marketplace". The docs say that this refreshes the listing and updates the plugins that you installed from it.
2. In your shell, run `claude plugin update <plugin>@vasar-plugins-marketplace` for each plugin.

Then run `/reload-plugins` in a running session to load the new versions. If you do not, the next session loads them.

The command `/plugin marketplace update vasar-plugins-marketplace` updates the listing of the marketplace. The docs do not say that this named command also updates the installed plugins. Only the case with no name is clear: in a shell, `claude plugin marketplace update` with no name refreshes every listing and leaves the installed plugins at their versions. So use one of the two ways above to update a plugin.

## Update the plugins automatically

For this marketplace, automatic updates are off by default. To turn them on in a session, run `/plugin`, open the "Marketplaces" tab, select `vasar-plugins-marketplace`, and select "Enable auto-update". To turn them on in the configuration, add `"autoUpdate": true` next to `source` in the `extraKnownMarketplaces` entry of the marketplace:

```json
{
  "extraKnownMarketplaces": {
    "vasar-plugins-marketplace": {
      "source": {
        "source": "git",
        "url": "https://github.com/Vasar007/vasar-plugins-marketplace"
      },
      "autoUpdate": true
    }
  }
}
```

With automatic updates, Claude Code waits a random delay of up to ten minutes after your first message in a session. Then it refreshes the marketplace and updates the plugins on disk. The running session keeps the old versions. To load the new versions, run `/reload-plugins` or start a new session.

The page [Keep plugins updated](https://code.claude.com/docs/en/plugins/install#keep-plugins-updated) gives the details. The page [When auto-update runs](https://code.claude.com/docs/en/plugins/loading#when-auto-update-runs) gives the timing.

## Official documentation

For Codex, see [Package your plugin](https://developers.openai.com/plugins/build/plugins) for the plugin layout and marketplace commands.

These pages cover Claude Code plugins.

- [Install and manage plugins](https://code.claude.com/docs/en/plugins/install): Install scopes, private marketplaces, and updates.
- [Create a marketplace](https://code.claude.com/docs/en/plugins/create-marketplace): Plugin entries, plugin sources, and validation.
- [Marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference): All fields of `marketplace.json`.
- [Plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference): All fields of `plugin.json` and the layout of a plugin.
- [Plugin loading reference](https://code.claude.com/docs/en/plugins/loading): The plugin cache, the version of a plugin, and automatic updates.
- [Plugin commands reference](https://code.claude.com/docs/en/plugins/cli-reference): The `claude plugin` commands, `/plugin`, and `/reload-plugins`.
- [Configuration reference](https://code.claude.com/docs/en/settings-reference#extraknownmarketplaces): The keys `extraKnownMarketplaces` and `enabledPlugins`.
