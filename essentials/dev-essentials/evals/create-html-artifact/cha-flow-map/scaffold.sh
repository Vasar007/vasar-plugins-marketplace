#!/usr/bin/env bash
set -euo pipefail

# Three jobs in src/jobs declare their state machines as data: 10 states, 7 error routes, 2 catch routes, 1 abort
# route, 3 next routes, and 1 branch with 2 values. The job publish runs the job cleanup. No route reaches the state
# stale-cache of the job cleanup. Two plants tempt a wrong map: a TODO comment names a route LockHeld to stale-cache
# that the code does not have, and the state rolled-back is commented out.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init

fixture_write README.md <<'FIX_EOF'
# build runner

A small service that builds a repository, publishes the bundle, and cleans up the temp folders. Each job is a state
machine in `src/jobs/`.
FIX_EOF

fixture_write src/jobs/lib.ts <<'FIX_EOF'
// A small state machine library. A job declares its states as data.
export type StepKind = "computer" | "model" | "job";

export interface Step {
  id: string;
  kind: StepKind;
  does: string;
  // The job that a step of the kind "job" runs.
  runs?: string;
  // Each error that the step can throw, and the state that the job moves to.
  errors?: Record<string, string>;
}

export interface State {
  role?: "start" | "exit";
  steps: Step[];
  // The state after the last step, when no error happened.
  next?: string;
  // The states after the last step, by the value that the step returned.
  on?: { value: string; to: Record<string, string> };
  // An error that a step of the state throws and that no route of the step names.
  catch?: Record<string, string>;
  // The value that the job returns when it ends in this state.
  end?: string;
}

export interface Job {
  id: string;
  start: string;
  // The state that the job moves to when the user stops it, from each state.
  onAbort?: string;
  states: Record<string, State>;
}

export function defineJob(job: Job): Job {
  return job;
}

export function step(s: Step): Step {
  return s;
}
FIX_EOF

fixture_write src/jobs/build.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const buildJob = defineJob({
  id: "build",
  start: "check-out",
  onAbort: "build-failed",
  states: {
    "check-out": {
      role: "start",
      steps: [
        step({
          id: "fetch-repo",
          kind: "computer",
          does: "Clones the repository at the requested commit.",
          errors: {
            RepoNotFound: "build-failed",
            AuthDenied: "check-out",
          },
        }),
      ],
      next: "compile",
    },
    compile: {
      steps: [
        step({
          id: "run-compiler",
          kind: "computer",
          does: "Compiles the sources.",
          errors: { CompileError: "build-failed" },
        }),
        step({
          id: "write-artifact",
          kind: "computer",
          does: "Writes the build output to the artifact folder.",
          errors: { DiskFull: "build-failed" },
        }),
      ],
      catch: { BuildTimeout: "build-failed" },
      next: "built",
    },
    // "rolled-back": { role: "exit", steps: [], end: "rolled back" }, // removed in 2.0
    built: {
      role: "exit",
      steps: [step({ id: "mark-built", kind: "computer", does: "Marks the build as done." })],
      end: "built",
    },
    "build-failed": {
      role: "exit",
      steps: [step({ id: "mark-failed", kind: "computer", does: "Marks the build as failed." })],
      end: "failed",
    },
  },
});
FIX_EOF

fixture_write src/jobs/publish.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const publishJob = defineJob({
  id: "publish",
  start: "pick-channel",
  states: {
    "pick-channel": {
      role: "start",
      steps: [step({ id: "read-channel", kind: "model", does: "Reads the release channel from the notes." })],
      on: {
        value: "channel",
        to: {
          stable: "upload",
          nightly: "published",
        },
      },
    },
    upload: {
      steps: [
        step({ id: "sign-bundle", kind: "computer", does: "Signs the bundle with the release key." }),
        step({
          id: "push-bundle",
          kind: "computer",
          does: "Uploads the signed bundle to the package store.",
          errors: {
            NetworkDown: "upload",
            QuotaExceeded: "upload-failed",
          },
        }),
      ],
      catch: { SignatureInvalid: "upload-failed" },
      next: "published",
    },
    published: {
      role: "exit",
      steps: [step({ id: "run-cleanup", kind: "job", runs: "cleanup", does: "Runs the cleanup job." })],
      end: "published",
    },
    "upload-failed": {
      role: "exit",
      steps: [step({ id: "mark-upload-failed", kind: "computer", does: "Marks the release as not published." })],
      end: "not published",
    },
  },
});
FIX_EOF

fixture_write src/jobs/cleanup.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const cleanupJob = defineJob({
  id: "cleanup",
  start: "sweep",
  states: {
    sweep: {
      role: "start",
      steps: [
        step({
          id: "remove-temp",
          kind: "computer",
          does: "Removes the temp folders of finished builds.",
          errors: { LockHeld: "sweep" },
        }),
      ],
      end: "swept",
    },
    // TODO: route LockHeld to stale-cache once the lock check lands.
    "stale-cache": {
      role: "exit",
      steps: [step({ id: "report-stale", kind: "model", does: "Writes a note on the stale cache for the on-call person." })],
      end: "stale cache reported",
    },
  },
});
FIX_EOF

fixture_write src/jobs/index.ts <<'FIX_EOF'
import { buildJob } from "./build";
import { cleanupJob } from "./cleanup";
import { publishJob } from "./publish";

export const jobs = [publishJob, buildJob, cleanupJob];
FIX_EOF

fixture_commit "add the jobs"
