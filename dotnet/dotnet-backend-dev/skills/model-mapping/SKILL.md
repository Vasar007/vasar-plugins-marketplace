---
name: model-mapping
description: Create converters between REST, domain, external API, and EF models in .NET.
when_to_use: Use it for "create converter", "add mapper", "map models", or "convert between types". Not for the EF Core mapping of an entity property to a column. Use create-ef-entity for that.
---

# Create a Model Converter

Create compile-time safe converters with the mapping library of the project. The examples use Riok.Mapperly attributes. Another mapping library uses its own equivalent attributes or calls.

The templates use the private shared framework of the `MyApp.Framework` namespaces. If the repo does not use it, follow the closest existing code of the repo.

## File Location

Place a converter near its usage, in a file with the name of its class:

- REST API: `src/{ProjectName}.WebApi/Converters/{Feature}/`
- External API clients: `src/{ProjectName}.Infrastructure/External/ApiClients/{Service}/{Feature}/Converters/`
- EF/Persistence: `src/{ProjectName}.Infrastructure/Persistence/{Feature}/Entities/`
- Internal services: `src/{ProjectName}.Application/{Feature}/Converters/`

## Basic Converter Structure

Every converter maps enums by name, case-insensitive. Document the class and its public mapping methods in XML.

```csharp
// Copyright (c) Vasily Vasilyev

using Riok.Mapperly.Abstractions;
using MyApp.Framework.Infrastructure.External.Shared.Converters; // Only with SharedDomainWrappersConverter.
using {SourceNamespace};
using {TargetNamespace};

namespace {ConverterNamespace};

/// <summary>
/// Converts between {Source} and {Target} models.
/// </summary>
[Mapper(EnumMappingStrategy = EnumMappingStrategy.ByName, EnumMappingIgnoreCase = true)]
[UseStaticMapper(typeof(SharedDomainWrappersConverter))] // Only for SDK domain wrappers.
internal static partial class {Feature}Converter
{
    /// <summary>
    /// Converts {Source} to {Target}.
    /// </summary>
    public static partial {Target} To{Target}({Source} source);
}
```

For SDK domain wrappers, reuse `SharedDomainWrappersConverter`. Otherwise omit its `using` and attribute. It converts Guid, String and DateTime/DateTimeOffset values to and from their wrapper types. Add one `[UseStaticMapper]` for each other converter that you reuse. For a mapper dependency that is not static, add a constructor parameter and a `[UseMapper]` field.

## Converter Naming Conventions

| Usage | Class | Methods |
| --- | --- | --- |
| REST request → domain | `{Entity}RestRequestsConverter` | `ToDomain{Request}` |
| Domain → REST response | `{Entity}RestResponsesConverter` | `ToRest{Entity}`, `ToRest{Entity}Page` |
| Domain → external request | `{ServicePrefix}{Feature}RequestsConverter`, for example `Oms{Feature}RequestsConverter` | `ToRest{Request}` |
| External response → domain | `{ServicePrefix}{Feature}ResponsesConverter`, for example `Ps{Feature}ResponsesConverter` | `ToDomain{Response}` |

These converters are `internal static partial` classes with `public static partial` methods.

### EF Entity Mappers

An EF mapper is a non-static sealed partial class. The repository creates it in its constructor with `new {Entity}Mapper()`, so it needs no DI registration.

```csharp
[Mapper(EnumMappingStrategy = EnumMappingStrategy.ByName, EnumMappingIgnoreCase = true)]
public sealed partial class {Entity}Mapper
{
    public {Entity}Mapper() { }

    public partial {Entity}Entity ToEntity{Entity}({Entity} domain);

    public partial {Entity} ToDomain{Entity}({Entity}Entity entity);

    // For tracked updates. Ignore each immutable property (IDs, timestamps).
    [MapperIgnoreSource(nameof({Entity}.Id))]
    [MapperIgnoreTarget(nameof({Entity}Entity.Id))]
    public partial void UpdateEntity{Entity}({Entity} domain, {Entity}Entity entity);
}
```

## Advanced Mapping Scenarios

Ignore each property that the mapper must skip with `[MapperIgnoreSource]` or `[MapperIgnoreTarget]`. Use `[MapProperty]` for a different name, a nested path or a transformation:

```csharp
[MapperIgnoreSource(nameof(Customer.HomeStore))]
[MapProperty(nameof(Customer.Id), nameof(RestCustomer.CustomerId))]
[MapProperty(nameof(Customer.Version), nameof(RestCustomer.Version), Use = nameof(ConvertVersion))]
public static partial RestCustomer ToRestCustomer(Customer customer);

private static RestVersion ConvertVersion(CustomerVersion version)
{
    return new RestVersion(version.Major, version.Minor, version.Build);
}
```

Plain `nameof(A.B.C)` returns only `C`. Give a nested path as an array of names, or as a dot-separated string.

```csharp
[MapProperty([nameof(Request.StoreDetails), nameof(Request.StoreDetails.StoreName)], nameof(RestRequest.StoreName))]
public static partial RestRequest ToRestRequest(Request request);
```

## When to Use Manual Mapping

Prefer a manual method over complex attributes in these cases:

- Several complex nested transformations, or many ignore attributes
- Constructor parameters that do not match the properties
- Complex conditional logic
- Compilation errors of the mapping library that are hard to resolve

Write a clean `To{Target}` method that calls the constructor of the target with named arguments. Move a complex transformation into a private helper, and handle absent nested values. Leave a `TODO` comment that marks the mapping for a later refactoring. If a `TODO` comment raises errors, use a regular comment. For an example, see `ToDomainCustomer` in [examples/full-examples.md](examples/full-examples.md).

## Full Examples

Read [examples/full-examples.md](examples/full-examples.md) for a REST response converter, an external request converter, an EF entity mapper, or a non-static converter with mapper dependencies.

## Build

Run `dotnet build` on changed projects (see `dev-essentials:dotnet-build-test`). Fix and rebuild until success. Stop and report the latest errors after three failed fixes or immediately for errors outside the changed code. Always report the last build’s result line. Riok.Mapperly reports an unmapped member as a build warning or error. Fix each one for the converters that you wrote.

## Tests

Always create unit tests for converters with the [create-tests](../create-tests/SKILL.md) skill.
