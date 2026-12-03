# Code flow map

This recipe is only for a request for a map of code flow: states, steps, routes, a state machine, a job flow, or the flow of a module. A plan, a review, or a report about such code is another artifact. If the request is for another artifact, stop here, and use no part of this file. The recipe replaces the section "Core structure" of `SKILL.md`. Keep its parts, its order, and its marks, so that two maps of the same code have the same form.

## Form of the output

- HTML page: for a request that names HTML, a page, or a browser, or that asks to visualize the code.
- Text outline: for each other request. If the request names a file, save the outline there as Markdown. Else write it in the reply, with no file. The title is a `#` heading, and each part is a `##` heading.

Both forms hold the same parts and the same lines.

## Content

- Take the structure from the data of the code: a declared state machine, or a command of the project that prints it. Else read the code, as "Plain code" says.
- Show each route of the code one time, on its own line. Do not invent, drop, or merge a route.
- A route or a state that only a comment names, such as a TODO or commented-out code, goes into the part `Not in the code` and nowhere else.
- If no route from the start state leads to a state, mark the state `unreachable`.
- End each state header and each route line with its source, `path:line`, with the path from the repository root. For a route, it is the line that names the target. For a state, it is the line that declares it. If the code declares no kind for a flow or a step, leave the kind out.

## Parts

Use these headings, in this order, and no other headings except the state headers:

1. `Code flow map: <scope>`: the title. The scope is only the path of the mapped folder or file, or the name of the repository for the whole code. One sentence below it says where the structure comes from.
2. `Counts`: one number for each of Flows, States, Steps, Routes, Error routes, Catch routes, Unreachable, and Not in the code, in this order. Routes counts only the `→` lines. Catch routes counts the `catch` lines and the flow-wide lines.
3. `Legend`: the line `▶ start state · → route · ├ └ branch · ⇥ error route or catch route · ⇢ not in the code`.
4. `Flows`: a tree of the flows with their files, sorted by path. A flow that another flow runs goes below its first caller. A caller with no states, such as a schedule, gets a line here and no part 5.
5. `Flow: <name>`: one part for each flow, in the order of the tree. The start state comes first, then the other states, then the exit states, each group in source order.
6. `Not in the code`: one line for each item, sorted by path and line. If there are none, write `None`.
7. `Notes`: a short list of points that the map shows, for example a retry with no limit. If there are none, write `None`.

## Example

These are the parts 4 to 6 of the text outline of a made-up flow:

```text
## Flows

mail       src/mail/mail.ts
  audit    src/mail/audit.ts

## Flow: mail

mail  job  src/mail/mail.ts
on abort ⇥ dropped  src/mail/mail.ts:5

▶ draft · start  src/mail/mail.ts:7
  write-text  model
    TextTooLong ⇥ draft  src/mail/mail.ts:12
  on size
  ├ small → send  src/mail/mail.ts:16
  └ large → dropped  src/mail/mail.ts:17

send  src/mail/mail.ts:20
  post  computer
    ServerDown ⇥ dropped  src/mail/mail.ts:24
  log-mail  runs audit
  catch Timeout ⇥ dropped  src/mail/mail.ts:27
  → sent  src/mail/mail.ts:28

sent · exit  src/mail/mail.ts:30
  end: sent

dropped · exit  src/mail/mail.ts:34
  end: dropped

parked · exit · unreachable  src/mail/mail.ts:39
  end: parked

## Not in the code

ServerDown ⇢ parked  TODO  src/mail/mail.ts:38
⇢ archived  commented out  src/mail/mail.ts:44
```

The outline of a file is Markdown: each heading is a Markdown heading, and the lines below it are a `text` block. The flow header has no line number. A flow-wide route, such as an abort or a catch around the whole flow, stands below it. In a state, each step stands with its error routes. Then come the catch routes, then the branch or the `→` route, then the end value.

## Plain code

If no data declares the flow, use these rules:

- The name of a flow is the name of its entry function.
- A state is a value of the status field, else a function that the flow hands over to. Its line is the `def` or the first line of the function that handles it. If no function handles it, it is the first line that names it.
- A step is a call to another function or service, with its full name and no arguments, for example `services.mail.post`.
- A handler around one step gives an error route. A handler around several steps gives a catch route of the state. A handler around the whole flow gives a flow-wide `catch` line.

## HTML page

- Each part is an `h2`, and the title is the `h1`. Each line of the outline is one element with the same text and marks. `Counts` is a stats grid.
- Each state is a block with an `id`, and its header line is an `h3`. Each target is a link to its block. A badge does not replace the text of a header.
- Each flow has one mermaid `flowchart TD` above its states, with one edge for each route of the flow: `-->` for a route, and `-.->` for an error route or a catch route. The label of an edge is the text before the arrow. A flow-wide route starts at a node `any state`. Do not merge edges.

## More than 30 states

Write an index file with all parts except part 5, and one file for each flow with its part 5. The name of the file of a flow is the name of the index file plus `-<flow>`. Each line of the flow tree links to its file.
