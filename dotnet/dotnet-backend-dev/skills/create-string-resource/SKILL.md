---
name: create-string-resource
description: Add a user-facing .NET string to the .resx string resource file of the project, with the [TBD] prefix.
when_to_use: Use it for "add string resource", "user-facing message", "session log message", or "localized string".
---

# Create String Resource

The templates use the private shared framework of the `MyApp.Framework` namespaces. If the repo does not use it, follow the closest existing code of the repo.

Put every user-facing string in `src/{ProjectName}.Resources/Properties/StringResources.resx`: session log messages, exception messages shown to users, API responses and validation errors.

## Adding Entries

```xml
<data name="StoreOnboardingStartedMessage" xml:space="preserve">
  <value>[TBD] Store onboarding started.</value>
</data>
<data name="StoreOnboardingContextMessage" xml:space="preserve">
  <value>[TBD] Onboarding context: store [{0}] ({1}), warehouse [{2}], plan [{3}].</value>
</data>
```

- Start each new value with `[TBD]`. The prefix marks text that analysts and technical writers must still review. Never remove it yourself. Analysts remove it after their review.
- Name the entry in CamelCase as `{DomainModel}{Feature}{Action}Message`, for example `OrderShipmentStartedMessage`, `NotFoundStoreMessage` or `InvalidOrganizationIdMessage`. Do not add a `SessionLog_` prefix.
- Put an ID or another value in square brackets, `[{0}]`, never in single quotes. A name that follows its ID goes in parentheses, `({1})`.

## Usage in Code

Read a string without placeholders directly from the generated class. For placeholders, pass the result of `SafeFormat` to the caller or session log. Put `);` on its own line, aligned with the start of the statement.

```csharp
using {ProjectNamespace}.Resources.Properties;
using MyApp.Framework.Basic.Strings;

// ✅ Good - StringResources with SafeFormat
await _sessionLogRepository.CreateInformationAsync(
    sessionId,
    StringResources.StoreOnboardingContextMessage.SafeFormat(
        storeId,
        storeName,
        warehouseId,
        planId
    ),
    cancellationToken: cancellationToken
);
```

Runtime logs (`ILogger`) never use `StringResources` or string interpolation. They use structured placeholders:

```csharp
_logger.LogInformation(
    "Starting onboarding for store {StoreId} ({StoreName})",
    storeId,
    storeName
);
```

## Regenerating StringResources Class

First read the `EmbeddedResource` item of `StringResources.resx` in the `.csproj` file. The generator `MSBuild:Compile` means that the build writes the class. `StronglyTypedClassName`, `StronglyTypedNamespace` and `StronglyTypedFileName` give its name, its namespace and its file, for example `Properties\StringResources.Designer.cs`.

Then build the project with `dotnet build`, and make sure that the generated file contains the new property. Do not run `resgen`, `PublicResXFileCodeGenerator`, or any other tool directly.

If the build fails, fix the errors and build again (see `dev-essentials:dotnet-build-test`). Repeat until the build passes. After three failed fix attempts, or for an error outside the changed code, stop and report the last errors. Report the result line of the last build. Do not edit `StringResources.Designer.cs` to fix an error. If an error names a member that a generated file lacks, `StringResources.resx` lacks the entry, or the generator did not run. Add a missing entry to `StringResources.resx`. Do not change the calling code for such an error. If the build does not update the file, follow the [stop-and-ask rule](#if-values-dont-appear) in the next section.

### If Values Don't Appear

If new string resources do not appear after the build, keep the calling code intact:

1. **Stop**. Do not edit `StringResources.Designer.cs`. The next generation overwrites it.
2. **Stop**. Do not run `resgen` or any other resource generation tool directly.
3. **ASK the user** to regenerate the file (for example, with Visual Studio or another tool).
