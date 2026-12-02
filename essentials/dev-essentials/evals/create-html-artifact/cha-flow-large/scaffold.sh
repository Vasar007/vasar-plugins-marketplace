#!/usr/bin/env bash
set -euo pipefail

# A small billing service with 8 jobs in src/jobs. Each job declares its state machine as data. In sum the jobs have
# 40 states, 32 error routes on steps, and 8 catch routes on states. No route reaches the state legacy-review of the
# job reconcile. src/pipeline.ts chains five jobs, src/schedule.ts starts three jobs, and src/api/server.ts starts the
# pipeline. The tables of this file come from one generator, so each job has the same shape of declaration.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init

fixture_write README.md <<'FIX_EOF'
# billing service

Takes in order batches, checks them, adds the customer data, sends the invoices, and tells the customers. Night jobs
archive the closed periods, export the orders, and reconcile the payments. Each job is a state machine in `src/jobs/`.
FIX_EOF

fixture_write src/jobs/lib.ts <<'FIX_EOF'
// A small state machine library. A job declares its states as data.
export type StepKind = "computer" | "model";

export interface Step {
  id: string;
  kind: StepKind;
  does: string;
  // Each error that the step can throw, and the state that the job moves to.
  errors?: Record<string, string>;
}

export interface State {
  role?: "start" | "exit";
  steps: Step[];
  // The state after the last step, when no error happened.
  next?: string;
  // An error that a step of the state throws and that no route of the step names.
  catch?: Record<string, string>;
  // The value that the job returns when it ends in this state.
  end?: string;
}

export interface Job {
  id: string;
  start: string;
  states: Record<string, State>;
}

export function defineJob(job: Job): Job {
  return job;
}

export function step(s: Step): Step {
  return s;
}
FIX_EOF

fixture_write src/jobs/ingest.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const ingestJob = defineJob({
  id: "ingest",
  start: "receive-batch",
  states: {
    "receive-batch": {
      role: "start",
      steps: [
        step({ id: "read-batch", kind: "computer", does: "Reads the next batch from the inbox.", errors: { BatchEmpty: "ingest-failed", SourceOffline: "receive-batch" } }),
      ],
      next: "parse-rows",
    },
    "parse-rows": {
      steps: [
        step({ id: "split-rows", kind: "computer", does: "Splits the batch into rows.", errors: { RowMalformed: "ingest-failed" } }),
      ],
      catch: { ParseTimeout: "ingest-failed" },
      next: "store-rows",
    },
    "store-rows": {
      steps: [
        step({ id: "write-rows", kind: "computer", does: "Writes the rows to the staging table.", errors: { DbLocked: "store-rows" } }),
      ],
      next: "ingest-done",
    },
    "ingest-done": {
      role: "exit",
      steps: [
        step({ id: "mark-ingested", kind: "computer", does: "Marks the batch as ingested." }),
      ],
      end: "ingested",
    },
    "ingest-failed": {
      role: "exit",
      steps: [
        step({ id: "mark-rejected", kind: "computer", does: "Marks the batch as rejected." }),
      ],
      end: "rejected",
    },
  },
});
FIX_EOF

fixture_write src/jobs/validate.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const validateJob = defineJob({
  id: "validate",
  start: "check-schema",
  states: {
    "check-schema": {
      role: "start",
      steps: [
        step({ id: "load-schema", kind: "computer", does: "Loads the schema of the batch type.", errors: { SchemaMissing: "validate-error" } }),
        step({ id: "match-schema", kind: "computer", does: "Matches each row against the schema.", errors: { FieldUnknown: "quarantine" } }),
      ],
      next: "check-limits",
    },
    "check-limits": {
      steps: [
        step({ id: "compare-limits", kind: "computer", does: "Compares the amounts with the limits of the customer.", errors: { LimitExceeded: "quarantine", LimitsUnread: "validate-error" } }),
      ],
      catch: { RuleTimeout: "validate-error" },
      next: "validate-ok",
    },
    "validate-ok": {
      role: "exit",
      steps: [
        step({ id: "mark-valid", kind: "computer", does: "Marks the batch as valid." }),
      ],
      end: "valid",
    },
    "validate-error": {
      role: "exit",
      steps: [
        step({ id: "mark-invalid", kind: "computer", does: "Marks the batch as invalid." }),
      ],
      end: "invalid",
    },
    quarantine: {
      role: "exit",
      steps: [
        step({ id: "move-to-quarantine", kind: "computer", does: "Moves the batch to the quarantine folder." }),
      ],
      end: "quarantined",
    },
  },
});
FIX_EOF

fixture_write src/jobs/enrich.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const enrichJob = defineJob({
  id: "enrich",
  start: "lookup-customer",
  states: {
    "lookup-customer": {
      role: "start",
      steps: [
        step({ id: "query-crm", kind: "computer", does: "Reads the customer record from the CRM.", errors: { CustomerUnknown: "enrich-partial", CrmDown: "enrich-failed" } }),
      ],
      next: "add-prices",
    },
    "add-prices": {
      steps: [
        step({ id: "fetch-prices", kind: "computer", does: "Reads the price of each product.", errors: { PriceMissing: "enrich-partial", CurrencyUnknown: "enrich-failed" } }),
      ],
      catch: { PriceTimeout: "enrich-failed" },
      next: "enrich-done",
    },
    "enrich-done": {
      role: "exit",
      steps: [
        step({ id: "mark-enriched", kind: "computer", does: "Marks the batch as enriched." }),
      ],
      end: "enriched",
    },
    "enrich-partial": {
      role: "exit",
      steps: [
        step({ id: "flag-partial", kind: "model", does: "Writes a note on the missing data for the account manager." }),
      ],
      end: "partly enriched",
    },
    "enrich-failed": {
      role: "exit",
      steps: [
        step({ id: "mark-enrich-failed", kind: "computer", does: "Marks the batch as not enriched." }),
      ],
      end: "not enriched",
    },
  },
});
FIX_EOF

fixture_write src/jobs/invoice.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const invoiceJob = defineJob({
  id: "invoice",
  start: "draft-invoice",
  states: {
    "draft-invoice": {
      role: "start",
      steps: [
        step({ id: "compute-totals", kind: "computer", does: "Computes the totals and the tax.", errors: { TotalNegative: "invoice-held" } }),
      ],
      next: "sign-invoice",
    },
    "sign-invoice": {
      steps: [
        step({ id: "apply-signature", kind: "computer", does: "Signs the invoice with the company key.", errors: { KeyExpired: "invoice-held" } }),
      ],
      next: "send-invoice",
    },
    "send-invoice": {
      steps: [
        step({ id: "email-invoice", kind: "computer", does: "Sends the invoice to the customer.", errors: { MailboxFull: "send-invoice", AddressInvalid: "invoice-held" } }),
      ],
      catch: { SmtpTimeout: "invoice-held" },
      next: "invoice-sent",
    },
    "invoice-sent": {
      role: "exit",
      steps: [
        step({ id: "mark-sent", kind: "computer", does: "Marks the invoice as sent." }),
      ],
      end: "sent",
    },
    "invoice-held": {
      role: "exit",
      steps: [
        step({ id: "mark-held", kind: "computer", does: "Marks the invoice as held for a person." }),
      ],
      end: "held",
    },
  },
});
FIX_EOF

fixture_write src/jobs/notify.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const notifyJob = defineJob({
  id: "notify",
  start: "pick-channel",
  states: {
    "pick-channel": {
      role: "start",
      steps: [
        step({ id: "read-prefs", kind: "computer", does: "Reads the contact preferences of the customer.", errors: { PrefsMissing: "notify-dropped" } }),
      ],
      next: "deliver",
    },
    deliver: {
      steps: [
        step({ id: "push-message", kind: "computer", does: "Sends the message on the chosen channel.", errors: { RateLimited: "notify-wait", ChannelClosed: "notify-dropped" } }),
      ],
      catch: { GatewayTimeout: "notify-wait" },
      next: "notify-done",
    },
    "notify-wait": {
      steps: [
        step({ id: "wait-window", kind: "computer", does: "Waits for the next send window.", errors: { WindowMissed: "notify-dropped" } }),
      ],
      next: "deliver",
    },
    "notify-done": {
      role: "exit",
      steps: [
        step({ id: "mark-delivered", kind: "computer", does: "Marks the message as delivered." }),
      ],
      end: "delivered",
    },
    "notify-dropped": {
      role: "exit",
      steps: [
        step({ id: "mark-dropped", kind: "computer", does: "Marks the message as dropped." }),
      ],
      end: "dropped",
    },
  },
});
FIX_EOF

fixture_write src/jobs/archive.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const archiveJob = defineJob({
  id: "archive",
  start: "collect-files",
  states: {
    "collect-files": {
      role: "start",
      steps: [
        step({ id: "list-files", kind: "computer", does: "Lists the files of the closed period.", errors: { FolderGone: "archive-failed" } }),
      ],
      next: "compress",
    },
    compress: {
      steps: [
        step({ id: "zip-files", kind: "computer", does: "Packs the files into one archive.", errors: { ZipTooLarge: "archive-failed" } }),
      ],
      catch: { CompressTimeout: "archive-failed" },
      next: "upload-archive",
    },
    "upload-archive": {
      steps: [
        step({ id: "put-object", kind: "computer", does: "Uploads the archive to the cold store.", errors: { BucketDenied: "archive-failed", UploadReset: "upload-archive" } }),
      ],
      next: "archived",
    },
    archived: {
      role: "exit",
      steps: [
        step({ id: "mark-archived", kind: "computer", does: "Marks the period as archived." }),
      ],
      end: "archived",
    },
    "archive-failed": {
      role: "exit",
      steps: [
        step({ id: "mark-archive-failed", kind: "computer", does: "Marks the period as not archived." }),
      ],
      end: "not archived",
    },
  },
});
FIX_EOF

fixture_write src/jobs/export.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const exportJob = defineJob({
  id: "export",
  start: "query-orders",
  states: {
    "query-orders": {
      role: "start",
      steps: [
        step({ id: "run-query", kind: "computer", does: "Reads the orders of the day.", errors: { NoOrders: "export-empty", QueryTimeout: "export-failed" } }),
      ],
      next: "write-csv",
    },
    "write-csv": {
      steps: [
        step({ id: "format-rows", kind: "computer", does: "Writes the orders as CSV rows.", errors: { EncodingError: "export-failed", DiskQuota: "export-failed" } }),
      ],
      catch: { WriterCrashed: "export-failed" },
      next: "export-done",
    },
    "export-done": {
      role: "exit",
      steps: [
        step({ id: "mark-exported", kind: "computer", does: "Marks the export as done." }),
      ],
      end: "exported",
    },
    "export-empty": {
      role: "exit",
      steps: [
        step({ id: "mark-empty", kind: "computer", does: "Marks the day as empty." }),
      ],
      end: "empty",
    },
    "export-failed": {
      role: "exit",
      steps: [
        step({ id: "mark-export-failed", kind: "computer", does: "Marks the export as failed." }),
      ],
      end: "not exported",
    },
  },
});
FIX_EOF

fixture_write src/jobs/reconcile.ts <<'FIX_EOF'
import { defineJob, step } from "./lib";

export const reconcileJob = defineJob({
  id: "reconcile",
  start: "match-payments",
  states: {
    "match-payments": {
      role: "start",
      steps: [
        step({ id: "pair-payments", kind: "computer", does: "Pairs each payment with its invoice.", errors: { PaymentOrphan: "mismatch", LedgerDown: "match-payments" } }),
      ],
      next: "settle",
    },
    settle: {
      steps: [
        step({ id: "post-entries", kind: "computer", does: "Posts the ledger entries.", errors: { EntryRejected: "mismatch", PeriodClosed: "mismatch" } }),
      ],
      catch: { SettleTimeout: "mismatch" },
      next: "reconciled",
    },
    reconciled: {
      role: "exit",
      steps: [
        step({ id: "mark-reconciled", kind: "computer", does: "Marks the period as reconciled." }),
      ],
      end: "reconciled",
    },
    mismatch: {
      role: "exit",
      steps: [
        step({ id: "open-case", kind: "model", does: "Writes a case for the finance team with the unpaired payments." }),
      ],
      end: "mismatch",
    },
    "legacy-review": {
      role: "exit",
      steps: [
        step({ id: "send-to-legacy", kind: "computer", does: "Sends the period to the old review tool." }),
      ],
      end: "sent to legacy review",
    },
  },
});
FIX_EOF

fixture_write src/jobs/index.ts <<'FIX_EOF'
import { archiveJob } from "./archive";
import { enrichJob } from "./enrich";
import { exportJob } from "./export";
import { ingestJob } from "./ingest";
import { invoiceJob } from "./invoice";
import { notifyJob } from "./notify";
import { reconcileJob } from "./reconcile";
import { validateJob } from "./validate";

export const jobs = [ingestJob, validateJob, enrichJob, invoiceJob, notifyJob, archiveJob, exportJob, reconcileJob];
FIX_EOF

fixture_write src/pipeline.ts <<'FIX_EOF'
import { runJob } from "./runner";

// The order pipeline. Each job starts when the job before it ends in the listed value.
export const orderPipeline = [
  { job: "ingest", startsWhen: null },
  { job: "validate", startsWhen: { job: "ingest", end: "ingested" } },
  { job: "enrich", startsWhen: { job: "validate", end: "valid" } },
  { job: "invoice", startsWhen: { job: "enrich", end: "enriched" } },
  { job: "notify", startsWhen: { job: "invoice", end: "sent" } },
];

export async function runPipeline(batchId: string): Promise<void> {
  for (const stage of orderPipeline) {
    const end = await runJob(stage.job, batchId);
    const next = orderPipeline.find((s) => s.startsWhen?.job === stage.job);
    if (!next || next.startsWhen?.end !== end) return;
  }
}
FIX_EOF

fixture_write src/runner.ts <<'FIX_EOF'
import { jobs } from "./jobs";

// Runs one job from its start state to an exit state, and returns the end value.
export async function runJob(name: string, input: string): Promise<string> {
  const job = jobs.find((j) => j.id === name);
  if (!job) throw new Error(`unknown job ${name}`);
  // The step bodies live in src/steps. This file only walks the declared routes.
  return job.states[job.start].end ?? "";
}
FIX_EOF

fixture_write src/schedule.ts <<'FIX_EOF'
import { runJob } from "./runner";

// The night jobs. Each one runs on its own, at the listed hour.
export const nightJobs = [
  { job: "archive", hour: 1 },
  { job: "export", hour: 2 },
  { job: "reconcile", hour: 3 },
];

export async function runNight(hour: number): Promise<void> {
  for (const entry of nightJobs.filter((e) => e.hour === hour)) await runJob(entry.job, "night");
}
FIX_EOF

fixture_write src/api/server.ts <<'FIX_EOF'
import { runPipeline } from "../pipeline";

// POST /batches starts the order pipeline for a new batch. GET /health answers ok.
export async function handle(method: string, path: string, body: string): Promise<string> {
  if (method === "POST" && path === "/batches") {
    await runPipeline(body);
    return "accepted";
  }
  if (method === "GET" && path === "/health") return "ok";
  return "not found";
}
FIX_EOF

fixture_commit "add the billing service"
