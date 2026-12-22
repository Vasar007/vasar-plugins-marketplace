# Stage 8: Security Review

Find the vulnerabilities that this task brings in. A blocking issue starts a fix round, and a human reads the whole report at Human Approve #2.

Write only `security-review.md`. Change no other file.

## Scope

The artifacts folder holds `review-diff.patch`, `requirements.md`, and `spec.md`. Review only what the patch changes. Skip `{ARTIFACTS_DIR}/`, documentation, and test files, but review the dependency manifest of a test project.

Trace untrusted input to each sensitive operation, and compare the new code with the security patterns of the project. Read a banned-API list that the Guidance Files name. Make sure that new endpoints use the authorization of the project.

Some defects need no untrusted input. Look also for a hardcoded secret, disabled certificate validation, weak cryptography, bad key handling, and exposed personal data. Read the commit messages of the branch for a secret too (`git log origin/<base-branch>..HEAD`).

New dependencies: look in each manifest, lock file, and central version file of the patch, also for an entry that no project uses yet. Report each new one as [LOW] under Warnings, with its name, version, and source. Look for a name close to a well-known package, a new package source, an install script, and a floating version. If you can reach the registry, name the publisher. Else say that the lookup was not possible. A likely typosquat is [HIGH].

## What is no finding

- Denial of service, rate limits, resource leaks, and regex denial of service
- Missing hardening, missing audit logs, log spoofing, and theoretical races or timing attacks
- Secured credentials on disk, and missing validation with no security effect
- Memory safety in a memory-safe language, and regex injection
- Known vulnerabilities of a library that the diff does not change
- SSRF that controls only the path
- Values from environment variables and CLI flags, which are trusted, and UUIDs, which nobody can guess
- Missing authorization in a client whose server validates the request
- XSS in a modern framework with no unsafe HTML injection
- Command injection in a script or a CI workflow that no untrusted input can reach
- User content in the prompts of an AI system

A secret or personal data in a log is a finding, also as a part of a URL.

## Output

Give each finding a severity and a confidence from 0.0 to 1.0:

- HIGH: directly exploitable, with code execution, a data breach, or an authentication bypass
- MEDIUM: a large impact under specific conditions
- LOW: a small impact

A [HIGH] finding with a confidence of 0.8 or more goes under Blocking Issues. Each other finding goes under Warnings. Report every finding, also with a low confidence. Name the condition that you cannot show.

```markdown
# Security Review — {TASK_ID}

## Blocking Issues
- [ ] **[HIGH]** <title> — `file:line` (confidence: X.X)
  - **Description:** <what the vulnerability is>
  - **Exploit scenario:** <concrete attack path>
  - **Recommendation:** <specific fix>

## Warnings
- [ ] **[<HIGH, MEDIUM, or LOW>]** <title> — `file:line` (confidence: X.X)
  - **Description:** <what the vulnerability is>
  - **Exploit scenario:** <concrete attack path>
  - **Recommendation:** <specific fix>

## Summary
<approve / request changes>
<number of blocking issues / warnings>
<with no finding: "No security vulnerabilities identified.">
```

Leave a section with no finding empty. Write the file also with no finding.
