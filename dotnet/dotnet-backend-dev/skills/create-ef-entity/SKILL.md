---
name: create-ef-entity
description: Create or change an EF Core entity, with its configuration, model mapper, and repository.
when_to_use: Use it for "create entity", "persist to database", "add repository", "EF mapping", or a new property in an entity configuration.
---

# Create EF Entity

The templates use the private shared framework of the `MyApp.Framework` namespaces. If the repo does not use it, follow the closest existing code of the repo.

A mapper converts the domain model (a sealed record) to the entity (a mutable record) and back. The repository stores the entity.

## Files to Create

- In `src/{ProjectName}.Infrastructure/Persistence/{Feature}/Entities/`: `{EntityName}Entity.cs`, `{EntityName}EntityConfiguration.cs` and `{EntityName}Mapper.cs`
- `src/{ProjectName}.Infrastructure/Persistence/{Feature}/{EntityName}Repository.cs`
- `src/{ProjectName}.Application/{Feature}/Repositories/I{EntityName}Repository.cs`

## Step 1: Entity Class

Use `required` on each property that must be set, and `{ get; set; }` on each property that can change.

```csharp
// Copyright (c) Vasily Vasilyev

using System.Diagnostics.CodeAnalysis;
using {ProjectNamespace}.Domain.{Feature};
using {ProjectNamespace}.Common.DateAndTime;

namespace {ProjectNamespace}.Infrastructure.Persistence.{Feature}.Entities;

/// <inheritdoc cref="{DomainModel}"/>
[SuppressMessage("Style", "IDE0028:Simplify collection initialization")]
public sealed record {EntityName}Entity
{
    /// <inheritdoc cref="{DomainModel}.Id"/>
    public required Guid Id { get; init; }

    /// <inheritdoc cref="{DomainModel}.Name"/>
    public required String Name { get; set; }

    /// <summary>
    /// Collection of related items.
    /// </summary>
    /// <remarks>
    /// Do not replace with a collection expression. Use only standard List here to avoid EF errors.
    /// </remarks>
    public ICollection<RelatedEntity> Items { get; } = new List<RelatedEntity>();

    /// <inheritdoc cref="{DomainModel}.CreatedTime"/>
    public required DateTimeUtc CreatedTime { get; init; }
}
```

## Step 2: Entity Configuration

The example uses the Cosmos DB provider of EF Core (`ToContainer`). For another database provider, use the storage configuration that the provider needs.

```csharp
// Copyright (c) Vasily Vasilyev

using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using {ProjectNamespace}.Infrastructure.Persistence.Configuration; // DbStorages
using {FrameworkNamespace}; // HasUniversalKey (framework extension)

namespace {ProjectNamespace}.Infrastructure.Persistence.{Feature}.Entities;

/// <summary>
/// EF Core configuration for <see cref="{EntityName}Entity"/>.
/// </summary>
internal sealed class {EntityName}EntityConfiguration : IEntityTypeConfiguration<{EntityName}Entity>
{
    public void Configure(EntityTypeBuilder<{EntityName}Entity> builder)
    {
        builder.ToContainer(DbStorages.{ServiceContainerConstant}); // document database provider only
        builder.ToTable("{LogicalTableName}"); // Logical table name for the entity
        builder.HasUniversalKey(e => e.Id); // primary key (framework extension)

        // Configure owned types for embedded objects
        builder.OwnsMany(e => e.Items);
    }
}
```

## Step 3: Mapper

Create the EF mapper with the [model-mapping](../model-mapping/SKILL.md) skill. It is a non-static sealed partial class with the methods `ToEntity`, `ToDomain` and `UpdateEntity`. It gets other mappers through `[UseMapper]`.

## Step 4: Repository Interface (Application layer)

Extend `IRepository<TEntity, TKey>`, or `IRepository<TEntity, TKey1, TKey2>` for a composite key. The interface gives you documented CRUD methods: `FindByPrimaryKeyAsync` (null for an unknown ID), `GetAllAsync`, `AddAsync`, `UpdateAsync` and `DeleteByPrimaryKeyAsync`. Add only the custom queries.

```csharp
// Copyright (c) Vasily Vasilyev

using {ProjectNamespace}.Domain.{Feature};
using MyApp.Framework.Application.Abstractions.Repositories;

namespace {ProjectNamespace}.Application.{Feature}.Repositories;

/// <summary>
/// Provides methods for managing <see cref="{DomainModel}"/> entities in the repository.
/// </summary>
public interface I{EntityName}Repository : IRepository<{DomainModel}, {IdType}>
{
    // Add only the custom queries that the feature needs. Examples:
    // Task<{DomainModel}?> FindByInvoiceIdAsync(InvoiceId invoiceId, CancellationToken cancellationToken = default);
    // Task<ModelsPage<{DomainModel}>> GetAllByQueryAsync({EntityName}Query query, CancellationToken cancellationToken = default);
}
```

## Step 4b: Repository Implementation (Infrastructure layer)

Implement the interface in `{EntityName}Repository`. Follow the "Repository Pattern" section of [ef-patterns.md](../dotnet-conventions/ef-patterns.md). Create the mapper in the constructor with `new {EntityName}Mapper()`. It needs no DI registration. Use Find + Update instead of `UpsertAsync`. Before reconciling related rows, load the existing children. An initialized empty list proves nothing about stored rows. Call `SaveChangesAsync` inside each mutation. Callers, including services, must not call it.

## Step 5: Register the Repository and Add the DbSet

In `PersistenceDependencyInjection.cs`:

```csharp
serviceCollection.AddScoped<I{EntityName}Repository, {EntityName}Repository>();
```

In `{ServiceName}DbContext`:

```csharp
public DbSet<{EntityName}Entity> {EntityName}s => Set<{EntityName}Entity>();
```

## Step 6: Application Service (Optional)

For simple CRUD, inject the repository directly into callers. Create a service only for one of these jobs:

- Orchestrate several repositories or external clients
- Add business validation across entities
- Coordinate background tasks with sessions

If you need one, implement `I{Entity}Service` in a public sealed `{Entity}Service` and register it in DI. Inject `ILogger<{Entity}Service>` and `I{Entity}Repository` through the constructor. Guard both with `ThrowIfNull()`, and keep them in readonly fields.

## Step 7: Build, Then Add a Migration

1. Build the changed projects with `dotnet build` (see `dev-essentials:dotnet-build-test`). If the build fails, fix the errors and build again.
2. Find the database provider that the app uses in production. A repo can pick the provider by configuration, for example Cosmos DB in production and SQLite or InMemory in tests. Only the production provider counts. If the production provider is not clear, ask the user.
3. If the production provider is relational (for example, SQL Server or PostgreSQL), add a migration with the [add-migration](../add-migration/SKILL.md) skill. Its table chooses the migration system. A new `DbSet` has no table until a migration creates it, so the first query fails without the migration. A document database (for example, Cosmos DB) has no schema, so a new entity needs no migration there.

## Tests

Write these tests with the [create-tests](../create-tests/SKILL.md) skill:

- Repository: integration tests of CRUD against the test database providers of the project, for example SQLite, the EF Core in-memory provider or the Cosmos DB emulator
- Mapper with custom logic: unit tests of the conversions in both directions
- Service: unit tests of business logic, validation and orchestration with mocked repositories
