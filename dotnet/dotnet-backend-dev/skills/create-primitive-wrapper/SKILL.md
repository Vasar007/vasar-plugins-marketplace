---
name: create-primitive-wrapper
description: Create a strongly-typed .NET primitive wrapper (an ID or a value object) as a readonly record struct.
when_to_use: Use it for "create ID type", "add wrapper type", or "strongly-typed identifier".
---

# Create Primitive Wrapper

The templates use the private shared framework of the `MyApp.Framework` namespaces, and `MyApp.Testing` in test code. If the repo does not use it, follow the closest existing code of the repo.

## Steps

1. Create `src/{ProjectName}.Domain/{Feature}/{WrapperName}.cs` with a `readonly record struct`.
2. Implement the interface that matches the value: `IStringWrapper<T>` (most common), `IGuidWrapper<T>`, `IInt32Wrapper<T>`, `IInt64Wrapper<T>`, `IDecimalWrapper<T>`, `IDateTimeWrapper<T>` and others. If none matches, use the same pattern without an interface.
3. Add these members, with XML documentation on each public one:
   - `Value` with `[Required]`. Test the factory, `init` and `with`. In the string example, all three reject null and whitespace. Only `init` and `with` accept `String.Empty` to restore the `Empty` sentinel.
   - `Empty` and `IsEmpty`
   - A `ToString()` override that returns `Constants.DefaultErasedPlaceholder` for sensitive values and the plain value otherwise (for example, `Value.ToString()` for a public GUID)
   - A public constructor without parameters, only for `Empty`
   - A private constructor that validates the value
   - The factory `FromValue`. For a GUID, reject `Guid.Empty` in the factory and add `public static {WrapperName} CreateNew() => new(Guid.NewGuid());`.
4. For a string, override `Equals` and `GetHashCode` with one comparer that fits the domain. `Constants.DefaultStringComparer` ignores case and is the most common. If the domain requires an exact match, use `StringComparer.Ordinal`.
5. If the value matches an enum, add `FromType(TEnum type)`, `IsType(TEnum type)` and `TryGetType(out TEnum type)`.
6. For a sensitive value, follow [handle-sensitive-data](../handle-sensitive-data/SKILL.md). Never pass the wrapper or its value to any logger. A provider can read the fields even with a masked `ToString()`. Omit the field or pass `Constants.DefaultErasedPlaceholder` itself.

For a user-facing log, use `ISessionLogRepository` with public values only. For a new message such as `[TBD] Item [{0}] created.`, call `await _sessionLogRepository.CreateInformationAsync(sessionId, StringResources.ItemCreatedMessage.SafeFormat(id), cancellationToken: ct);`.

Use `=>` for the factories (`FromValue`, `FromType`, `CreateNew`) and for `Equals` and `GetHashCode`. Every other method has a block body.

## Example: String Wrapper

```csharp
// Copyright (c) Vasily Vasilyev

using System.ComponentModel.DataAnnotations;
using MyApp.Framework.Assertions;
using MyApp.Framework.Basic.Wrappers;
using MyApp.Framework.Constants;

namespace MyApp.Domain.Shipping;

/// <summary>
/// Represents a strongly-typed identifier for a shipping method.
/// </summary>
public readonly record struct ShippingMethodId : IStringWrapper<ShippingMethodId>
{
    /// <summary>
    /// Gets the default string comparer for shipping method identifiers.
    /// </summary>
    private static StringComparer DefaultStringComparer => Constants.DefaultStringComparer;

    private readonly String? _value;

    /// <summary>
    /// Represents an empty shipping method identifier.
    /// </summary>
    public static ShippingMethodId Empty { get; } = new();

    /// <summary>
    /// Gets the underlying string value of the shipping method identifier.
    /// </summary>
    [Required]
    public String Value
    {
        get => _value ?? String.Empty;
        init => _value = value == String.Empty ? String.Empty : value.ThrowIfNullOrWhiteSpace();
    }

    /// <summary>
    /// Gets a value indicating whether this identifier is empty.
    /// </summary>
    public Boolean IsEmpty => this == Empty;

    /// <summary>
    /// Initializes a new instance with an empty value.
    /// </summary>
    public ShippingMethodId()
    {
        _value = String.Empty;
    }

    /// <summary>
    /// Initializes a new instance with the specified string value.
    /// </summary>
    /// <exception cref="ArgumentNullException">
    /// <paramref name="value" /> is <see langword="null" />.
    /// </exception>
    /// <exception cref="ArgumentException">
    /// <paramref name="value" /> is empty or whitespace.
    /// </exception>
    private ShippingMethodId(String value)
    {
        _value = value.ThrowIfNullOrWhiteSpace();
    }

    /// <summary>
    /// Creates a <see cref="ShippingMethodId"/> from the specified string value.
    /// </summary>
    public static ShippingMethodId FromValue(String value) => new(value);

    /// <summary>
    /// Creates from the specified <see cref="ShippingMethodType"/>.
    /// </summary>
    public static ShippingMethodId FromType(ShippingMethodType type) => new(type.ToString());

    /// <inheritdoc />
    public override String ToString()
    {
        return Value;
    }

    /// <inheritdoc />
    public Boolean Equals(ShippingMethodId other) => DefaultStringComparer.Equals(Value, other.Value);

    /// <inheritdoc />
    public override Int32 GetHashCode() => DefaultStringComparer.GetHashCode(Value);

    /// <summary>
    /// Determines whether the identifier represents the specified type.
    /// </summary>
    public Boolean IsType(ShippingMethodType type)
    {
        return DefaultStringComparer.Equals(Value, type.ToString());
    }

    /// <summary>
    /// Tries to parse the identifier as a <see cref="ShippingMethodType"/>.
    /// </summary>
    public Boolean TryGetType(out ShippingMethodType type)
    {
        return Enum.TryParse(Value, ignoreCase: true, out type);
    }
}
```

## Build

Run `dotnet build` on changed projects (see `dev-essentials:dotnet-build-test`). Fix and rebuild until success. Stop and report the latest errors after three failed fixes or immediately for errors outside the changed code. Always report the last build’s result line.

## Tests

Extend the matching class from `MyApp.Testing.Basic.Wrappers` and override `CreateNewWrapperValue()` in each fixture. For `BaseStringWrapperTests<T>`, match the comparer in the constructor (`base(ignoreCase: false)` for case-sensitive IDs). Test GUID creation in `BaseGuidWrapperTests<T>`. Use the [create-tests](../create-tests/SKILL.md) skill and its [wrapper-tests.md](../create-tests/examples/wrapper-tests.md).
