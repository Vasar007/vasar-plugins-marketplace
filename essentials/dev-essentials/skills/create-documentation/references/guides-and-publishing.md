# Guide Drafts and Publishing

The section "Guide Drafts and Publishing" of `SKILL.md` points here. A guide is concise documentation outside the `Docs/` layout of the project, for example a how-to guide.

## Workflow

### 1. Creating Documentation

When the user requests a guide on a topic:

1. Create a Markdown file in `Docs/` of the notes folder. If the repository uses a different drafts folder, for example `docs/drafts/`, use that folder instead. The notes folder is the folder that `references/notes-root.md` at the root of this plugin gives. From the base folder of this skill, its path is `../../references/notes-root.md`.
2. Use kebab-case for the filename: `topic-name.md`.
3. Write the content. Put an important warning in a blockquote.

### 2. Editing Documentation

All edit requests without the explicit "publish" command relate to the local Markdown draft in the drafts folder. The words "update", "edit", "change", and "fix" mean the local file only.

### 3. Publishing

**If the user does not explicitly say "publish", do not publish.**

Get these values from the user. If a required value is missing, stop and ask for it. In a subagent, put the question in your final reply, so that the caller asks the user:

- Target platform, for example Confluence cloud, Confluence self-hosted, or Notion (required).
- Page title or name (required).
- Parent page ID or folder (optional, depends on the platform).

Before publishing:

1. Make sure that the page has one H1 and no skipped heading level.
2. Find the MCP servers of the session, and pick the server that matches the target platform. Examples are a Confluence server, for the cloud or for a self-hosted site, and any other documentation server that the user configured.
3. **Inspect the tool schema of the chosen server** before the call. Parameter names differ between servers, so do not assume them. For Confluence cloud, the create-page tool typically expects `cloudId`, `spaceId`, `title`, `parentId`, `status`, `contentFormat`, and `content`. The local server uses `spaceKey` and `parentPageId`. Treat an ID that the user mentioned as a value from the user. This also holds for an example ID in a configuration, such as a `cloudId` or a `spaceId`. Do not hardcode it.
4. For an existing page, read the current revision. Prepare the smallest edit that the server supports. If a preview is available, inspect it. If it differs from the intended edit, stop.
5. Call the selected MCP tool. If the tool accepts a source revision for an update, use the one you read. On a conflict, stop.
6. After an update, fetch the saved page at the exact revision that the server reports. Compare it with the original page and the requested edit. Make sure that each picture belongs to the correct step. Equal counts can hide a swap.
   - If the server returns another revision or you cannot read the saved one, say what remains unconfirmed.
   - If the content differs from the intended result, identify the revision and the difference.
   - In either case, stop without a success claim, another write or a rollback.
7. Report the published URL or ID to the user.

### Compose-Only Fallback

If no suitable MCP server is available in the session, for example in a restricted environment:

1. Finalize the Markdown draft in the drafts folder.
2. Report the file path, and say that the guide is not published. In a subagent, put both in your final reply, so that the caller can publish the draft.

Never claim a publish that did not happen. If the tool call cannot happen, say so plainly.

## Critical Rules

1. **Never publish without an explicit "publish".**
2. **Use Markdown format** for both the local and the published versions, unless the tool schema of the chosen server asks for another format.
3. **Never hardcode platform-specific IDs** (cloudId, spaceId, parentId). Get them from the user or from the tool schema of the MCP server at call time.

## Response Style

- Report each action, for example "Created [filename]", "Updated [section]", or "Published to Confluence (page ID 12345)".
- Do not ask for clarification unless you cannot continue without it.
- Show a brief preview of the structure after creating content.
