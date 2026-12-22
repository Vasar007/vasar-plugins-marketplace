# Testing Conventions

The [create-tests](../create-tests/SKILL.md) skill holds the test standard. Before you write or review a test, invoke it. It has a matching example for each test type. Do not guess the shape of tests from memory.

The skill holds these rules:

- [Useful tests only](../create-tests/SKILL.md#useful-tests): each test fails for a bug or for a bad change.
- [Base classes](../create-tests/SKILL.md#base-classes-overview) for each test type. The matching example gives the project or the namespace of the class.
- [Section comments](../create-tests/SKILL.md#test-structure) `// Arrange.`, `// Act.`, and `// Assert.`, with `&` for combined sections.
- [No direct mocks](../create-tests/SKILL.md#mocking-rules): each interface mock comes from a Test Mock Builder.
- [Private helpers](../create-tests/SKILL.md#private-helper-methods) for each call of a builder or a generator.
- [Generators](../create-tests/SKILL.md#test-model-generators) for test data, with no static `Instance` property.
- [Test database factories](../create-tests/SKILL.md#database-integration-tests): one factory for a manual `DbContext`, and another one for a `DbContext` from DI.
- [General rules](../create-tests/SKILL.md#general-rules) for code style, and the rules for [parallel runs](../create-tests/SKILL.md#parallelization).

Use `{Service}InMemoryDbOptions` for in-memory EF tests instead of mocking `DbContext`.
