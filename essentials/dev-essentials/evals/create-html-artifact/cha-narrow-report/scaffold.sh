#!/usr/bin/env bash
# The report of the last week: a fixed page width, a fixed side column, no viewport tag and no rule for a narrow screen.
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/../../_lib/git-fixture.sh"
fixture_init

mkdir -p reports
cat > reports/week-23.html <<'PAGE_EOF'
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Week 23 report</title>
<style>
:root { --ink:#20303c; --line:#d5dde3; --soft:#f2f6f8; --mark:#0f766e; }
body { width:1080px; margin:0 auto; padding:24px; color:var(--ink); font-family:Georgia, serif; }
.layout { display:grid; grid-template-columns:720px 320px; gap:32px; }
.numbers { display:grid; grid-template-columns:240px 240px 240px; border:1px solid var(--line); }
.numbers div { padding:16px; background:var(--soft); }
.numbers b { display:block; font-size:1.8em; color:var(--mark); }
aside { border-left:3px solid var(--mark); padding-left:16px; }
</style>
</head>
<body>
<h1>Week 23</h1>
<div class="layout">
  <main>
    <section class="numbers">
      <div><b>1,190</b>Orders</div>
      <div><b>21</b>Failed payments</div>
      <div><b>2.6 days</b>Average delivery</div>
    </section>
    <h2>Done</h2>
    <ul><li>The export file name now has a date.</li></ul>
    <h2>Open</h2>
    <ul><li>The invoice number repeats after a restart. Owner: billing team.</li></ul>
  </main>
  <aside>
    <h2>Next week</h2>
    <ul><li>Reject an import file with no header row.</li></ul>
  </aside>
</div>
</body>
</html>
PAGE_EOF
fixture_commit "add the report of week 23"
