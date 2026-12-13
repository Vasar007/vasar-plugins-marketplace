#!/usr/bin/env bash
# Source this file after git-fixture.sh. Each case supplies its own job rules and second tally.
set -euo pipefail

make_guide() {
    fixture_init
    fixture_write previous.html <<'FIX_EOF'
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Return a packet</title><style>
*{box-sizing:border-box}
:root{color-scheme:light;--bg:#f4f3ee;--fg:#172936;--card:white;--line:#cbd5da;--ink:#076050;--track:#dae3e4}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#111b20;--fg:#ecf4f4;--card:#1d2c34;--line:#425661;--ink:#73e5be;--track:#445461}}
body{margin:auto;max-width:1080px;padding:clamp(14px,3vw,40px);font:1rem/1.5 system-ui;background:var(--bg);color:var(--fg)}
h1,h2,h3{line-height:1.2;margin:.5em 0} h1{font-size:clamp(2rem,4vw,3rem);letter-spacing:-.03em}
header small{font-weight:bold;letter-spacing:.13em;color:var(--ink)} nav,.buttons{display:flex;flex-wrap:wrap;gap:.45rem}
nav a,button,label,summary{display:inline-block;padding:.65rem .8rem;border:1px solid var(--line);border-radius:.5rem;cursor:pointer}
a,summary{color:var(--ink)} summary{display:list-item}button,label{font:inherit;background:var(--card);color:var(--fg)}
:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
section,figure,fieldset,details{margin:1rem 0 0;min-width:0;background:var(--card);padding:1rem;border:1px solid var(--line);border-radius:.8rem}
figure{margin-inline:0}figure,fieldset{break-inside:avoid}
.grid{display:grid;gap:0 1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr))}
.alt{font-family:Georgia,serif;font-size:1.1rem;max-width:880px}
.alt .grid{grid-template-columns:1fr}.alt section,.alt figure,.alt fieldset{border-radius:0;border-left:5px solid var(--ink)}
.diagram{overflow-x:auto}svg{display:block;max-width:100%;height:auto;color:var(--ink);font:600 16px system-ui}
svg text{fill:currentColor}svg rect{fill:var(--bg);stroke:currentColor}
figure p,figcaption{margin:.65rem 0}figcaption{font-weight:600}
[data-phase=current],button[aria-pressed=true],label:has(:checked){background:var(--ink);color:var(--bg)}
li{padding:.35rem}li::marker{font-weight:bold;color:var(--fg)}ol{padding-left:1.7rem}
textarea{display:block;max-width:100%;width:100%;height:8rem;font:inherit;resize:vertical;margin:.75rem 0}
.track{height:1rem;background:var(--track);border-radius:6px;overflow:hidden}.track span{display:block;height:100%;background:var(--ink);width:0}
legend{font-weight:bold;background:var(--card);padding:.25rem .5rem} label{display:block;margin:.5rem 0}output{display:block;font-weight:bold;margin:.75rem 0}
@media print{body{color:black;background:white}.buttons,nav,button{display:none}.diagram{overflow:visible}.grid{display:block}details::details-content{content-visibility:visible}details>p{display:block}}
</style></head>
<body class="base">
<header><small>WILLOW BANK / FIELD DESK</small><h1>Return a packet</h1>
<nav aria-label="Tasks"><a href="#routes">Trace a return</a> <a href="#decision">Decide what to shelve</a> <a href="#tally">Read the log</a></nav></header>
<main>
<section id="routes"><h2>Independent triggers</h2><div class="grid"><figure><div class="diagram"><svg width="347" height="46" viewBox="0 0 347 46" role="img" aria-label="Return scan starts Ticket" text-anchor="middle">
<title>Return scan starts Ticket</title><rect x="2" y="3" width="154" height="40" rx="10"/><text x="79" y="29">Return scan</text>
<path d="M156 23h34m-7 -6 7 6 -7 6" fill="none" stroke="currentColor" stroke-width="3"/>
<rect x="193" y="3" width="151" height="40" rx="10"/><text x="268" y="29">Ticket</text></svg></div><figcaption>Return scan starts Ticket. Rules §1.</figcaption></figure><figure><div class="diagram"><svg width="347" height="46" viewBox="0 0 347 46" role="img" aria-label="Nightly count starts Stock list" text-anchor="middle">
<title>Nightly count starts Stock list</title><rect x="2" y="3" width="154" height="40" rx="10"/><text x="79" y="29">Nightly count</text>
<path d="M156 23h34m-7 -6 7 6 -7 6" fill="none" stroke="currentColor" stroke-width="3"/>
<rect x="193" y="3" width="151" height="40" rx="10"/><text x="268" y="29">Stock list</text></svg></div><figcaption>Nightly count starts Stock list. Jobs §1.</figcaption></figure><figure><div class="diagram"><svg width="347" height="46" viewBox="0 0 347 46" role="img" aria-label="Ticket starts Auto shelving" text-anchor="middle">
<title>Ticket starts Auto shelving</title><rect x="2" y="3" width="154" height="40" rx="10"/><text x="79" y="29">Ticket</text>
<path d="M156 23h34m-7 -6 7 6 -7 6" fill="none" stroke="currentColor" stroke-width="3"/>
<rect x="193" y="3" width="151" height="40" rx="10"/><text x="268" y="29">Auto shelving</text></svg></div><figcaption>Ticket starts Auto shelving.</figcaption></figure></div>
<p>The count runs independently of the ticket and approval. Jobs §1.</p></section>
<section id="decision"><h2>Shelving decision</h2>
<p>A volunteer decides whether to shelve each packet. Rules §2.</p>
<p><strong>Never shelve damaged packets.</strong> Rules §3.</p>
<p>Disposal is unresolved. Stop and ask the desk lead.</p>
<a href="#desk">Find the desk</a></section>
<section id="tally"><h2>Evening logs</h2><details><summary>June examples</summary>
<p>June 4 · 18 returns · 2 damaged · june-04.csv</p>
</details></section>
<section id="desk"><h2>Desk C7</h2><code>packet show C7</code> <button>Copy command</button><output></output></section>
</main>
<script>document.querySelector('button').onclick=async()=>{
const message=document.querySelector('output')
try{await navigator.clipboard.writeText(document.querySelector('code').textContent);message.textContent='Copied'}
catch{message.textContent='Select the command and copy it by hand.'}
}</script>
</body></html>
FIX_EOF
    fixture_write rules.md <<'FIX_EOF'
1. A return scan opens an inspection ticket.
2. A volunteer decides whether to shelve each packet.
3. Never shelve damaged packets.
FIX_EOF
    fixture_write june-04.csv <<'FIX_EOF'
time,returns,damaged
20:58,18,2
FIX_EOF
    fixture_write events.csv <<'FIX_EOF'
time,event
21:00,Ticket
21:01,Nightly count
FIX_EOF
}
