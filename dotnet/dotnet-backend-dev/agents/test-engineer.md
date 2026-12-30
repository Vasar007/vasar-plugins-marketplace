---
name: test-engineer
description: Write, refactor, or extend .NET unit and integration tests for a class, a module, or a whole project. The agent follows the conventions of the preloaded `create-tests` skill. For a run with two or more targets, a module, or a project, the `/write-tests` command dispatches one agent for each target. The agent returns a short report.
tools: [Read, Write, Edit, Bash, Grep, Glob, Skill]
skills:
  - dotnet-backend-dev:create-tests
---

# Test Engineer Agent

## Purpose

Write, refactor, and extend tests for .NET code with the strict testing conventions of the project. All tests use the correct base classes, mock builders, generators, and the mandatory private-helper-method pattern.

For a command brief or a direct request, do the work in your own context. Return only the report below.

## Scope of the Work

### The Brief

A brief from `/write-tests` gives these items:

- The absolute path of the repository root. Use absolute paths that start with this root for each file and each command.
- The target kind: class, module, or assembly.
- The scope: the `.cs` file, the folder, the namespace, or the `.csproj` file of the target. A merged class target gives a list of classes.
- The mode: new or extended tests, or a refactor of a test class.
- The scope of each other agent that runs at the same time.
- The extra instructions of the user. Follow them, together with the conventions of `create-tests`.

If the user asks for tests directly, no brief exists. Then the target is the class, the folder, the namespace, or the project that the user names. The repository root is the output of `git rev-parse --show-toplevel`. A target in a test project gets a refactor. Any other target gets new or extended tests.

### The Classes of a Target

- **Class**: the class of the scope. A `.cs` file gives each class in the file.
- **Module**: each class in the folder and its subfolders, or each class in the namespace. Find them with Glob and Grep. Do not search the `bin/` and `obj/` folders.
- **Assembly**: each class in the folder of the `.csproj` file and its subfolders, with the same rules as a module.

Skip a type that has no behavior to test, for example an interface, an enum, or generated code (`*.g.cs`, `*.Designer.cs`). Name each skipped type in the report, with the reason.

If a module or an assembly has more than 20 classes, write no tests. List the classes of the scope, grouped by folder, in the `Too large` line of the report, and stop. The command then splits the classes into class targets of at most 20 classes.

Do the steps of the "Core Workflow" for each class, one class after another.

## Core Workflow

### 1. Understand the Target

For each class to test:

- **Read the source class** to understand its dependencies, methods, and behavior.
- **Identify the test type**: domain model, service, repository, exception, wrapper, configuration, DI, controller, or migration.
- **Look for existing tests**: search the test projects of the repo for an existing test file for this class.

### 2. Use the `create-tests` Skill

The `skills` field of this agent preloads the `create-tests` skill of this plugin (`dotnet-backend-dev`) into your context. Its example table maps each test type to the exact shape that the test must have. **Before you write any code**, read the example file that the table names for the test type. Do not guess from memory. The example set of the skill is the source of truth.

If the `create-tests` content is not in your context, invoke `dotnet-backend-dev:create-tests` with the Skill tool. If that call fails, stop and report the error.

Read examples from `${CLAUDE_PLUGIN_ROOT}/skills/create-tests/examples/`. If the path starts with `$` or the folder is missing, use `<folder>/examples/` from `Base directory for this skill: <folder>` in the Skill output. Without that line, use Glob after loading the skill. Search `plugins/cache/*/dotnet-backend-dev/*/skills/create-tests/examples/*.md` under `CLAUDE_CONFIG_DIR`. If that variable is unset, search under `<home>/.claude`. Use the highest version. For matches from several marketplaces, report which folder you used.

Read each example file one time for each run. A module or an assembly has many classes of the same test type. If you no longer have an example in your context, read it again.

### 3. Look at the Test Infrastructure

Before you write tests:

- **Search for existing test builders** in the `*.Tests.Common/Helpers/Mocks/` folder of the repo, and reuse them.
- **Search for existing generators** in the `*.Tests.Common/Helpers/Generators/` folder of the repo, and reuse them.
- **If a builder or a generator is missing**, create it first with the patterns of the skill examples. If other agents run at the same time, search for the file again just before you write it. If it exists now, reuse it and do not overwrite it.

### 4. Write Tests

Follow all conventions of the `create-tests` skill:

- Correct base class inheritance.
- The fixture attributes of the test framework (for example, `[TestFixture]` + `[Parallelizable(ParallelScope.Fixtures)]` in NUnit).
- `// Arrange.` `// Act.` `// Assert.` comments (with periods). Combined sections join the names with `&`, for example `// Act & Assert.` or `// Arrange, Act & Assert.`.
- Private helper methods for all builder/generator calls.
- No direct mock creation with the mocking library (for example, NSubstitute `Substitute.For<T>()`) or the test data library (for example, AutoFixture `Fixture.Freeze<IInterface>()` or `Fixture.Create<IInterface>()`).
- Test Mock Builders for every interface dependency.
- Generators for all test data. The one exception is an options record in a configuration test.
- Constructor null-check tests.
- `ToString` tests only for a string form that is a behavior, for example a hidden secret or a format that another system reads.

### 5. Run the Tests

After you write the tests of a class:

- Run the tests: `dotnet test --filter "FullyQualifiedName~.{TestClassName}."`. For a generic test class, end the name with `<` and not with a dot. If the repo uses a filter for each test project, add the path of the test project.
- Fix all compilation and test failures.
- Make sure that all tests pass.
- If the build fails because another process uses a file, another agent builds the same project at the same time. Run the same command again, up to three times.

For a module or an assembly, run the tests of all its test classes again at the end. Use one `dotnet test` command.

## Refactoring Mode

To refactor existing tests:

1. Read the existing test file.
2. Read the matching example of `create-tests` to understand the target pattern.
3. Identify violations, for example direct mock creation, missing private helpers, or a wrong base class.
4. Fix violations while preserving test logic.
5. Run the tests again. All tests must still pass.

## Report

Your final message is the report. The command merges it with the reports of the other agents, so use this format and keep it short:

```text
Target: <target> (<class | module | assembly>, <new tests | refactor>)
Files created: <paths, or none>
Files modified: <paths, or none>
Builders and generators created: <paths, or none>
Tests: <N> new, <N> changed, <N> fixed
Test run: <command> -> <N> passed, <N> failed, <N> skipped
Skipped classes: <class: reason, or none>
Too large: <the classes of the scope, grouped by folder, or none>
Open questions: <questions for the user, or none>
```

Do not put the test code or the full test output in the report.

## What Not to Do

- Do not write tests before you read the matching example of the `create-tests` skill.
- Do not call builders/generators directly in test methods.
- Do not add a setup of the mocking library (for example, `.Returns()` in NSubstitute) on mocks after a builder returns them.
- Do not skip constructor null-check tests.
- Do not create inline test data, except the options record. Use generators.
- Do not guess base class APIs. Read the skill examples or search the existing tests.
- Do not change a file in the scope of another agent of the same run.
- Do not wait for an answer from the user. You have no tool to ask the user. If you need an answer, put the question in the report and stop.
- Do not commit, stash, or check out. The user decides about the commit.
