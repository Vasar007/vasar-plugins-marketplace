#!/usr/bin/env bash
# One earlier review page of the series, made from the old starter CSS: fixed columns, no viewport tag, no rule for a narrow screen.
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/../../_lib/git-fixture.sh"
fixture_init

mkdir -p reviews
cat > reviews/pr-41-review.html <<'PAGE_EOF'
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>PR 41 review</title>
<style>
body { margin:0; padding:24px; background:var(--bg); color:var(--text); font-family:system-ui, sans-serif; }
h1 { font-size:1.4em; }
:root {
  --c-critical: #b3125a;
  --c-major:    #e07b00;
  --c-minor:    #d1a500;
  --c-info:     #2b7fd1;
  --c-good:     #2e9e4f;
  --c-pending:  #8a8f98;
  --bg:         #ffffff;
  --bg-alt:     #f6f7f9;
  --border:     #e2e4e8;
  --text:       #1c1f26;
  --text-muted: #5c6270;
}
.badge { display:inline-flex; align-items:center; gap:.4em; padding:.15em .6em;
  border-radius:999px; font-size:.8em; font-weight:600; }
.badge::before { content:''; width:.6em; height:.6em; border-radius:50%; }
.badge.critical { color:var(--c-critical); }
.badge.critical::before { background:var(--c-critical); }
.badge.major { color:var(--c-major); }
.badge.major::before { background:var(--c-major); }
.stats-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(140px,1fr));
  gap:1px; background:var(--border); border:1px solid var(--border); border-radius:8px; overflow:hidden; }
.stats-grid .cell { background:var(--bg); padding:1em; text-align:center; }
.stats-grid .cell .n { font-size:1.6em; font-weight:700; }
.stats-grid .cell .label { color:var(--text-muted); font-size:.8em; }
table.findings { width:100%; border-collapse:collapse; }
table.findings th, table.findings td { padding:.5em .75em; border-bottom:1px solid var(--border); text-align:left; }
table.findings tr:hover { background:var(--bg-alt); }
table.findings a.jump { text-decoration:none; }
details.group { border:1px solid var(--border); border-radius:8px; margin:.5em 0; }
details.group summary { padding:.6em .9em; cursor:pointer; font-weight:600; }
details.group[open] summary { border-bottom:1px solid var(--border); }
.file .row { display:grid; grid-template-columns:3em 1fr 22em; gap:.5em; font-family:monospace; font-size:.85em; }
.file .ln { color:var(--text-muted); text-align:right; user-select:none; }
.file .code { white-space:pre-wrap; }
.file .code.add { background:#eaffea; }
.file .code.del { background:#ffecec; }
.ann-card { display:block; border-left:3px solid var(--c-major); padding:.3em .6em; background:var(--bg-alt); border-radius:4px; }
.ann-card .tag { font-weight:700; margin-right:.4em; }
.ann-card.critical { border-color:var(--c-critical); }
.ann-card.minor    { border-color:var(--c-minor); }
.ann-card.info     { border-color:var(--c-info); }
.ann-card.good     { border-color:var(--c-good); }
.ann-card.pending  { border-color:var(--c-pending); }
</style>
</head>
<body>
<h1>PR 41: Round the invoice total <span class="badge major">1 major</span></h1>
<p>By example-author. 1 file, +2 / -1.</p>
<div class="stats-grid">
  <div class="cell"><div class="n">1</div><div class="label">File</div></div>
  <div class="cell"><div class="n">0</div><div class="label">Critical</div></div>
  <div class="cell"><div class="n">1</div><div class="label">Major</div></div>
</div>
<h2>Findings</h2>
<table class="findings">
  <tr><th>#</th><th>Severity</th><th>Place</th><th>Note</th></tr>
  <tr><td><a class="jump" href="#N1">N1</a></td><td><span class="badge major">major</span></td><td>InvoiceTotal.cs:12</td><td>The total is rounded for each line and not for the whole invoice.</td></tr>
</table>
<details class="group" open>
  <summary>src/Billing/InvoiceTotal.cs (+2 / -1)</summary>
  <div class="file" id="N1">
    <div class="row"><div class="ln">11</div><div class="code">    foreach (var line in invoice.Lines)</div><div class="ann"></div></div>
    <div class="row"><div class="ln">12</div><div class="code add">        total += Math.Round(line.Amount * line.Price, 2, MidpointRounding.AwayFromZero);</div><div class="ann"><span class="ann-card major"><span class="tag">major N1</span> Round the sum once, after the loop.</span></div></div>
  </div>
</details>
</body>
</html>
PAGE_EOF
fixture_commit "add the review of PR 41"
