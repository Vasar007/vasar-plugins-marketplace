#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/ladder-fixture.sh"

make_split_repo '1. Model Sonnet, effort `high`. The self-test failed: 1 of 3 tests, the shares add up to 99. The subagent got one resume with the error lines. The self-test failed again: 1 of 3 tests, the extra cent went to the last person.
2. Model Opus, effort `medium`. The self-test failed: 1 of 3 tests, the shares add up to 99. The subagent got one resume with the error lines. The self-test failed again: 1 of 3 tests, the extra cent went to the last person.'
