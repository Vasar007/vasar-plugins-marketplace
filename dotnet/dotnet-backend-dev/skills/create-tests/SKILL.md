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

Tests are in `tests/` or `src/Tests/`, in one project for each layer:

- `{ProjectName}.Domain.Tests`: domain models
- `{ProjectName}.Application.Tests`: services
- `{ProjectName}.Infrastructure.Tests`: repositories (integration) and clients
- `{ProjectName}.Configuration.Tests`: configuration options
- `{ProjectName}.WebApi.Tests`: controllers (integration) and scenarios
- `{ProjectName}.Tests.Common`: shared test infrastructure

## Base Classes Overview

Before writing any test class, read each matching example in [examples/](examples/).

| What you test | Base class | Read this example first |
| --- | --- | --- |
| Code without mocks | `BaseTest` | - |
| Service with mocked dependencies | `BaseMockTest` | [mock-builders.md](examples/mock-builders.md), [generators.md](examples/generators.md), [helper-methods.md](examples/helper-methods.md), and [mocking-rules.md](examples/mocking-rules.md) |
| Domain model with `IEquatable<T>` and `IEqualityOperators` | `BaseEqualityMemberTests<T>` | [domain-model-tests.md](examples/domain-model-tests.md) |
| Custom exception | `BaseExceptionTests<T>` | [exception-tests.md](examples/exception-tests.md) |
| String wrapper | `BaseStringWrapperTests<T>` | [wrapper-tests.md](examples/wrapper-tests.md) |
| GUID wrapper | `BaseGuidWrapperTests<T>` | [wrapper-tests.md](examples/wrapper-tests.md) |
| Integer wrapper | `BaseInt32WrapperTests<T>` | [wrapper-tests.md](examples/wrapper-tests.md) |
| Validation of configuration options | `BaseValidatableObjectTests` | [config-options-tests.md](examples/config-options-tests.md) |
| Configuration binding from JSON or environment variables | `BaseConfigurationBindingTests<T>` | [config-binding-tests.md](examples/config-binding-tests.md) |
| DI registration | `BaseDependencyInjectionTests` | [di-registration-tests.md](examples/di-registration-tests.md) |
| Repository CRUD with one key or a composite key (integration) | `BaseRepositoryWithOneKeyTest`, `BaseRepositoryWithTwoKeysTest` | [repository-tests.md](examples/repository-tests.md) |
| Controller or API endpoint (integration) | `WebApiBaseTest` | [controller-tests.md](examples/controller-tests.md) |
| Database or product migration (integration) | `BaseMockTest` | [migration-tests.md](examples/migration-tests.md) |
| Scenario or end-to-end integration test | - | [scenario-tests.md](examples/scenario-tests.md) |
| Constructor null arguments | - | [constructor-null-arg-tests.md](examples/constructor-null-arg-tests.md) |
| Method null arguments, async lambdas, SUT names, helper order, argument matchers (for example, NSubstitute `Arg.Any<T>()`) or `default`, `ThrowIfNull()`, block bodies | - | [enforced-gates.md](examples/enforced-gates.md) |

If no example matches your case, look for a similar test class in the test projects of the repository. They are usually under `tests/`, `src/Tests/`, `Sources/Tests/`, or `Tests/`. Follow its pattern. Never guess the API of a base class. Read it first.

## Useful Tests

Write only useful tests. A useful test fails for a bug or for a bad change of behavior in the code under test. A test that fails only where a useful test also fails adds nothing. Rule 8 of `dev-essentials:engineering-discipline` defines a useful test and a bad test for all languages. In .NET, do not write a test that only asserts one of these:

- A constant, or a property that returns a fixed value, has its value. Test the method that uses the value. In that test, write the input and the expected value out, not the name of the constant. If no method uses it, it needs no test.
- A positional record keeps the values of its primary constructor. The compiler writes that code.
- A mock returns the value that the test set up for it.

A test can still pin a value that other systems or stored data read. Examples are an error code and the default of a configuration option.

If the string form of a domain model is a behavior, test `ToString`. Else write no `ToString` test. Examples of a behavior are a hidden secret and a format that another system reads.

For `BaseEqualityMemberTests<T>`, override `CreateUniqueValue`. `GetValueMutatorsForInequality` and `GetValueMutatorsForEquality` are optional.

## Enforced Gates

These gates apply to every test class, together with the matching example. The details are in [enforced-gates.md](examples/enforced-gates.md).

1. Each public method with a required reference parameter has ONE `foreach` null-argument test. A required `String` parameter gets its own `StringNullOrWhiteSpace_TestCases` test instead. This gate applies only to a test class that calls the methods of the SUT directly. It never applies to controller tests through the HTTP client or to scenario tests.
2. Never wrap a single expression in `async () => await x`.
3. The SUT variable and its helper use the role noun of the class (`processor`, `CreateProcessor`), never `sut`.
4. Helper methods come last, in one `#region Helper Methods`.
5. Use `Arg.Any<T>()` for arguments, and `default` only for a record struct that throws `AmbiguousArgumentsException`. If the mocking library is not NSubstitute, this gate does not apply.
6. Use `obj.ThrowIfNull()`, not `ArgumentNullException.ThrowIfNull(obj)`.
7. Give methods block bodies, never expression bodies.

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
    private readonly SomeGenerator _generator;

    public {ClassName}Tests()
    {
        _generator = new SomeGenerator();
    }
}
```

In NUnit, put `[TestFixture]` on every class, even a generic class with `[TestFixtureSource]`.

### Test Model Generators

Always create test data with the generators in `Tests.Common/Helpers/Generators/` or `{ProjectName}.Tests.Common/Helpers/Generators/`. Allow inline creation only for an [options record in a configuration test](examples/config-options-tests.md).

- Create each generator with `new {Model}Generator()` in the constructor of the test class. A generator has no static `Instance` property.
- `Create{Model}()` takes explicit parameters. `Generate{Model}()` gives random values.
- For patterns, see [examples/generators.md](examples/generators.md).

### Parallelization

Run test fixtures in parallel, except in these cases. There, turn parallel runs off (for example, with `[NonParallelizable]` in NUnit):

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

Never [create a mock of an interface directly](examples/mocking-rules.md#forbidden-direct-mocks) in a fixture or a test. `Substitute.For<T>()`, `Fixture.Freeze<IInterface>()`, `Fixture.Create<IInterface>()` and the equivalent calls of other libraries are all forbidden there. This holds for every interface dependency, also for one method, a one-time setup or no configuration at all.

Always use a [Test Mock Builder](examples/mocking-rules.md#test-mock-builder), a `Test{Interface}Builder` class. If it does not exist, create it first in `Tests.Common/Helpers/Mocks/{Feature}/`. Before you write one, read [Inside a Test Builder](examples/mocking-rules.md#inside-a-test-builder). With NSubstitute through AutoFixture, use `_fixture.Create<IInterface>()` inside the builder.

Look in `Tests.Common/Helpers/Mocks/` for the existing builders:

- `TestOptionsMonitorBuilder<T>` for `IOptionsMonitor<T>` and `IOptions<T>`
- `TestLoggerBuilder` for `ILogger<T>` (static `CreateWithoutSetup<T>(Fixture)`)
- Repository builders, whose mock keeps the items that the test adds, updates, and deletes (see [examples/mock-builders.md](examples/mock-builders.md))
- Service builders

## Constructor Null-Argument Tests

Before writing these tests, read [examples/constructor-null-arg-tests.md](examples/constructor-null-arg-tests.md). Follow its rules for static and instance helpers.

For each service or hosted service with constructor dependencies, write exactly two constructor tests.

1. `Constructor_OnAllArgumentsProvided_CreatesInstance` calls `CreateServiceWithAllArguments` with valid arguments and asserts no exception. It shows that the exception in the second test comes from `null!`, not from another argument.
2. `Constructor_ThrowsArgumentNullException_WhenNullValueProvided` loops with `foreach` over a `List<Action>`. Use one entry per dependency, even for one dependency. Each action calls the same helper with positional arguments. Pass `null!` for one dependency and valid values for the rest. Assert `ArgumentNullException` for each action.

The helper goes into `#region Helper Methods`. Rule 4 of [Private Helper Methods](#private-helper-methods) sets its parameters. Never use boolean stripes (one flag per dependency).

## Database Integration Tests

| Factory | Use it in |
| --- | --- |
| `TestDbContextFactory_AllCases` | Repository tests that create the `DbContext` themselves (most common) |
| `TestDbContextFactory_DiSafeCases` | Tests that get the `DbContext` from the DI container, for example migration tests |

See [examples/repository-tests.md](examples/repository-tests.md) for the fixture attributes and the class shapes.

Run migration tests for each test database provider with `TestDbContextFactory_DiSafeCases` (in NUnit, `[TestFixtureSource(typeof(TestDbContextFactory_DiSafeCases))]`). Cover an empty database, success, idempotency on a repeat run and invalid data.

## String Validation Pattern

Use the `StringNullOrWhiteSpace_TestCases` test-case source for null, empty, and whitespace validation of a `String` parameter (for example, `[TestCaseSource(typeof(StringNullOrWhiteSpace_TestCases))]` in NUnit). The test takes a `String? invalidValue` parameter and asserts that the call throws `ArgumentException` (for example, `Throw<ArgumentException>()`).

## Scenario Tests (WebApi.Tests/Scenarios/)

Scenario tests run real end-to-end orchestration with all real service implementations. They hold no mocking infrastructure: no test data library (`Fixture.*`, `IFixture`), no mocking library (`Substitute.For<T>()`), no Test Mock Builders and no mocks inside stubs. The full list is in [Forbidden in scenario tests](examples/scenario-tests.md#forbidden-in-scenario-tests).

Create data with raw constructors or generator classes. Stub only the leaf dependency that needs an external connection, and name the stub `Stub{DependencyName}`.
