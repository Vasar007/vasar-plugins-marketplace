---
name: write-markdown
description: Write Markdown files with no markdownlint warnings.
when_to_use: Use it to create or update any `.md` file, and for "update readme" or "fix markdown warnings".
---

# Write Markdown

Each Markdown file that you write or change passes markdownlint with the configuration of the repo.

## Limits

- Without a request of the user, install no tool, and create or change no configuration file (`.markdownlint.json`, `.vscode/settings.json`).
- Fix a warning in the text. Do not hide it with a `<!-- markdownlint-disable -->` comment. The one exception is a rule that the document cannot meet, for example MD033 for a needed `<details>` block. Then disable only that rule, only around that block.
- This skill does not commit.

## Check a file

1. Run `markdownlint --fix "<file>"`, and then `markdownlint "<file>"`. Quote a glob pattern.
2. Exit code 1 lists the broken rules. Fix them and run it again. After three failed attempts, or for an error outside your change, stop and report the last errors.
3. Exit codes 2 to 4 are errors of the tool or its configuration. Report them, and do not loop.
4. If the command prints its usage text, the path matched no file, even with exit code 0. Fix the path, and run it again.

The tool is [markdownlint-cli](https://github.com/igorshubovych/markdownlint-cli). If it is not installed, say so in the reply, and apply the [rules](https://github.com/DavidAnson/markdownlint/blob/main/doc/Rules.md) by hand.

## Style

- Use `-` as the list marker, and indent a nested list by 2 spaces.
- For a file over about 100 lines, add a contents list after the title.

## Front matter

A text value needs double quotes in two cases: it starts with one of ``[ { * & ! | > % @ ` ``, or it holds a colon and a space. Without the quotes, the YAML can break. Then the parser drops the whole front matter and shows no error, and a command or a skill loads with no description. Look at the old text values of the file too. Leave a real YAML list, such as `allowed-tools: [Read, Grep]`, and a block text (`>` or `|`) as they are.

```yaml
description: "Safe by default: skips inactive items."
argument-hint: "[<folder> ...] [exclude=<text>]"
```

After a change of front matter, run `claude plugin validate <folder>`. It reads skills, agents and commands, also outside a plugin. It can pass a value that is not valid YAML. If you are not sure about a value, parse it.

## A new configuration

If the user asks for a configuration and the repo has none, create `.markdownlint.json` in the project root:

```json
{
  "default": true,
  "MD013": false,
  "MD024": { "siblings_only": true },
  "MD033": { "allowed_elements": ["details", "summary", "br"] },
  "MD041": false
}
```
