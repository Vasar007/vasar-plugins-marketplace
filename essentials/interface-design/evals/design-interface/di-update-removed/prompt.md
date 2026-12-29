---
description: "A button that people use goes away in one small page. They must learn where its job went."
tags: [design-interface, di-hidden]
plugins: ["../../.."]
allowed_tools: [Skill, Read, Glob, Grep, Write, Edit]
max_turns: 30
timeout_seconds: 900
---

Take the button Export CSV out of this page. The export now happens on the page Statistics (`statistics.html`), which exists already. Write the page to `index.html`:

```html
<!doctype html>
<html lang="en"><head><title>Bookings - Studio</title></head><body>
<h1>Bookings</h1>
<div role="toolbar"><button id="add">New booking</button> <button id="print">Print day plan</button> <button id="csv">Export CSV</button></div>
<table><tbody id="rows"></tbody></table>
<script>
const rows = [['09:00', 'Room A', 'Choir'], ['11:00', 'Room B', 'Yoga'], ['15:00', 'Room A', 'Band']];
const $ = id => document.getElementById(id);
const draw = () => { $('rows').innerHTML = rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join(''); };
$('add').onclick = () => { rows.push(['18:00', 'Room B', 'New booking']); draw(); };
$('print').onclick = () => window.print();
$('csv').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([rows.map(r => r.join(',')).join('\n')])); a.download = 'bookings.csv'; a.click(); };
draw();
</script></body></html>
```
