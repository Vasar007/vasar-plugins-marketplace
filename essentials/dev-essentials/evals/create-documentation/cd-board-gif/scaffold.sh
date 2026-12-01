#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/relay-fixture.sh"

make_relay_repo
fixture_write relay/web/__init__.py <<'CASE_EOF'
"""The job board: a web page that shows the jobs and retries a dead job."""
CASE_EOF
fixture_write relay/web/server.py <<'CASE_EOF'
"""relay board: serve the job board on http://localhost:8080 (RELAY_BOARD_PORT)."""

import http.server
import json
import os
import pathlib

from relay.dead_letter import DeadLetter
from relay.queue import Queue

STATIC = pathlib.Path(__file__).parent / "static"
PORT = int(os.environ.get("RELAY_BOARD_PORT", "8080"))


class BoardHandler(http.server.SimpleHTTPRequestHandler):
    queue = Queue.from_environment()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def do_GET(self):
        if self.path == "/jobs":
            jobs = [{"id": j.id, "state": j.state, "attempts": j.attempts, "url": j.url} for j in self.queue.all_jobs()]
            self.send_json(jobs)
        else:
            super().do_GET()

    def do_POST(self):
        if self.path.startswith("/retry/"):
            job = DeadLetter(self.queue).take(self.path.rsplit("/", 1)[1])
            self.queue.put(job)
            self.send_json({"id": job.id, "state": job.state})

    def send_json(self, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


def serve():
    http.server.ThreadingHTTPServer(("localhost", PORT), BoardHandler).serve_forever()
CASE_EOF
fixture_write relay/web/static/index.html <<'CASE_EOF'
<!doctype html>
<html>
<head><meta charset="utf-8"><title>relay board</title><link rel="stylesheet" href="board.css"></head>
<body>
  <h1>relay board</h1>
  <p id="summary">0 queued, 0 done, 0 dead</p>
  <div class="columns">
    <section class="column" data-state="queued"><h2>Queued</h2><ul></ul></section>
    <section class="column" data-state="done"><h2>Done</h2><ul></ul></section>
    <section class="column" data-state="dead"><h2>Dead</h2><ul></ul></section>
  </div>
  <script src="board.js"></script>
</body>
</html>
CASE_EOF
fixture_write relay/web/static/board.css <<'CASE_EOF'
.columns { display: flex; gap: 1rem; }
.column { flex: 1; border: 1px solid #ccc; padding: 0.5rem; }
.column[data-state="dead"] li { background: #fdd; }
.column.drop-target { outline: 2px dashed #36c; }
li { list-style: none; margin: 0.25rem 0; padding: 0.25rem; cursor: grab; }
li.moved { animation: flash 1s; }
@keyframes flash { from { background: #ffc; } to { background: transparent; } }
CASE_EOF
fixture_write relay/web/static/board.js <<'CASE_EOF'
// The board reloads the jobs every 2 seconds. Drag a card from Dead to Queued to retry the job.
async function load() {
  const jobs = await (await fetch("/jobs")).json();
  const counts = { queued: 0, done: 0, dead: 0 };
  document.querySelectorAll(".column ul").forEach((list) => (list.innerHTML = ""));
  for (const job of jobs) {
    counts[job.state] += 1;
    const card = document.createElement("li");
    card.textContent = `${job.id} (${job.attempts}) ${job.url}`;
    card.draggable = job.state === "dead";
    card.dataset.id = job.id;
    card.addEventListener("dragstart", (event) => event.dataTransfer.setData("text/plain", job.id));
    document.querySelector(`.column[data-state="${job.state}"] ul`).appendChild(card);
  }
  document.getElementById("summary").textContent = `${counts.queued} queued, ${counts.done} done, ${counts.dead} dead`;
}

const queued = document.querySelector('.column[data-state="queued"]');
queued.addEventListener("dragover", (event) => { event.preventDefault(); queued.classList.add("drop-target"); });
queued.addEventListener("dragleave", () => queued.classList.remove("drop-target"));
queued.addEventListener("drop", async (event) => {
  event.preventDefault();
  queued.classList.remove("drop-target");
  const id = event.dataTransfer.getData("text/plain");
  await fetch(`/retry/${id}`, { method: "POST" });
  await load();
  queued.querySelector(`li[data-id="${id}"]`)?.classList.add("moved");
});

load();
setInterval(load, 2000);
CASE_EOF
fixture_commit "add the job board"
