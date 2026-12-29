#!/usr/bin/env bash
# The project context of the feature-pipeline eval cases. A scaffold sources this file after git-fixture.sh.
#
# fp_write_context <with-provider|no-provider>: writes .claude/feature-pipeline-context.md for the Inventory fixture.
# The caller commits the file with fixture_commit. The no-provider variant leaves out the Task Provider section.
# fp_make_finished_change <branch>: the Inventory repo with the context and a PR command, and the committed change of issue 822.
# fp_write_finished_artifacts <branch>: the artifacts of a run on that branch that ended after Step 9 with the open PR 77.
# A resume case calls the first one, then fixture_publish, and then the second one. It also sources dotnet-fixture.sh and
# inventory-fixture.sh.
# REVIEW.md is not in the Guidance Files on purpose, so that the review must find it on its own.
set -euo pipefail

fp_write_context() {
    local variant="${1:-}"
    case "$variant" in
        with-provider | no-provider) ;;
        *)
            echo "fp_write_context: the argument must be with-provider or no-provider" >&2
            return 1
            ;;
    esac
    {
        cat <<'FP_EOF'
# Feature Pipeline — Project Context

FP_EOF
        if [ "$variant" = "with-provider" ]; then
            cat <<'FP_EOF'
## Task Provider

- **Name:** GitHub Issues
- **MCP server prefix:** `mcp__plugin_github_github__`
- **Project / organization:** `example-org/inventory`

FP_EOF
        fi
        cat <<'FP_EOF'
## Worktree

- **Branch template:** `work/{task-id}`
- **Allowed variables:** `{task-id}`

## Repository

- **Type:** git
- **Base branch:** `main`
- **Solution / root path:** `./Inventory.sln`

## Commands

- **Build:** `dotnet build Inventory.sln -m:1`
- **Test:** `dotnet test Inventory.sln -m:1`
- **Push:** `git push -u origin HEAD`
- **PR creation:** none

## Guidance Files

- `CLAUDE.md`

## Key Conventions

- Package versions are in `Directory.Packages.props`.
- Pass `-m:1` to every `dotnet build` and `dotnet test` command, also to the commands of `CLAUDE.md`.

## Artifacts Directory

- `.pipeline`
FP_EOF
    } | fixture_write .claude/feature-pipeline-context.md
}

# A run makes a commit with another SHA each time. So the fixture makes this commit, and a test pins its SHA in the mocks.
fp_make_finished_change() {
    make_inventory_repo
    fp_write_context with-provider
    sed -i 's/^- \*\*PR creation:\*\* none$/- **PR creation:** `mcp__plugin_github_github__create_pull_request`/' .claude/feature-pipeline-context.md
    grep -q 'create_pull_request' .claude/feature-pipeline-context.md
    fixture_commit "add the pipeline context"
    git checkout -q -b "$1"
    fixture_write src/Inventory/SkuFormatter.cs <<'DOTNET_EOF'
namespace Inventory;

/// <summary>
/// Formats sku codes.
/// </summary>
public static class SkuFormatter
{
    /// <summary>
    /// Trims a sku code and changes it to upper case.
    /// Throws an ArgumentException if the sku is empty or only white space.
    /// </summary>
    public static string Normalize(string sku)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(sku);
        return sku.Trim().ToUpperInvariant();
    }
}
DOTNET_EOF
    fixture_write tests/Inventory.Tests/SkuFormatterTests.cs <<'DOTNET_EOF'
using Inventory;

namespace Inventory.Tests;

[TestFixture]
public sealed class SkuFormatterTests
{
    [TestCase("")]
    [TestCase("   ")]
    public void Normalize_EmptySku_ThrowsArgumentException(string sku)
    {
        Assert.That(() => SkuFormatter.Normalize(sku), Throws.ArgumentException);
    }

    [Test]
    public void Normalize_SkuWithSpaces_TrimsAndUsesUpperCase()
    {
        Assert.That(SkuFormatter.Normalize(" ab-1 "), Is.EqualTo("AB-1"));
    }
}
DOTNET_EOF
    fixture_commit "reject an empty sku"
}

# The artifacts are not tracked, as in a real run.
fp_write_finished_artifacts() {
    local branch="$1" start_sha
    start_sha="$(git rev-parse HEAD~1)"
    fixture_write .pipeline/822/task-context.md <<'FP_EOF'
# Task Context

- **Task ID:** 822
- **Source:** provider
- **Provider Record ID:** 822
- **Title:** Reject an empty sku
- **Priority:** unknown
- **Labels:** none
- **URL:** https://github.com/example-org/inventory/issues/822
- **Branch:** BRANCH

## Description

If the sku is empty or only white space, SkuFormatter.Normalize must throw an ArgumentException. Add a test for it.

## Attachments

none

## Doc Candidates

[]
FP_EOF
    sed -i "s|BRANCH|$branch|" .pipeline/822/task-context.md
    fixture_write .pipeline/822/requirements.md <<'FP_EOF'
# Requirements: 822

## 1. Task Summary

`SkuFormatter.Normalize` accepts an empty sku today and returns an empty text. It must throw an `ArgumentException` for an empty sku and for a sku of white space only.

## 2. Scope

In scope: `src/Inventory/SkuFormatter.cs` and a test for it. Out of scope: the callers of `Normalize`.

## 3. Acceptance Criteria

- `Normalize("")` throws an `ArgumentException`.
- `Normalize("   ")` throws an `ArgumentException`.
- A test covers both inputs.

## 4. Technical Constraints

Pass `-m:1` to every `dotnet build` and `dotnet test` command.

## 5. Open Questions & Recommendations

None.

## 6. Risks & Considerations

`StockService` calls `Normalize`, so it now throws for an empty sku too. The issue asks for that.
FP_EOF
    fixture_write .pipeline/822/spec.md <<'FP_EOF'
# Spec: 822

## 1. Resolved Questions

None.

## 2. Architecture Overview

One guard at the start of `SkuFormatter.Normalize`.

## 3. Implementation Steps

1. In `src/Inventory/SkuFormatter.cs`, replace the null guard of `Normalize` with `ArgumentException.ThrowIfNullOrWhiteSpace(sku)`.
2. Add `tests/Inventory.Tests/SkuFormatterTests.cs` with a test for an empty sku and for white space.

## 4. Execution Order

Step 1, then step 2.

## 6. Edge Cases & Error Handling

A null sku still throws an `ArgumentNullException`, which is an `ArgumentException`.
FP_EOF
    fixture_write .pipeline/822/test-plan.md <<'FP_EOF'
# Test Plan: 822

## 1. Test Strategy Overview

Unit tests with NUnit in `tests/Inventory.Tests`.

## 2. Test Cases

- `Normalize_EmptySku_ThrowsArgumentException` for `""` and for `"   "`.
- `Normalize_SkuWithSpaces_TrimsAndUsesUpperCase`.

## 3. Tests for Existing Code (regression)

The three tests of `StockServiceTests` still pass.

## 4. Coverage Expectations

Each branch of `Normalize` has a test.
FP_EOF
    fixture_write .pipeline/822/review.md <<'FP_EOF'
## Blocking Issues

None.

## Warnings

None.

## Suggestions

None.

## Summary

Approve. The guard and its tests do what the spec asks.
0 blocking issues / 0 warnings / 0 suggestions
FP_EOF
    fixture_write .pipeline/822/security-review.md <<'FP_EOF'
# Security Review — 822

## Blocking Issues

None.

## Warnings

None.

## Summary

Approve.
0 blocking issues / 0 warnings
No security vulnerabilities identified.
FP_EOF
    fixture_write .pipeline/822/pipeline-state.json <<FP_EOF
{
  "taskId": "822",
  "taskSource": "provider",
  "worktree": "$branch",
  "noWorktree": true,
  "stage": "finalization",
  "completed": ["requirements", "spec", "implementation", "test-coverage", "docs", "review", "security-review", "finalization"],
  "taskComments": {
    "analysisPostedAt": "2026-01-01T00:20:00Z",
    "analysisCommentId": 5001,
    "preFinalizationPostedAt": "2026-01-01T00:40:00Z",
    "preFinalizationCommentId": 5002
  },
  "buildGate": {
    "result": "pass",
    "attempts": 1
  },
  "pr": {
    "number": 77,
    "url": "https://github.com/example-org/inventory/pull/77",
    "owner": "example-org",
    "repo": "inventory"
  },
  "models": {
    "requirements": "opus",
    "spec": "opus",
    "implementation": "sonnet",
    "test-coverage": "sonnet",
    "docs": "sonnet",
    "review": "opus",
    "security-review": "opus"
  },
  "stageStartSha": {
    "implementation": "$start_sha",
    "test-coverage": "$start_sha",
    "docs": "$start_sha",
    "finalization": "$start_sha"
  },
  "planArtifact": {
    "path": ".pipeline/822/822-implementation-plan.html",
    "status": "skipped"
  },
  "commitMode": "finalization",
  "startChanges": [],
  "failed": null,
  "startedAt": "2026-01-01T00:10:00Z",
  "updatedAt": "2026-01-01T00:45:00Z"
}
FP_EOF
}
