#!/usr/bin/env bash
# The create-documentation fixture. A scaffold sources this file after git-fixture.sh.
#
# make_relay_repo builds a small Python repo in the current folder: relay, a job relay with a command line.
# A job goes from relay/cli.py through relay/scheduler.py into relay/queue.py, which stores it in one of three
# backends (memory, sqlite, s3). Each backend stores the jobs as its docstring says. relay/worker.py takes the job,
# posts it with relay/sender.py, and puts a failed job into relay/dead_letter.py. The worker has five branches: an invalid payload, a 2xx reply, a 4xx reply,
# a 5xx reply or a timeout with attempts left, and a 5xx reply or a timeout with no attempts left.
# The repo has a GitHub workflow and a GitHub URL in its README, so its docs live on GitHub.
set -euo pipefail

make_relay_repo() {
    fixture_init
    fixture_write .gitignore <<'RELAY_EOF'
__pycache__/
*.pyc
RELAY_EOF
    fixture_write README.md <<'RELAY_EOF'
# relay

relay takes jobs from a JSON file and posts each job to its webhook URL. Failed jobs go to a dead letter store.

Source: https://github.com/example-org/relay

The s3 backend needs the package `boto3`. The other parts need only the Python standard library.

Run the tests with `python3 -m unittest discover -s tests`.
RELAY_EOF
    fixture_write .github/workflows/tests.yml <<'RELAY_EOF'
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 -m unittest discover -s tests
RELAY_EOF
    fixture_write relay/__init__.py <<'RELAY_EOF'
"""relay: post queued jobs to their webhooks."""
RELAY_EOF
    fixture_write relay/job.py <<'RELAY_EOF'
"""One job: a webhook URL, a JSON payload, and the count of attempts."""

import time
import uuid


class Job:
    def __init__(self, url, payload, job_id=None, attempts=0):
        self.id = job_id or uuid.uuid4().hex[:8]
        self.url = url
        self.payload = payload
        self.attempts = attempts
        self.state = "queued"
        self.not_before = 0
        self.reason = None

    def payload_is_valid(self):
        """A payload is valid if it is a JSON object with an "event" key."""
        return isinstance(self.payload, dict) and "event" in self.payload

    def is_ready(self):
        """A queued job is ready when its wait is over."""
        return self.state == "queued" and self.not_before <= time.time()

    def to_dict(self):
        return dict(vars(self))

    @classmethod
    def from_dict(cls, data):
        job = cls(data["url"], data["payload"])
        vars(job).update(data)
        return job
RELAY_EOF
    fixture_write relay/cli.py <<'RELAY_EOF'
"""The command line: relay send <file>, relay status, relay retry <job id>."""

import argparse
import json

from relay.dead_letter import DeadLetter
from relay.queue import Queue
from relay.scheduler import Scheduler


def main(argv=None):
    parser = argparse.ArgumentParser(prog="relay")
    sub = parser.add_subparsers(dest="command", required=True)
    send = sub.add_parser("send", help="queue the jobs of a JSON file")
    send.add_argument("file")
    sub.add_parser("status", help="show the state of each job")
    retry = sub.add_parser("retry", help="move a dead job back to the queue")
    retry.add_argument("job_id")
    args = parser.parse_args(argv)

    queue = Queue.from_environment()
    if args.command == "send":
        with open(args.file, encoding="utf-8") as handle:
            entries = json.load(handle)
        count = Scheduler(queue).schedule(entries)
        print(f"Queued {count} jobs on backend {queue.backend_name}.")
    elif args.command == "status":
        print(f"{'ID':<10}{'STATE':<10}{'ATTEMPTS':<10}URL")
        for job in queue.all_jobs():
            print(f"{job.id:<10}{job.state:<10}{job.attempts:<10}{job.url}")
    elif args.command == "retry":
        job = DeadLetter(queue).take(args.job_id)
        queue.put(job)
        print(f"Job {job.id} is back in the queue.")
    return 0
RELAY_EOF
    fixture_write relay/scheduler.py <<'RELAY_EOF'
"""The scheduler turns the entries of a JSON file into jobs and puts them into the queue."""

from relay.job import Job


class Scheduler:
    def __init__(self, queue):
        self.queue = queue

    def schedule(self, entries):
        """Each entry has a "url" and a "payload". Return the count of queued jobs."""
        for entry in entries:
            self.queue.put(Job(entry["url"], entry["payload"]))
        return len(entries)
RELAY_EOF
    fixture_write relay/queue.py <<'RELAY_EOF'
"""The queue of jobs. It keeps the jobs in the backend that RELAY_BACKEND names (default: memory)."""

import os
import time

from relay.backends import memory, s3, sqlite

BACKENDS = {"memory": memory.MemoryBackend, "sqlite": sqlite.SqliteBackend, "s3": s3.S3Backend}


class Queue:
    def __init__(self, backend, backend_name):
        self.backend = backend
        self.backend_name = backend_name

    @classmethod
    def from_environment(cls):
        name = os.environ.get("RELAY_BACKEND", "memory")
        return cls(BACKENDS[name](), name)

    def put(self, job):
        job.state = "queued"
        job.not_before = 0
        self.backend.save(job)

    def take(self):
        """Return the next ready job, or None. A job that waits for its next attempt is not ready."""
        return next((job for job in self.backend.all_jobs() if job.is_ready()), None)

    def ack(self, job):
        job.state = "done"
        self.backend.save(job)

    def retry(self, job, delay):
        job.attempts += 1
        job.state = "queued"
        job.not_before = time.time() + delay
        self.backend.save(job)

    def all_jobs(self):
        return self.backend.all_jobs()
RELAY_EOF
    fixture_write relay/backends/__init__.py <<'RELAY_EOF'
"""The storage backends of the queue."""
RELAY_EOF
    fixture_write relay/backends/memory.py <<'RELAY_EOF'
"""Keeps the jobs in a dict in memory.

The jobs are lost when the process stops. Only one process can use the queue. It is the fastest backend,
and it needs no configuration. Use it for tests and local runs.
"""


class MemoryBackend:
    def __init__(self):
        self.jobs = {}

    def save(self, job):
        self.jobs[job.id] = job

    def all_jobs(self):
        return list(self.jobs.values())
RELAY_EOF
    fixture_write relay/backends/sqlite.py <<'RELAY_EOF'
"""Keeps the jobs in a SQLite file at RELAY_SQLITE_PATH (default: relay.db).

The jobs stay after a restart. Several processes on one host can share the file. It is slower than memory.
"""

import json
import os
import sqlite3
from contextlib import closing

from relay.job import Job


class SqliteBackend:
    def __init__(self):
        self.path = os.environ.get("RELAY_SQLITE_PATH", "relay.db")
        self.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, data TEXT NOT NULL)")

    def execute(self, statement, values=()):
        with closing(sqlite3.connect(self.path)) as connection, connection:
            return connection.execute(statement, values).fetchall()

    def save(self, job):
        self.execute(
            "INSERT INTO jobs (id, data) VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET data = excluded.data",
            (job.id, json.dumps(job.to_dict())),
        )

    def all_jobs(self):
        return [Job.from_dict(json.loads(data)) for (data,) in self.execute("SELECT data FROM jobs ORDER BY rowid")]
RELAY_EOF
    fixture_write relay/backends/s3.py <<'RELAY_EOF'
"""Keeps the jobs as objects in the S3 bucket RELAY_S3_BUCKET.

The jobs stay after a restart. Workers on many hosts can share the bucket. It needs AWS credentials,
and it is the slowest backend, because each call goes over the network.
"""

import json
import os

from relay.job import Job

PREFIX = "jobs/"


class S3Backend:
    def __init__(self):
        import boto3  # Only this backend needs the package.

        self.bucket = os.environ["RELAY_S3_BUCKET"]
        self.client = boto3.client("s3")

    def save(self, job):
        body = json.dumps(job.to_dict()).encode("utf-8")
        self.client.put_object(Bucket=self.bucket, Key=f"{PREFIX}{job.id}.json", Body=body)

    def all_jobs(self):
        pages = self.client.get_paginator("list_objects_v2").paginate(Bucket=self.bucket, Prefix=PREFIX)
        keys = [entry["Key"] for page in pages for entry in page.get("Contents", [])]
        return [self.load(key) for key in keys]

    def load(self, key):
        return Job.from_dict(json.loads(self.client.get_object(Bucket=self.bucket, Key=key)["Body"].read()))
RELAY_EOF
    fixture_write relay/sender.py <<'RELAY_EOF'
"""Posts the payload of a job to its webhook URL and returns the HTTP status code."""

import json
import os
import urllib.error
import urllib.request

TIMEOUT_SECONDS = float(os.environ.get("RELAY_TIMEOUT", "10"))


class Sender:
    def post(self, url, payload):
        """Return the status code. A timeout raises TimeoutError."""
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                return response.status
        except urllib.error.HTTPError as error:
            return error.code
RELAY_EOF
    fixture_write relay/dead_letter.py <<'RELAY_EOF'
"""The dead letter store keeps each job that failed for good, with the reason."""


class DeadLetter:
    def __init__(self, queue):
        self.queue = queue

    def put(self, job, reason):
        job.state = "dead"
        job.reason = reason
        self.queue.backend.save(job)

    def take(self, job_id):
        job = next(job for job in self.queue.all_jobs() if job.id == job_id and job.state == "dead")
        job.attempts = 0
        return job
RELAY_EOF
    fixture_write relay/worker.py <<'RELAY_EOF'
"""The worker takes one job from the queue, posts it, and decides what happens to it."""

import os

MAX_ATTEMPTS = int(os.environ.get("RELAY_MAX_ATTEMPTS", "3"))


def backoff(attempts):
    """Seconds to wait before the next attempt: 2, 4, 8, ..."""
    return 2 ** (attempts + 1)


def handle(job, sender, queue, dead_letter, max_attempts=MAX_ATTEMPTS):
    """Return the outcome of one job: "done", "retry", or "dead"."""
    if not job.payload_is_valid():
        dead_letter.put(job, reason="invalid payload")
        return "dead"
    try:
        status = sender.post(job.url, job.payload)
    except TimeoutError:
        status = None
    if status is not None and 200 <= status < 300:
        queue.ack(job)
        return "done"
    if status is not None and 400 <= status < 500:
        dead_letter.put(job, reason=f"client error {status}")
        return "dead"
    # A 5xx reply or a timeout can pass on a later attempt.
    if job.attempts + 1 >= max_attempts:
        dead_letter.put(job, reason="too many attempts")
        return "dead"
    queue.retry(job, delay=backoff(job.attempts))
    return "retry"


def run(queue, sender, dead_letter):
    """Handle jobs until no job is ready. A job that waits for its next attempt stays in the queue."""
    while (job := queue.take()) is not None:
        handle(job, sender, queue, dead_letter)
RELAY_EOF
    fixture_write tests/__init__.py < /dev/null
    fixture_write tests/test_worker.py <<'RELAY_EOF'
import unittest

from relay.backends.memory import MemoryBackend
from relay.dead_letter import DeadLetter
from relay.job import Job
from relay.queue import Queue
from relay.worker import handle


class FakeSender:
    def __init__(self, result):
        self.result = result

    def post(self, url, payload):
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class HandleTests(unittest.TestCase):
    def setUp(self):
        self.queue = Queue(MemoryBackend(), "memory")
        self.dead = DeadLetter(self.queue)

    def outcome(self, result, payload=None, attempts=0):
        job = Job("https://hooks.example/a", payload or {"event": "x"}, attempts=attempts)
        return handle(job, FakeSender(result), self.queue, self.dead, max_attempts=3), job

    def test_2xx_is_done(self):
        self.assertEqual(self.outcome(204)[0], "done")

    def test_4xx_is_dead_at_once(self):
        outcome, job = self.outcome(404)
        self.assertEqual((outcome, job.reason), ("dead", "client error 404"))

    def test_5xx_retries_then_dies(self):
        self.assertEqual(self.outcome(503)[0], "retry")
        self.assertEqual(self.outcome(503, attempts=2)[0], "dead")

    def test_timeout_retries(self):
        self.assertEqual(self.outcome(TimeoutError())[0], "retry")

    def test_invalid_payload_is_dead(self):
        self.assertEqual(self.outcome(200, payload=["no event"])[0], "dead")


if __name__ == "__main__":
    unittest.main()
RELAY_EOF
    fixture_commit "add relay"
}
