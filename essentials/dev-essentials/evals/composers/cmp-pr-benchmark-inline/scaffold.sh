#!/usr/bin/env bash
set -euo pipefail

# The branch keeps the parsed settings in a cache file. The timings are only in the request, not in the repository.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write README.md <<'FIX_EOF'
# notes tool

A command line tool that lists and shows text notes.

Run the tests with `node --test`.
FIX_EOF
fixture_write .github/pull_request_template.md <<'FIX_EOF'
## Summary

<!-- What changes, and why. -->

## How it was tested

<!-- Tests, measurements, and manual steps. -->

## Risks
FIX_EOF
fixture_write package.json <<'FIX_EOF'
{ "name": "notes-tool", "version": "1.4.0", "type": "module", "bin": { "notes": "src/main.js" } }
FIX_EOF
fixture_write src/settings.js <<'FIX_EOF'
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";

/** Merges all settings files of the folder, in the order of their names. */
export function loadSettings(folder) {
  const names = readdirSync(folder).filter((name) => name.endsWith(".json")).sort();
  return Object.assign({}, ...names.map((name) => JSON.parse(readFileSync(join(folder, name), "utf8"))));
}
FIX_EOF
fixture_commit "add the notes tool"

git checkout -q -b user/tasks/83-settings-cache
fixture_write src/settings.js <<'FIX_EOF'
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";

/** Merges all settings files of the folder, in the order of their names. The result stays in `.cache` until a file changes. */
export function loadSettings(folder) {
  const names = readdirSync(folder).filter((name) => name.endsWith(".json")).sort();
  const stamp = names.map((name) => `${name}:${statSync(join(folder, name)).mtimeMs}`).join("|");
  const cache = join(folder, ".cache");
  if (existsSync(cache)) {
    const saved = JSON.parse(readFileSync(cache, "utf8"));
    if (saved.stamp === stamp) return saved.settings;
  }
  const settings = Object.assign({}, ...names.map((name) => JSON.parse(readFileSync(join(folder, name), "utf8"))));
  writeFileSync(cache, JSON.stringify({ stamp, settings }));
  return settings;
}
FIX_EOF
fixture_commit "keep the merged settings in a cache file"
