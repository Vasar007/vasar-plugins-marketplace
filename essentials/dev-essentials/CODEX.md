# Use the workflows in Codex

When a shared skill names a Claude Code feature, use these rules. Keep the task, approval gates, and checks of the skill.

## Find a tool or file

- For `Skill`, select the installed skill by its full name, such as `dev-essentials:review-loop`. Read its `SKILL.md` before use.
- For `CLAUDE_SKILL_DIR`, use the folder of that file. For `CLAUDE_PLUGIN_ROOT`, use the folder above `skills/` in that package. Resolve each path before a shell call.
- For a slash command, read `commands/<name>.md` in the package. Treat the user input as its arguments. Follow the body and apply these same rules. Never run the file as a shell script.
- For `Read`, `Grep`, and `Edit`, use the available file reader, search tool, and patch tool. Use the shell of the current host.
- For a named MCP operation, find the equivalent operation in the connected tools. For GitHub, follow `dev-essentials:github-conventions`: `gh` first, then the connected GitHub tools.
- For `AskUserQuestion`, use the question tool or ask in chat. Preserve any step that needs approval.

## Choose a reviewer

Follow an explicit choice of model or provider. If that model is unavailable, report the gap before you switch.
For a default model in a shared skill, match the job to a model available to the current client.
Use a fast model for extraction, a coding model for a settled plan, and a reasoning model for design or review.
Never pass a Claude model name to a Codex model field.

If the session permits delegation, use an agent for independent work. Read a named agent brief in `agents/<name>.md` in its package.
Pass the task, limits, and required evidence to the worker. A task name that a Codex dispatch needs makes no named teammate. A Markdown field alone cannot restrict tool access.
If a required independent review cannot run, report that gate as open.

## Work without an optional plugin

No workflow needs another plugin.

- For `simplify`, which is a part of Claude Code, do the pass by the text of the step that names it. Look for repeated code, needless parts, and waste in the named range, and keep the behavior.
- For `skill-creator`, use the available skill authoring guide. If it is absent, test the trigger, a near miss, and the result by hand.

## Finish a task

Check all paths in a patch before a write. The optional `kb` plugin needs a trusted root and active Codex hooks.
Run the project checks and review the diff. Record open questions and test results in the task files before you change sessions.
If a skill asks for a Claude trailer or footer, use the attribution of the actual client and of the user. Never claim an author that did not write the change.
Use the sync method of the project. Avoid two writers in the same folder.
