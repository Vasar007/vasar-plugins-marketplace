# Visuals in documentation

## When to add a visual

If the content has one of these shapes, add the visual of its row.

| Content | Visual |
| --- | --- |
| Components and the calls or the data between them | Mermaid `flowchart LR`, one node for each component |
| A process with decisions or branches | Mermaid `flowchart TD`, one decision node for each decision, one end node for each outcome |
| Messages between parts, in time order | Mermaid `sequenceDiagram` |
| The states of an object and the events that change them | Mermaid `stateDiagram-v2` |
| Options compared on the same properties | Markdown table |
| A folder layout | Tree in a `text` code block |
| A command and what it prints | `console` code block with the command and its real output |
| A screen of a UI, or a step with motion such as a drag | Screenshot, GIF, or video, see "Images, GIFs, and videos" |

Do not add a visual for other content, for example a reference entry of one option or a short list of steps with no branch. A visual must carry facts, not decoration. Put the main diagram near the top of the document, before the details.

## Formats that render

Find the platform of the document first, for example from the remote URL or from a `.github/` folder or a `.gitlab-ci.yml` file.

- GitHub and GitLab render a fenced code block with the language `mermaid` as a diagram. Use mermaid there. Do not draw boxes and arrows as ASCII art. It does not render as a diagram.
- For another platform, read its docs for mermaid support. If it has none, use a table or a numbered list.
- For an HTML page that a user reads in a browser, use the skill `create-html-artifact`.

## Rules for a diagram

- Take each node and each arrow from the code, and use the names of the code. Add no part that the code does not have.
- Show one idea in one diagram. If a diagram is too large to read at a glance, split it.
- Give each branch arrow its condition as a label, for example `-->|4xx|`.
- Put each node label that holds punctuation in double quotes, for example `W["worker.handle()"]`. An unquoted bracket or parenthesis in a label breaks the diagram. A quoted label cannot hold a `"`. In a `sequenceDiagram` message, do not use `#` or `;`.
- If the command `mmdc` (mermaid-cli) runs on the machine, make sure that each diagram parses. Make a new empty folder outside the repository, and save the diagram there as `diagram.mmd`. In that folder, run `mmdc -i diagram.mmd -o diagram.svg`. Then delete only that new folder. An error before the parse, for example a browser that does not start, means that `mmdc` does not run. If `mmdc` does not run, read each label again against the label rules above.
- Give a text alternative. The text next to the diagram states the same facts, as a numbered list or a table.

## Images, GIFs, and videos

- Link only an image, a GIF, or a video that is in the repository: a file that you made in this run, a file that was there before, or a file that the user gave. A screenshot or a recording from a browser tool counts. Never say that a document has a visual that it does not have.
- If a UI step needs a screenshot or a recording and you have no tool to make it, mark the place with an HTML comment. The comment names the file to make and the steps to record it:

  ```markdown
  <!-- Missing GIF: docs/media/upload-a-file.gif. To record it: 1. Open the upload page. 2. Drag a file onto the drop zone. 3. Stop when the progress bar is full. -->
  ```

- Name each missing visual in your final reply.
