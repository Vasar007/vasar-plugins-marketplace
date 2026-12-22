# Stage 4: Test Coverage

Make sure that each test case of `test-plan.md` exists and passes, and close important gaps in the tests of the changed code. `spec.md` and `requirements.md` are in the same artifacts folder.

Change only test files. Apart from the short fault below, never change implementation code, the test framework, its configuration, or shared test utilities. Test only code that this task changed. Use the mocks, fixtures, and test patterns that the code already has.

- `<last-test-run>` is the baseline. Without it, run the full test command.
- A missing or skipped test of the plan is a gap, also a regression update of its section 3.
- Find untested branches and functions with the coverage command of the Project Context. Run it again after the last edit, and report that result. Without a command, read the changed code.
- A new test must be able to fail. The code exists already, so a new test can pass at once. Then put a short fault into the code under test, keep the expected value, see the test fail, and restore the file exactly. If the test still passes with the fault, write it again.
- Fix a wrong test in at most 3 attempts. If the code under test is wrong, do not touch the code. Skip the test with the skip marker of its framework, for example `[Ignore("Blocked by implementation bug: <description>")]`, and report it.

At the end, run the full test command. In the `per-step` mode, make one commit with all test files.

End with this reply:

```markdown
## Test Coverage Report

### Audit Results
- test-plan.md cases: X total, Y already implemented, Z added by this stage

### Coverage Gaps Found
- <file:line> — <uncovered path> — added test / skipped (reason)

### Implementation Bugs Found (escalation needed)
- <file:line> — <description> — <name of the skipped test>

### Final Coverage
- Coverage workflow used: <command or "manual audit">
- New files: X% line coverage, or "manual audit completed"
- Modified files: Y% line coverage, or "manual audit completed"
- <the verbatim result lines of the last full test run>
```
