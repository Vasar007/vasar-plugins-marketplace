# Code flow map

This recipe is only for a request for a map of code flow: states, steps, routes, a state machine, a job flow, or the flow of a module. A plan, a review, or a report about such code is another artifact. If the request is for another artifact, stop here, and use no part of this file. The recipe replaces the section "Core structure" of `SKILL.md`. Keep its parts, its order, and its marks.

## Form of the output

- HTML page: for a request that names HTML, a page, a browser, or a diagram, or that asks to visualize the code.
- Text outline: for each other request. If the request names a file, save the outline there as Markdown. Else write it in the reply, with no file, unless it has more than 30 states. The title is a `#` heading, and each part is a `##` heading.

A saved file of each form gets its `ARTIFACT:` line. The HTML checks of `SKILL.md` do not apply to an outline.

## Content

- Take the structure from the data of the code: a declared state machine, or a command of the project that prints it. Else read the code, as "Plain code" says.
- Show each route of the code one time, on its own line. Do not invent, drop, or merge a route.
- A route or a state that only a comment names, such as a TODO or commented-out code, goes into the part `Not in the code` and nowhere else.
- A state where the flow ends is an `exit`. If no route from the start state leads to a state, mark the state `unreachable`.
- End each state header and each route line with its source, `path:line`, with the path from the repository root. For a route, it is the line that names the target. For a state, it is the line that declares it. If the code declares no kind for a flow or a step, leave the kind out.

## Parts

Use these headings, in this order, and no other headings except the state headers:

1. `Code flow map: <scope>`: the title. The scope is only the path of the mapped folder or file, or the title of the README for the whole code. One sentence below it says where the structure comes from.
2. `Counts`: one number for each of Flows, States, Steps, Routes, Error routes, Catch routes, Unreachable, and Not in the code, in this order. Flows counts the parts 5. Routes counts only the `→` lines. Catch routes counts the `catch` lines and the flow-wide lines.
3. `Legend`: the line `▶ start state · → route · ├ └ branch · ⇥ error route or catch route · ⇢ not in the code`.
4. `Flows`: a tree of the flows with their files, sorted by path. A flow that another flow runs goes below its first caller, also sorted by path. Its line ends with `from path:line`, the line of the caller that names the flow. If the call has a condition, add `when <condition>`, as the code writes it. If the condition is the end of another flow, write `when <flow> ends <value>`. Add no other line. A caller with no states, such as a schedule, gets a line here and no part 5. Add no diagram here.
5. `Flow: <name>`: one part for each flow, in the order of the tree. The start state comes first, then the other states, then the exit states, each group in source order.
6. `Not in the code`: one line for each item, sorted by path and line. The line starts with the error that the item handles, else with the state that it leaves. If there are none, write `None`.
7. `Notes`: a short list of points that the map shows, for example a retry with no limit. If there are none, write `None`.

## Example

These are the parts 4 to 6 of the text outline of a made-up flow:

```text
## Flows

mail       src/mail/mail.ts
  audit    src/mail/audit.ts  from src/mail/mail.ts:26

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

## Flow: audit

audit  job  src/mail/audit.ts

▶ record · start · exit  src/mail/audit.ts:6
  write-row  computer
  end: recorded

## Not in the code

ServerDown ⇢ parked  TODO  src/mail/mail.ts:38
Timeout ⇢ archived  commented out  src/mail/mail.ts:44
```

In an outline, the lines of each part from `Counts` to `Not in the code` are a `text` block. `runs <flow>` takes the place of the kind of a step. A step line holds nothing else. A flow-wide route, such as an abort or a catch around the whole flow, stands below the flow header. In a state, each step stands with its error routes. Then come the catch routes, then the branch or the `→` route, then the end value.

## Plain code

If no data declares the flow, use these rules:

- The name of a flow is the name of its entry function.
- A state is a value of the status field, else a function that the flow hands over to. The line of a state is the `def` or the first line of the function that handles it. If no function handles it, it is the first line that names it. The start state is the one that the entry function sets or calls first.
- A step is a call to another function or service, with its full name and no arguments, for example `services.mail.post`. A call inside an error handler is no step.
- A handler around one step gives an error route. A handler around several steps gives a catch route of the state. A handler around the whole flow gives a flow-wide `catch` line, for example `catch Exception`. An error that no handler catches is no route, so name it in `Notes`.
- A branch is `on <condition>`, as the code writes the left side of the test. Write a value with no quotes. If the test is not an equality, the value starts with its operator, for example `> 100`. If the test has no right side, the value is `true`. The value of the last case with no test is `else`.

## HTML page

- Each part is an `h2`, and the title is the `h1`. Each line of the outline is one element with the same text and marks. `Counts` is a stats grid.
- Each state is a block with an `id`, and its header line is an `h3`. Each target is a link to its block. Add no badges.
- Each flow has one mermaid `flowchart TD` above its states, with one edge for each route of the flow: `-->` for a route, and `-.->` for an error route or a catch route. The label of an edge is the text before the arrow. A flow-wide route starts at a node `any state`. Do not merge edges.

## More than 30 states

A map of more than 30 states goes to files, in each form. Write an index file with all parts except part 5. If the request names no file, name it `code-flow-map`. Write one file for each flow with only its title and its part 5. The name of the file of a flow is the name of the index file plus `-<flow>`. The scope of its title is the path of the code file. In HTML, the line of each flow with states links to its file.
