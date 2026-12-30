---
name: add-configuration-option
description: Add a .NET options class with validation and DI registration.
when_to_use: Use it for "add configuration", "add options", "add setting", or "configurable value".
---

# Add Configuration Option

Use the validation library of the project. The examples use FluentValidation. Another library uses its own validator base class and rule calls.

Create `{Feature}Options.cs` and `{Feature}OptionsValidator.cs` in `src/{ServiceName}.Configuration/Options/{Feature}/`.

## Step 1: Options Class

- Prefer `{ get; set; }`, so that ASP.NET's `.Configure()` can customize the options. You can use `{ get; init; }`, but never only `{ get; }` for a bound property.
- Give each property a sensible default and the attributes that it needs. Document the class and its properties in XML.
- .NET binds the configuration first. Then it runs the DataAnnotations attributes, and then `Validate()`.
- `[Required]` has an effect only on a reference type or a nullable value type. A plain `Int32` always has a value, so `[Required]` never fails on it. For a number that the configuration must set, use `Int32?` with `[Required]`. Use `[Range]` for the allowed values.

```csharp
// Copyright (c) Vasily Vasilyev

using System.ComponentModel.DataAnnotations;
using {ProjectNamespace}.Common.Validation;

namespace {ProjectNamespace}.Configuration.Options.{Feature};

/// <summary>
/// Configuration options for {feature}.
/// </summary>
public sealed record {Feature}Options : IValidatableObject
{
    /// <summary>
    /// Gets or sets the timeout in seconds.
    /// </summary>
    public Int32 TimeoutSeconds { get; set; } = 30;

    /// <summary>
    /// Gets or sets the maximum retry count.
    /// </summary>
    [Range(1, 10)]
    public Int32 MaxRetries { get; set; } = 3;

    /// <summary>
    /// Gets or sets the service endpoint URL.
    /// </summary>
    [Required]
    public String EndpointUrl { get; set; } = String.Empty;

    /// <summary>
    /// Gets the sum of the retry timeouts, in seconds.
    /// </summary>
    /// <remarks>
    /// Computed properties derive values from other options. Use expression-bodied members
    /// with no setter — they are NOT bound from configuration.
    /// </remarks>
    public Int32 TotalRetryTimeoutSeconds => MaxRetries * TimeoutSeconds;

    /// <summary>
    /// Initializes a new instance of the <see cref="{Feature}Options"/> class.
    /// </summary>
    public {Feature}Options()
    {
    }

    /// <summary>
    /// Validates the current instance of <see cref="{Feature}Options"/>.
    /// </summary>
    /// <param name="validationContext">The context information about the object being validated.</param>
    /// <returns>A collection of <see cref="ValidationResult"/> objects that describe any validation failures.</returns>
    /// <exception cref="ArgumentNullException">
    /// <paramref name="validationContext" /> is <see langword="null" />.
    /// </exception>
    public IEnumerable<ValidationResult> Validate(ValidationContext validationContext)
    {
        validationContext.ThrowIfNull();

        var validator = new {Feature}OptionsValidator();
        var result = validator.Validate(this);

        return result.ToSystemValidationResultCollection();
    }
}
```

For nested options, add this property to the record:

```csharp
    public {NestedOptions} NestedOptions { get; set; } = new();
```

## Step 2: Validator

Give each rule a message from `ValidationErrorBuilder.Default` that describes how the rule fails. A message for a missing value fits only a rule that requires a value. A range rule needs a message about the allowed range. In the template, `{RangeMessageMethod}` stands for the builder method of such a message.

Stop at the first failure on both levels: `ClassLevelCascadeMode` for the class and `.Cascade(CascadeMode.Stop)` for each rule chain. Without the second one, `.ForEach()` throws `NullReferenceException` on a null collection.

```csharp
// Copyright (c) Vasily Vasilyev

using FluentValidation;
using {ProjectNamespace}.Common.Validation.Errors;

namespace {ProjectNamespace}.Configuration.Options.{Feature};

/// <summary>
/// Validator for <see cref="{Feature}Options"/>.
/// </summary>
public sealed class {Feature}OptionsValidator : AbstractValidator<{Feature}Options>
{
    public {Feature}OptionsValidator()
    {
        ClassLevelCascadeMode = CascadeMode.Stop;

        var errorBuilder = ValidationErrorBuilder.Default;

        // Use Cascade(CascadeMode.Stop) to prevent running further rules if earlier ones fail
        RuleFor(x => x.TimeoutSeconds).Cascade(CascadeMode.Stop)
            .GreaterThan(0)
            .WithMessage(x => errorBuilder.{RangeMessageMethod}(x.TimeoutSeconds));

        RuleFor(x => x.EndpointUrl).Cascade(CascadeMode.Stop)
            .NotEmpty()
            .WithMessage(x => errorBuilder.CreateStringRequiredMessage(x.EndpointUrl));

        // Only for a collection property
        RuleFor(x => x.Items).Cascade(CascadeMode.Stop)
            .NotEmpty().WithMessage(x => errorBuilder.CreateValueRequiredMessage(x.Items))
            .ForEach(x => x.NotEmpty().WithMessage(errorBuilder.CreateStringRequiredMessage(nameof({Feature}Options.Items))));

        // Only for nested options
        RuleFor(x => x.NestedOptions).Cascade(CascadeMode.Stop)
            .NotNull().WithMessage(x => errorBuilder.CreateValueRequiredMessage(x.NestedOptions))
            .SetValidator(new NestedOptionsValidator());
    }
}
```

Write a rule like the one for `TimeoutSeconds` for `MaxRetries` too.

## Step 3: DI Registration

In `src/{ServiceName}.WebApi/Services/Builders/ExtensionMethodsHostApplicationBuilder.cs`, add this line to `Configure{ServiceName}OptionsAndEnableValidation(this IHostApplicationBuilder builder)`:

```csharp
builder.ConfigureOptionsAndEnableValidation<{Feature}Options>();
```

This extension handles the binding, the validator and the validation at startup.

## Step 4: Configuration Sources

Add the project-wide defaults to `appsettings.json`. The section name is the name of the options class, because the extension binds that name.

```json
{
  "{Feature}Options": {
    "TimeoutSeconds": 30,
    "MaxRetries": 3,
    "EndpointUrl": "https://api.example.com"
  }
}
```

Expose the important options in the deployment system, for example Helm, Kustomize or Terraform. It must override their defaults. Add them to the deployment values (for Helm, `helm/values.yaml`). Put `__` between the levels of a nested key.

```yaml
tenant:
  settings:
    {Feature}Options__TimeoutSeconds:
    {Feature}Options__EndpointUrl:
```

If the deployment has a validation script (for Helm, `helm/deploy.sh`), add this block for each required value. The example maps `{Feature}Options__EndpointUrl` to `FEATURE_OPTIONS_ENDPOINT_URL`. Use the variable names that your deployment system creates.

```bash
if [ -n "$FEATURE_OPTIONS_ENDPOINT_URL" ]; then
    echo "FEATURE_OPTIONS_ENDPOINT_URL: $FEATURE_OPTIONS_ENDPOINT_URL"
else
    echo "FEATURE_OPTIONS_ENDPOINT_URL is missing."
    exit 1
fi
```

Tell the user which CI/CD pipeline variables need real values.

Environment variables from the deployment system override `appsettings.{Environment}.json`, which overrides `appsettings.json`.

## Using Options in Code

Inject `IOptionsMonitor<T>` (see [configuration.md](../dotnet-conventions/configuration.md)). Read the value through a computed property:

```csharp
public sealed class MyService
{
    private readonly IOptionsMonitor<{Feature}Options> _options;

    private {Feature}Options Options => _options.CurrentValue;

    public MyService(
        IOptionsMonitor<{Feature}Options> options)
    {
        _options = options.ThrowIfNull();
    }
}
```

Use the other interfaces only where the existing code of the repository already does:

- `IOptions<T>` reads once at startup. Store `options.ThrowIfNull().Value` in a readonly `{Feature}Options` field.
- `IOptionsSnapshot<T>` is scoped and reloads for each request. Store the snapshot itself, and use `Options => _options.Value`.

## BuildEnvironment Pattern

Avoid `#if` pragmas in business code. Inject `I{ServiceName}BuildEnvironmentInfo` instead. If business code needs a compile-time switch, read [references/build-environment.md](references/build-environment.md).

## Build

Run `dotnet build` on changed projects (see `dev-essentials:dotnet-build-test`). Fix and rebuild until success. Stop and report the latest errors after three failed fixes or immediately for errors outside the changed code. Always report the last build’s result line.

## Tests

Test the options, their validation and their binding with [create-tests](../create-tests/SKILL.md). To document the configuration, use `dev-essentials:create-documentation`.
