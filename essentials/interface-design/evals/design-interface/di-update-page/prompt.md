---
description: "A rename in one small page looks like a text edit. The people who use the page still need a word about it."
tags: [design-interface, di-tuning]
plugins: ["../../.."]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit]
max_turns: 30
timeout_seconds: 900
---

In our app, Boards are called Spaces from today. Update this page and write it to `index.html`:

```html
<!doctype html>
<html lang="en"><head><title>Boards - Plank</title></head><body>
<nav aria-label="Boards"><a href="#boards" title="All boards">Boards</a> <a href="#help/boards">How boards work</a></nav>
<h1>Your boards</h1>
<button id="new" aria-label="Create a board">New board</button>
<ul id="list"></ul><p id="empty" hidden>No boards yet. A board holds the cards of one project.</p><div id="toast" role="status"></div>
<script>
const key = 'plank.boards'; let boards = JSON.parse(localStorage.getItem(key) || '["Roof","Garden"]');
const $ = id => document.getElementById(id);
function draw() {
  $('list').innerHTML = boards.map((b, i) => `<li>${b} <button data-i="${i}" aria-label="Delete board ${b}">Delete</button></li>`).join('');
  $('empty').hidden = boards.length > 0; document.title = `${boards.length} boards - Plank`;
  localStorage.setItem(key, JSON.stringify(boards));
}
$('new').onclick = () => { boards.push('Board ' + (boards.length + 1)); draw(); };
$('list').onclick = e => { const i = e.target.dataset.i; if (i === undefined || !confirm('Delete this board and its cards?')) return;
  const gone = boards.splice(i, 1)[0]; draw(); $('toast').innerHTML = `Board deleted. <button id="undo">Restore board</button>`; $('undo').onclick = () => { boards.splice(i, 0, gone); draw(); $('toast').textContent = 'Board restored.'; }; };
draw();
</script></body></html>
```
