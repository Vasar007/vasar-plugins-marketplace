---
name: create-exception
description: Create a custom .NET exception class with the three standard constructors and optional factory methods.
when_to_use: Use it for "create exception", "add custom exception", or "new exception class".
---

# Create Custom Exception

Create a general exception in `src/{ProjectName}.Domain/Exceptions/`, and an exception of one feature in `Domain/{Feature}/Exceptions/`.

## Rules

- End the class name with `Exception`. Inherit from `Exception` or a fitting base such as `ArgumentException`. If no other class inherits from it, you can add `sealed`.
- Implement the three standard constructors: without parameters, with a message, and with a message and an inner exception.
- Take every message from `StringResources`, with the `[TBD]` prefix, for example `[TBD] Missing output for [{0}]`. Add the entry with the [create-string-resource](../create-string-resource/SKILL.md) skill.
- Document the class (`<summary>` and `<remarks>`), the constructors and the factory methods in XML. For the patterns, see `dev-essentials:generate-xml-docs`.

## Example: Complete Exception Class

```csharp
// Copyright (c) Vasily Vasilyev

using MyApp.Framework.Assertions;
using MyApp.Framework.Basic.Strings;
using {ProjectNamespace}.Resources.Properties;

namespace {ProjectNamespace}.Domain.Exceptions;

/// <summary>
/// Represents an exception that is thrown when the expected output for an entity or resource is missing.
/// </summary>
/// <remarks>
/// This exception is typically used to indicate that a requested output or result could not be found or generated.
/// </remarks>
public class MissingOutputException : Exception
{
    /// <summary>
    /// Initializes a new instance of the <see cref="MissingOutputException"/> class.
    /// </summary>
    public MissingOutputException()
    {
    }

    /// <summary>
    /// Initializes a new instance of the <see cref="MissingOutputException"/> class with a specified error message.
    /// </summary>
    /// <param name="message">The error message that explains the reason for the exception.</param>
    public MissingOutputException(
        String? message)
        : base(message)
    {
    }

    /// <summary>
    /// Initializes a new instance of the <see cref="MissingOutputException"/> class with a specified error message and a reference to the inner exception that is the cause of this exception.
    /// </summary>
    /// <param name="message">The error message that explains the reason for the exception.</param>
    /// <param name="innerException">The exception that is the cause of the current exception, or <see langword="null"/> if not specified.</param>
    public MissingOutputException(
        String? message,
        Exception? innerException)
        : base(message, innerException)
    {
    }

    /// <summary>
    /// Creates a new <see cref="MissingOutputException"/> for the specified entity information.
    /// </summary>
    /// <typeparam name="T">The type of the entity information.</typeparam>
    /// <param name="entityInfo">The information about the entity for which output is missing.</param>
    /// <param name="innerException">The exception that is the cause of the current exception, or <see langword="null"/> if not specified.</param>
    /// <returns>A new <see cref="MissingOutputException"/> instance with a formatted missing output message.</returns>
    /// <exception cref="ArgumentNullException">
    /// <paramref name="entityInfo" /> is <see langword="null" />.
    /// </exception>
    public static MissingOutputException Create<T>(
        T entityInfo,
        Exception? innerException = null)
    {
        entityInfo.ThrowIfNullValue();

        var missingOutputMessage = StringResources.MissingOutputMessage.SafeFormat(entityInfo);
        return new MissingOutputException(missingOutputMessage, innerException);
    }
}
```

## Static Factory Methods (Optional)

If the exception needs complex initialization, a formatted message or the context of an entity, add a static `Create` method. Take the values, format the message with `SafeFormat` and pass on an optional inner exception, as in the example.

Validate the parameters. Use `ThrowIfNull()` for a reference and `ThrowIfNullOrWhiteSpace()` for a string. An ID wrapper is a struct and needs no null guard.

Typical signatures are `Create(OrderId orderId)` for a missing resource, `Create(OrderStatus currentStatus, OrderStatus expectedStatus)` for a broken business rule and `Create(String operationName)` for an unsupported operation.

## Build

Run `dotnet build` on changed projects (see `dev-essentials:dotnet-build-test`). Fix and rebuild until success. Stop and report the latest errors after three failed fixes or immediately for errors outside the changed code. Always report the last build’s result line.

## Tests

Create tests that extend `BaseExceptionTests<T>` with the [create-tests](../create-tests/SKILL.md) skill.
