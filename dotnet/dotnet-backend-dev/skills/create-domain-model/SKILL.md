---
name: create-domain-model
description: Create a .NET domain model as a sealed record with validation and equality members.
when_to_use: Use it for "create domain model", "add domain record", or "new entity in Domain layer".
---

# Create Domain Model

The templates use the private shared framework of the `MyApp.Framework` namespaces. If the repo does not use it, follow the closest existing code of the repo.

## Steps

1. Create `src/{ProjectName}.Domain/{Feature}/{ModelName}.cs` with a `sealed record` that implements `IStaticEquatable<T>`, the marker interface of the framework. If the project does not have it, use `IEquatable<T>, IEqualityOperators<T, T, Boolean>` and `using System.Numerics;`.
2. Give each property `{ get; init; }` and XML documentation. Mark each required property with `[Required]`.
3. Validate every constructor parameter: `ThrowIfNull()` for a reference type (no null-coalescing), `ThrowIfNullOrWhiteSpace()` for a string, and `ThrowIfUndefined()` for an enum. For a numeric limit, use `ThrowIfValueIsOutOfRange()`. Document each failure in an `<exception>` tag.
4. Keep the generated `Equals`, `GetHashCode` and `ToString`, unless a case in [domain-models.md](../dotnet-conventions/domain-models.md) ("When to override") applies. The generated equality compares strings with ordinal, case-sensitive rules. A model that needs another comparison is the "explicitly asks" case. Treat equality and display separately:
   - For custom equality, override `Equals` and `GetHashCode` together, with the same fields and comparers. Handle null in `Equals`. Compare a collection with `.All()` or `.SequenceEqual()`, never with a collection expression.
   - Only for secrets or an explicit format request, build `ToString()` with `StringBuilder` (`using System.Text;`). Include all fields for debugging, but write the erased placeholder as the value of each sensitive field.
5. If the model holds sensitive data, follow the [handle-sensitive-data](../handle-sensitive-data/SKILL.md) skill.
6. Create unit tests that extend `BaseEqualityMemberTests<T>` with the [create-tests](../create-tests/SKILL.md) skill.

## Example

```csharp
// Copyright (c) Vasily Vasilyev

using System.ComponentModel.DataAnnotations;
using MyApp.Framework.Assertions;
using MyApp.Framework.Basic;

namespace {ProjectNamespace}.Domain.{Feature};

/// <summary>
/// Represents an order item that was successfully cancelled.
/// </summary>
public sealed record CancelledOrderItem : IStaticEquatable<CancelledOrderItem>
{
    /// <summary>
    /// The type of the cancelled item.
    /// </summary>
    [Required]
    public OrderItemType ItemType { get; init; }

    /// <summary>
    /// The unique identifier of the cancelled item.
    /// </summary>
    [Required]
    public String ItemId { get; init; }

    /// <summary>
    /// Initializes a new instance of the <see cref="CancelledOrderItem"/> class.
    /// </summary>
    /// <param name="itemType">The type of the cancelled item.</param>
    /// <param name="itemId">The unique identifier of the cancelled item.</param>
    /// <exception cref="ArgumentOutOfRangeException">
    /// <paramref name="itemType"/> is not a valid <see cref="OrderItemType"/> value.
    /// </exception>
    /// <exception cref="ArgumentException">
    /// <paramref name="itemId"/> is <see langword="null"/>, empty, or whitespace.
    /// </exception>
    public CancelledOrderItem(
        OrderItemType itemType,
        String itemId)
    {
        ItemType = itemType.ThrowIfUndefined();
        ItemId = itemId.ThrowIfNullOrWhiteSpace();
    }
}
```

## Build

Run `dotnet build` on changed projects (see `dev-essentials:dotnet-build-test`). Fix and rebuild until success. Stop and report the latest errors after three failed fixes or immediately for errors outside the changed code. Always report the last build’s result line.
