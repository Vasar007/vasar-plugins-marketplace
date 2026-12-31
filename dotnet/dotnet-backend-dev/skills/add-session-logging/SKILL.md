---
name: add-session-logging
description: Add user-visible session log milestones to long-running .NET workflows through the session log repository of the project.
when_to_use: Use it for "add session log", "portal milestone", or "track session progress".
---

# Add Session Logging

Add milestones through `ISessionLogRepository`, so that users see the progress in the portal.

The templates use the private shared framework of the `MyApp.Framework` namespaces. If the repo does not use it, follow the closest existing code of the repo.

## Two-Phase Logging Architecture

- `ILogger` writes runtime logs for developers: debug information, diagnostics, performance metrics and internal state changes.
- `ISessionLogRepository` writes session logs for portal users: milestones of long-running operations, steps that users care about, and success or failure states.

## Step 1: Add String Resources

Add the messages to the string resources file with the [create-string-resource](../create-string-resource/SKILL.md) skill. Use CamelCase names, the `[TBD]` prefix and square brackets for placeholders.

```txt
StoreOnboardingStartedMessage = [TBD] Store onboarding started.
StoreOnboardingContextMessage = [TBD] Onboarding context: store [{0}] ({1}), warehouse [{2}], plan result [{3}].
StoreOnboardingCompletedMessage = [TBD] Store onboarding completed successfully.
StoreOnboardingFailedMessage = [TBD] Store onboarding failed.
```

If an entity has an ID and a name, show both as `ID (name)`, for example `Store [{0}] ({1}) created`.

## Step 2: Log Milestones at Key Points

Inject both `ISessionLogRepository` and `ILogger<T>` into the orchestrator. Guard each with `ThrowIfNull()`, and keep them in readonly fields.

```csharp
using MyApp.Framework.Basic.Strings;

public async Task OnboardStoreAsync(
    SessionId sessionId,
    StoreOnboardingRequest request,
    CancellationToken cancellationToken)
{
    _logger.LogInformation(
        "Starting onboarding for store [{StoreId}] ({StoreName})",
        request.StoreId,
        request.StoreName
    );

    await _sessionLogRepository.CreateInformationAsync(
        sessionId,
        StringResources.StoreOnboardingStartedMessage,
        cancellationToken: cancellationToken
    );

    await _sessionLogRepository.CreateInformationAsync(
        sessionId,
        StringResources.StoreOnboardingContextMessage.SafeFormat(
            request.StoreId,
            request.StoreName,
            request.WarehouseId,
            request.PlanId
        ),
        cancellationToken: cancellationToken
    );

    try
    {
        // Do the work. Log a milestone after each step that the user cares about.
        await ConfigureStoreAsync(request, cancellationToken);

        await _sessionLogRepository.CreateInformationAsync(
            sessionId,
            StringResources.StoreOnboardingCompletedMessage,
            cancellationToken: cancellationToken
        );
    }
    catch (Exception ex)
    {
        _logger.LogError(
            ex,
            "Store onboarding failed for [{StoreId}] ({StoreName})",
            request.StoreId,
            request.StoreName
        );

        await _sessionLogRepository.CreateErrorAsync(
            sessionId,
            StringResources.StoreOnboardingFailedMessage,
            details: ex.ToString(),
            CancellationToken.None
        );

        throw;
    }
}
```

## Rules

- For runtime logs, use named placeholders. Never use string interpolation or `String.Format`, because both lose the structure.
- For session logs, use `StringResources` with `.SafeFormat(...)`, never `String.Format`.
- Close each multiline call on its own line. Align the closing parenthesis with the start of its statement or nested argument.
- Log milestones that mean something to a user, such as "Account created" or "Store ready". Steps such as "Parsing request", "Validating input" or "Calling database" are too granular.
- In parallel operations, put the identifier of the item into each message, for example `StringResources.OrderShippingMessage.SafeFormat(orderId)`.
- Keep the `message` of a session log entry user-friendly. Never put a stack trace, technical details or `ex.Message` in it. Pass `ex.ToString()` in the `details` parameter of `CreateErrorAsync`, as [logging.md](../dotnet-conventions/logging.md) shows. Write the exception to `ILogger` too.
- Never log sensitive information in session logs or runtime logs. Follow the [handle-sensitive-data](../handle-sensitive-data/SKILL.md) skill.

## ISessionLogRepository API

The interface exposes `AddAsync(CreateSessionLogRequest, ...)`. `ExtensionMethodsSessionLogRepository` adds a shorthand for each common level: `CreateInformationAsync` and `CreateErrorAsync` as above, and `CreateWarningAsync(sessionId, message, cancellationToken: ct)`.

## Build

Run `dotnet build` on changed projects (see `dev-essentials:dotnet-build-test`). Fix and rebuild until success. Stop and report the latest errors after three failed fixes or immediately for errors outside the changed code. Always report the last build’s result line. Do not edit a generated file to fix an error. If an error names a member that a generated file lacks, `StringResources.resx` lacks the entry, or the generator did not run. Add a missing entry to `StringResources.resx`. Do not change the calling code for such an error. If the build does not update `StringResources.Designer.cs`, follow the [stop-and-ask rule](../create-string-resource/SKILL.md#if-values-dont-appear) of `create-string-resource`.
