# Visuals in documentation

The section "Visuals" of `SKILL.md` points here. Readers skim. A diagram shows the parts of a system or the branches of a process faster than text.

## When to add a visual

If the content has one of these shapes, add the visual of its row.

| Content | Visual |
| --- | --- |
| Components and the calls or the data between them | Mermaid `flowchart LR`, one node for each component |
| A process with decisions or branches | Mermaid `flowchart TD`, one decision node for each branch, one end node for each outcome |
| Messages between parts, in time order | Mermaid `sequenceDiagram` |
| The states of an object and the events that change them | Mermaid `stateDiagram-v2` |
| Options compared on the same properties | Markdown table |
| A folder layout | Tree in a `text` code block |
| A command and what it prints | `console` code block with the command and its real output |
| A screen of a UI, or a step with motion such as a drag | Screenshot, GIF, or video, see "Images, GIFs, and videos" |

Do not add a visual for other content, for example a reference entry of one option or a short list of steps with no branch. A visual must carry facts, not decoration. Put the main diagram near the top of the document, before the details.

## Formats that render

Find the platform of the document first, for example from the remote URL or from a `.github/` folder or a `.gitlab-ci.yml` file.

- GitHub and GitLab render a fenced code block with the language `mermaid` as a diagram. Use mermaid there. Do not draw boxes and arrows as ASCII art. It does not render as a diagram. An edit of its text also breaks its lines.
- For another platform, read its docs for mermaid support. If it has none, use a table or a numbered list.
- For an HTML page that a user reads in a browser, use the skill `create-html-artifact`.

## Rules for a diagram

- Take each node and each arrow from the code, and use the names of the code. Add no part that the code does not have.
- Show one idea in one diagram. If a diagram is too large to read at a glance, split it.
- Give each branch arrow its condition as a label, for example `-->|4xx|`.
- Put each node label that holds punctuation in double quotes, for example `W["worker.handle()"]`. An unquoted bracket or parenthesis in a label breaks the diagram. More traps are in `../../create-html-artifact/references/mermaid-gotchas.md`.
- If the command `mmdc` (mermaid-cli) runs on the machine, render each diagram once to make sure that it parses: `mmdc -i diagram.mmd -o diagram.svg`. Else read each label again against the rule above.
- Give a text alternative. The text next to the diagram states the same facts, as a numbered list or a table. Then a reader of the raw Markdown or a screen reader still gets each fact.

## Images, GIFs, and videos

- Link only an image, a GIF, or a video that you made in this run and saved in the repository. A screenshot or a recording from a browser tool counts. Never link a file that does not exist. Never say that a document has a visual that it does not have.
- If a screenshot or a recording helps and you have no tool to make it, mark the place with an HTML comment. The comment names the file to make and the steps to record it:

  ```markdown
  <!-- Missing GIF: docs/media/upload-a-file.gif. To record it: 1. Open the upload page. 2. Drag a file onto the drop zone. 3. Stop when the progress bar is full. -->
  ```

- Name each missing visual in your final reply, so that the user can make it.
