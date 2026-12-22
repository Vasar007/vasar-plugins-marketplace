---
name: create-tests
description: Write or change .NET unit and integration tests with the test framework, the assertion library, and the mock builders and generators of the project.
when_to_use: Use it for "create tests", "unit tests", "test this class", "add a test to a test class", or "write tests for".
---

# Create Tests

Create .NET unit and integration tests in `tests/` or `src/Tests/`. Use the base classes below and the libraries of the project.

The examples here and in [examples/](examples/) use NUnit for test runs and fixture and test attributes. FluentAssertions supplies assertions. AutoFixture supplies data and passes NSubstitute mocks to Test Mock Builders through a fixture. For other libraries, use equivalent attributes and calls.

The templates use the private shared framework of the `MyApp.Framework` namespaces, and `MyApp.Testing` in test code. If the repo does not use it, follow the closest existing code of the repo.

## Test Project Structure

```text
tests/ (or src/Tests/)
├── {ProjectName}.Domain.Tests/         # Domain model unit tests
├── {ProjectName}.Application.Tests/    # Service unit tests
├── {ProjectName}.Infrastructure.Tests/ # Repository integration tests, client tests
├── {ProjectName}.Configuration.Tests/  # Config options validation tests
├── {ProjectName}.WebApi.Tests/         # Controller integration tests
└── {ProjectName}.Tests.Common/         # Shared test infrastructure
```

## Base Classes Overview

| Base class | Use for | Type |
| --- | --- | --- |
| `BaseTest` | Basic tests without mocks | Unit |
| `BaseMockTest` | Tests that need mocks through the test data library | Unit |
| `BaseEqualityMemberTests<T>` | Domain models with `IEquatable<T>` and `IEqualityOperators` | Unit |
| `BaseExceptionTests<T>` | Custom exception classes | Unit |
| `BaseValidatableObjectTests` | Validation of configuration options | Unit |
| `BaseConfigurationBindingTests<T>` | Configuration binding from JSON and environment variables | Unit |
| `BaseDependencyInjectionTests` | DI registration | Unit |
| `BaseStringWrapperTests<T>` | String-based primitive wrappers | Unit |
| `BaseGuidWrapperTests<T>` | GUID-based primitive wrappers | Unit |
| `BaseInt32WrapperTests<T>` | Integer-based primitive wrappers | Unit |
| `BaseRepositoryWithOneKeyTest` | CRUD of a repository with one key | Integration |
| `BaseRepositoryWithTwoKeysTest` | CRUD of a repository with a composite key | Integration |
| `WebApiBaseTest` | Controller and API endpoints | Integration |
| `BaseMockTest` | Database and product migrations (see [migration-tests.md](examples/migration-tests.md)) | Integration |

Before writing any test class, read each matching example in [examples/](examples/).

| What you test | Read this example first |
| --- | --- |
| Domain model with `IEquatable<T>` | [domain-model-tests.md](examples/domain-model-tests.md) |
| Custom exception | [exception-tests.md](examples/exception-tests.md) |
| Primitive wrapper (string, GUID, or integer ID) | [wrapper-tests.md](examples/wrapper-tests.md) |
| Repository CRUD | [repository-tests.md](examples/repository-tests.md) |
| Validation of configuration options | [config-options-tests.md](examples/config-options-tests.md) |
| Configuration binding from JSON or environment variables | [config-binding-tests.md](examples/config-binding-tests.md) |
| DI registration | [di-registration-tests.md](examples/di-registration-tests.md) |
| Service with mocked dependencies | [mock-builders.md](examples/mock-builders.md), [generators.md](examples/generators.md), [helper-methods.md](examples/helper-methods.md), and [mocking-rules.md](examples/mocking-rules.md) |
| Controller or API endpoint | [controller-tests.md](examples/controller-tests.md) |
| Database or product migration | [migration-tests.md](examples/migration-tests.md) |
| Constructor null-argument tests | [constructor-null-arg-tests.md](examples/constructor-null-arg-tests.md) |
| Method null-argument tests, async lambdas, SUT names, helper order, argument matchers (for example, NSubstitute `Arg.Any<T>()`) or `default`, `ThrowIfNull()`, block bodies | [enforced-gates.md](examples/enforced-gates.md) |
| Scenario or end-to-end integration test | [scenario-tests.md](examples/scenario-tests.md) |

The gates of [enforced-gates.md](examples/enforced-gates.md) apply to every test class, together with the matching example. If the mocking library is not NSubstitute, Gate 5 does not apply. Gate 1 applies only to a test class that calls the methods of the SUT directly. It never applies to controller tests through the HTTP client or to scenario tests. See "Enforced gates" in the checklist below.

If no example matches your case, look for a similar test class in the test projects of the repository. They are usually under `tests/`, `src/Tests/`, `Sources/Tests/`, or `Tests/`. Follow the pattern of that class. Never guess the API of a base class. Read it first.

## Useful Tests

Write only useful tests. A useful test fails for a bug or for a bad change of behavior in the code under test. A test that fails only where a useful test also fails adds nothing. Rule 8 of `dev-essentials:engineering-discipline` defines a useful test and a bad test for all languages. In .NET, do not write a test that only asserts one of these:

- A constant, or a property that returns a fixed value, has its value. Test the method that uses the value. In that test, write the input and the expected value out, not the name of the constant. If no method uses it, it needs no test.
- A positional record keeps the values of its primary constructor. The compiler writes that code.
- A mock returns the value that the test set up for it.

A test can still pin a value that other systems or stored data read. Examples are an error code and the default of a configuration option.

## Checklist

### All test types

- [ ] **Read the matching example file in examples/ before you write any code**
- [ ] Each test can fail for a bug (see [Useful Tests](#useful-tests))
- [ ] Inherit from the correct [base class](#base-classes-overview).
- [ ] Use project fixture attributes. In NUnit, put `[TestFixture]` on every class, even a generic class with `[TestFixtureSource]`. Follow [Parallelization](#parallelization).
- [ ] Follow [Test Structure](#test-structure) for section comments.
- [ ] Unless the user names them explicitly, never stage `Directory.Build.props`, `Directory.Packages.props` or `global.json`.

### Enforced gates (details in [enforced-gates.md](examples/enforced-gates.md))

- [ ] Gate 1: each public method with a required reference parameter has ONE `foreach` null-argument test. A required `String` parameter gets its own `StringNullOrWhiteSpace_TestCases` test instead. The gate applies only to a test class that calls the methods of the SUT directly. It never applies to controller tests through the HTTP client or to scenario tests.
- [ ] Gate 2: no `async () => await x` around a single expression
- [ ] Gate 3: the SUT variable and its helper use the role noun of the class (`processor`, `CreateProcessor`), never `sut`
- [ ] Gate 4: helper methods come last, in one `#region Helper Methods`
- [ ] Gate 5 (if the mocking library is NSubstitute): `Arg.Any<T>()` for arguments, and `default` only for a record struct that throws `AmbiguousArgumentsException`
- [ ] Gate 6: `obj.ThrowIfNull()`, not `ArgumentNullException.ThrowIfNull(obj)`
- [ ] Gate 7: block bodies for methods, no expression-bodied methods

### Unit / integration tests (non-scenario)

- [ ] Use generators for test data. Allow inline creation only for an [options record in a configuration test](examples/config-options-tests.md).
- [ ] Use Test Mock Builders for all interface mocks. Never create them directly in fixtures or tests, even with `Substitute.For<T>()`, `Fixture.Freeze<IInterface>()` or `Fixture.Create<IInterface>()`. With NSubstitute through AutoFixture, use `_fixture.Create<IInterface>()` inside the builder.
- [ ] Follow rules 1 to 7 of [Private Helper Methods](#private-helper-methods). Keep builder and generator calls there. Add no setup to returned mocks.
- [ ] Test constructor validation. Follow [Constructor Null-Argument Tests](#constructor-null-argument-tests) for the positional helper and `foreach`. Never use boolean stripes.
- [ ] If the string form of a domain model is a behavior, test `ToString`. Else write no `ToString` test. Examples of a behavior are a hidden secret and a format that another system reads. For `IEquatable<T>` with `IEqualityOperators`, extend `BaseEqualityMemberTests<T>`. Override `CreateUniqueValue`. `GetValueMutatorsForInequality` and `GetValueMutatorsForEquality` are optional.
- [ ] Use `StringNullOrWhiteSpace_TestCases` for string validation.
- [ ] Run migration tests for each test database provider with `TestDbContextFactory_DiSafeCases` (in NUnit, `[TestFixtureSource(typeof(TestDbContextFactory_DiSafeCases))]`). Cover an empty database, success, idempotency on a repeat run and invalid data.

### Scenario tests (`WebApi.Tests/Scenarios/`)

- [ ] The test follows every rule of [Scenario Tests](#scenario-tests-webapitestsscenarios): no test data library (`Fixture.*`), no mocking library (`Substitute.For<T>()`), no Test Mock Builders, and no mocks inside stubs
- [ ] Data comes from raw constructors **or** generator classes, never from the test data library (for example, `IFixture` or AutoFixture)

## Test Scope and Props Files

### Conditional compilation — targeted runs only

Some test paths compile only under a define constant, for example the constant for an integration emulator. If the coverage of your work depends on such a path, do these steps:

1. Add the define constant to the Debug `<DefineConstants>` in `Directory.Build.props` for the time of the work.
2. Run **only** targeted tests: `dotnet test --filter "FullyQualifiedName~<name>"`. Never run the full suite while the constant is set.
3. Before the test run of step 4, remove the constant from the Debug constants. The props file then has its committed content again.
4. Before you report the work as complete, run the test classes that you wrote or changed. Run them in one run, with one filter that joins the full class names with `|`, for example `dotnet test <TestProject>.csproj --filter "FullyQualifiedName~<Namespace>.<TestClassA>.|FullyQualifiedName~<Namespace>.<TestClassB>."`. Use the full class name and end it with a dot, because `~` also matches longer names that start with it. The full name of a generic fixture goes on with `<`, so end that name with `<` and not with a dot. If the user asks for the full suite, run it. A change in a props file changes the build of every project. If the work keeps such a change, ask the user before a full-suite run. A full-suite run can start slow integration tests, so follow `dev-essentials:dotnet-build-test` for it. No failure counts as pre-existing: you must fix each red signal in the session (see `dev-essentials:engineering-discipline` Rule 1).

### Props / config files — never stage automatically

Never stage `Directory.Build.props`, `Directory.Packages.props`, or `global.json` in a commit, unless the user **explicitly named them**. If they show as changed in `git status`, leave them alone. Do not reset, stash, or restore them.

## Required Conventions

### General Rules

- Use the assertion library (for example, FluentAssertions `Should()`). If the library lacks the assertion, use the test framework (for example, NUnit `Assert.*`).
- Use System names such as `String`, `Int32` and `Boolean` instead of C# aliases.
- For throw and no-throw assertions, declare delegates with `var`, for example `var act = () => service.DoSomething();`.
- Reuse the expected variable. For `var expected = 42;`, use `actual.Should().Be(expected);`. Never repeat the literal.
- If the test class already has private `Create{Mock}` or `Generate{Model}` methods, **use them**. Do not create new ones, and do not call builders or generators directly.

### Test Structure

An example in NUnit is `[Test] public void MethodName_Condition_ExpectedResult()`. The test names that this skill sets for constructor tests and for Gate 1 stay as written. In every test, use the section comments `// Arrange.`, `// Act.` and `// Assert.`. Keep the final dot and a blank line after each section.

If one statement covers several sections, use one combined comment. Join the names with `&`. Never use `+` or another separator. Use `// Act & Assert.` or `// Arrange, Act & Assert.`. If construction is the action under test, you can use `// Arrange & Act.`.

### Test Class Structure

```csharp
// Copyright (c) Vasily Vasilyev

using FluentAssertions;
using NUnit.Framework;

namespace {ProjectNamespace}.{Layer}.Tests.{Feature};

[TestFixture]
[Parallelizable(ParallelScope.Fixtures)]
public sealed class {ClassName}Tests : {BaseClass}
{
    // Use test model generators for consistent data
    private readonly SomeGenerator _generator;

    public {ClassName}Tests()
    {
        _generator = new SomeGenerator();
    }

    // Tests organized by method/feature
}
```

### Test Model Generators

**Always use test model generators** to create test data:

- Create each generator with `new {Model}Generator()` in the constructor of the test class. A generator has no static `Instance` property.
- They are in `Tests.Common/Helpers/Generators/` or `{ProjectName}.Tests.Common/Helpers/Generators/`.
- They have `Create{Model}()` methods (explicit parameters) and `Generate{Model}()` methods (random values).
- **Never call generators directly in test cases.** Wrap each call in a private `Generate{Model}(...)` helper method (see [Private Helper Methods](#private-helper-methods)).
- See [examples/generators.md](examples/generators.md) for patterns.

### Parallelization

**Run most test fixtures in parallel** (for example, with `[Parallelizable(ParallelScope.Fixtures)]` in NUnit).

**Turn off parallel runs** (for example, with `[NonParallelizable]` in NUnit) in these cases:

- The test changes shared database state that conflicts with parallel tests.
- The test needs exclusive access to an external resource, for example a local database emulator.

### Private Helper Methods

Keep all builder and generator calls in private helpers. Never call them in test cases. See [Wrong and Correct Test Cases](examples/helper-methods.md#wrong-and-correct-test-cases).

1. Share one `Create{Mock}` per dependency. Wrap the builder and accept items and configuration as parameters. Do not overload it.
2. Wrap the generator call in one `Generate{Model}` helper per data type per test class. Do not overload it.
3. Return fully configured mocks. In a test case, never add setup to a returned mock. See [rule 3 and its exception](examples/helper-methods.md#rule-3-no-post-setup-on-returned-mocks).
4. Give `Create{Mock}` optional parameters. Apply each with `.ApplyIf`. Never use an `if` with a separate builder or a bare `??` in `.With(...)`. Follow [rule 4](examples/helper-methods.md#rule-4-optional-parameters-and-applyif) for all `Create{Mock}` and `Generate*` helpers.

   Only for [constructor null tests](#constructor-null-argument-tests), use one `CreateServiceWithAllArguments` or `Create{Sut}WithAllArguments` factory per class. Require positional arguments without defaults or `??`. Each negative lambda must pass `null!` through to the constructor. A `??` fallback replaces the null with a mock and hides a missing guard. A helper for a generator `Create{Model}` method can take required parameters.

   Escape hatch. Get explicit user approval before you add a differently named `Create{Mock}` or `Generate{Model}` variant for the same dependency.

5. Before writing helpers, read the existing test class. Follow [the existing test class and assembly first](examples/helper-methods.md#rule-5-follow-the-existing-test-class-and-assembly).
6. Use [bulk `Add*Range` calls](examples/helper-methods.md#rule-6-bulk-add-range-methods) such as `AddItemRange(items)`. Never loop over `.AddItem()` or use `params` in a helper.
7. Extract [assertion helpers](examples/helper-methods.md#rule-7-reusable-assertion-helpers) for repeated assertion blocks.

## Mocking Rules

### No Direct Mock Creation

**Never** create mocks of interfaces directly in test fixtures or test cases. The code in [mocking-rules.md](examples/mocking-rules.md#forbidden-direct-mocks) shows the direct calls of NSubstitute and AutoFixture. **All** of these are **forbidden**, and so are the equivalent calls of another mocking library or test data library.

**Always use a Test Mock Builder** (a `Test{Interface}Builder` class) instead. For the code, see [mocking-rules.md](examples/mocking-rules.md#test-mock-builder).

This rule applies to **every** interface dependency, also to a mock with one method, a one-time setup, or no configuration at all. If a `Test{Interface}Builder` does not exist yet, **create it first** in `Tests.Common/Helpers/Mocks/{Feature}/`.

For the rule inside a `Test{Interface}Builder`, read [Inside a Test Builder](examples/mocking-rules.md#inside-a-test-builder).

**No post-setup:** a mock that a builder or a `Create{Mock}` helper returns is **fully configured** (rule 3 above).

Builders that already exist:

- `TestOptionsMonitorBuilder<T>` for `IOptionsMonitor<T>` and `IOptions<T>`
- `TestLoggerBuilder` for `ILogger<T>` (static `CreateWithoutSetup<T>(Fixture)`)
- Repository and service builders: see `Tests.Common/Helpers/Mocks/` for the full list

**Repository builders** give the mock a state: it keeps the items that the test adds, updates, and deletes. See [examples/mock-builders.md](examples/mock-builders.md) for complete patterns.

## Constructor Null-Argument Tests

Before writing these tests, read [examples/constructor-null-arg-tests.md](examples/constructor-null-arg-tests.md). Follow its rules for static and instance helpers.

For each service or hosted service with constructor dependencies, write exactly two constructor tests.

1. `Constructor_OnAllArgumentsProvided_CreatesInstance` calls `CreateServiceWithAllArguments` with valid arguments and asserts no exception. It shows that the exception in the second test comes from `null!`, not from another argument.
2. `Constructor_ThrowsArgumentNullException_WhenNullValueProvided` loops with `foreach` over a `List<Action>`. Use one entry per dependency, even for one dependency. Each action calls the same helper with positional arguments. Pass `null!` for one dependency and valid values for the rest. Assert `ArgumentNullException` for each action.

Put the helper in `#region Helper Methods` at the end of the file. Require positional parameters without defaults or `??`. Never use boolean stripes (one flag per dependency).

## Database Integration Tests

| Factory | Use it in |
| --- | --- |
| `TestDbContextFactory_AllCases` | Repository tests that create the `DbContext` themselves (most common) |
| `TestDbContextFactory_DiSafeCases` | Tests that get the `DbContext` from the DI container, for example migration tests |

See [examples/repository-tests.md](examples/repository-tests.md) for the fixture attributes and the class shapes.

## String Validation Pattern

Use the `StringNullOrWhiteSpace_TestCases` test-case source for null, empty, and whitespace validation of a `String` parameter (for example, `[TestCaseSource(typeof(StringNullOrWhiteSpace_TestCases))]` in NUnit). The test takes a `String? invalidValue` parameter and asserts that the call throws `ArgumentException` (for example, `Throw<ArgumentException>()`).

## Scenario Tests (WebApi.Tests/Scenarios/)

Scenario tests run **real end-to-end orchestration**. They must not contain any mocking infrastructure.

The list of forbidden items is in [Forbidden in scenario tests](examples/scenario-tests.md#forbidden-in-scenario-tests).

**Allowed: stubs and raw data only.** Stub only the **leaf dependency** that needs an external connection. All real service implementations run. Name a stub `Stub{DependencyName}`.

See [examples/scenario-tests.md](examples/scenario-tests.md) for a complete example of a stub and a scenario test.
