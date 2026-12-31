---
name: handle-sensitive-data
description: Keep credentials, secrets, and PII out of logs and out of the string form and the serialized form of objects in .NET code. Serialized forms include JSON in logs, API responses, caches, and messages.
when_to_use: Use it for "handle credentials", "sensitive information", "password handling", or "mask a secret in JSON".
---

# Handle Sensitive Data

Keep sensitive data out of logs, debugging output, `ToString()` and serialized output such as JSON.

The templates use the private shared framework of the `MyApp.Framework` namespaces. If the repo does not use it, follow the closest existing code of the repo.

## What is Sensitive Information?

Sensitive:

- Credentials: passwords, secret keys, API tokens, access keys
- Private cryptographic material: private keys, certificates with private data, signing keys
- Session tokens, OAuth tokens and refresh tokens
- Personal data (PII) that the operation does not need

Usually safe to log:

- Public identifiers: resource IDs, tenant IDs, region names
- Metadata: usernames without passwords, instance IDs, timestamps
- System state: status codes, operation types, version numbers

A username can be sensitive too. An internal account name can reveal the structure of the organization. GDPR, HIPAA or the security policy of the organization can also protect it. Then erase it like a password.

## Questions for the User

If the lists above do not settle whether specific data is sensitive, ask the user before you implement. Ask about these points:

1. Which data is sensitive in the domain? Some GUIDs and IDs are public, and others are security-critical tokens.
2. Which compliance rules apply (GDPR, HIPAA, SOC2, PCI-DSS), and which policies for retention and logging?
3. Who sees the logs? Support teams can have access to production logs. Development logs can have fewer restrictions.
4. How much detail does debugging need? Too much erasing makes it harder, and too little creates a security risk.
5. Where does serialized data go? A cache or a message that needs the value back needs encryption or a reference. Which encryption API or secret store does the project use?

## The Golden Rule

| Operation | Sensitive data | Reason |
| --- | --- | --- |
| `ToString()` | Never. Use the placeholder. | The output can go to a log, a debugger or another system. |
| `Equals()`, `GetHashCode()` | Allowed and needed. | Equal credentials must be equal and work as dictionary keys. Use the same fields and comparers in both. Never log or show the results. |
| Logging (`ILogger`, `ISessionLogRepository`) | Never. | Logs are persistent, searchable and shared. |
| Serialization (JSON in logs, API responses, caches, and messages) | Never. Mask it, leave it out, or encrypt it. | A serializer reads the public properties. It does not call `ToString()`. |

## Erasing Sensitive Data in ToString()

Write `Constants.DefaultErasedPlaceholder` from `MyApp.Framework.Constants` in place of each sensitive value. Keep the public parts for debugging. Examples are a username that is not sensitive, the thumbprint of a certificate, and the server and database of a connection string.

### Example: Domain Model with Credentials

```csharp
using System.ComponentModel.DataAnnotations;
using System.Text;
using MyApp.Framework.Assertions;
using MyApp.Framework.Basic;
using MyApp.Framework.Constants;

namespace MyApp.Domain.Authentication;

/// <summary>
/// Represents user credentials for authentication.
/// </summary>
public sealed record UserCredentials : IStaticEquatable<UserCredentials>
{
    private static StringComparer DefaultStringComparer => StringComparer.Ordinal;
    private static String DefaultErasedPlaceholder => Constants.DefaultErasedPlaceholder;

    [Required]
    public String UserName { get; init; }

    [Required]
    public String Password { get; init; }

    public UserCredentials(String userName, String password)
    {
        UserName = userName.ThrowIfNullOrWhiteSpace();
        Password = password.ThrowIfNullOrWhiteSpace();
    }

    public Boolean Equals(UserCredentials? other)
    {
        if (other is null) return false;
        if (ReferenceEquals(this, other)) return true;

        return DefaultStringComparer.Equals(UserName, other.UserName)
            && DefaultStringComparer.Equals(Password, other.Password);
    }

    public override Int32 GetHashCode()
    {
        var hashCode = new HashCode();
        hashCode.Add(UserName, DefaultStringComparer);
        hashCode.Add(Password, DefaultStringComparer);
        return hashCode.ToHashCode();
    }

    public override String ToString()
    {
        var sb = new StringBuilder(capacity: 256)
            .Append(nameof(UserCredentials))
            .Append(" {")
            .Append(" UserName = ").Append(UserName)
            .Append(", Password = ").Append(DefaultErasedPlaceholder)  // Erased!
            .Append(" }");

        return sb.ToString();
    }
}
```

### Example: Primitive Wrapper with Secret

```csharp
using System.ComponentModel.DataAnnotations;
using MyApp.Framework.Assertions;
using MyApp.Framework.Basic.Wrappers;
using MyApp.Framework.Constants;

namespace MyApp.Domain.Security;

/// <summary>
/// Represents a strongly-typed API secret token.
/// </summary>
public readonly record struct ApiSecretToken : IStringWrapper<ApiSecretToken>
{
    private static StringComparer DefaultStringComparer => StringComparer.Ordinal;
    private static String DefaultErasedPlaceholder => Constants.DefaultErasedPlaceholder;

    private readonly String? _value;
    public static ApiSecretToken Empty { get; } = new();

    [Required]
    public String Value
    {
        get => _value ?? String.Empty;
        init => _value = value == String.Empty ? String.Empty : value.ThrowIfNullOrWhiteSpace();
    }

    public Boolean IsEmpty => this == Empty;

    public ApiSecretToken() { _value = String.Empty; }
    private ApiSecretToken(String value) { _value = value.ThrowIfNullOrWhiteSpace(); }

    public static ApiSecretToken FromValue(String value) => new(value);

    public Boolean Equals(ApiSecretToken other) => DefaultStringComparer.Equals(Value, other.Value);

    public override Int32 GetHashCode() => DefaultStringComparer.GetHashCode(Value);

    public override String ToString()
    {
        return DefaultErasedPlaceholder;
    }
}
```

## Erasing Sensitive Data in Serialized Output

A serializer turns an object into text, for example JSON. Code serializes objects for logs, API responses, caches, and messages. A serializer does not call `ToString()`. It reads the public properties. So the `ToString()` override above does not protect the JSON form. Without more code, `System.Text.Json` writes `ApiSecretToken.FromValue("s3cr3t")` as `{"Value":"s3cr3t","IsEmpty":false}`.

The raw value must never go into serialized output. Mask it, leave it out, or encrypt it. The table in "Mask, Leave Out, or Encrypt" below says which one to use.

### Example: JSON Converter for a Secret Wrapper

This example uses `System.Text.Json`, the JSON serializer that ships with .NET. ASP.NET Core uses it for JSON responses by default. If the project uses another serializer, add the same mask to that serializer.

Give each secret wrapper type a JSON converter that writes `DefaultErasedPlaceholder`. See [references/serialized-output.md](references/serialized-output.md).

**Key points:**

- `Write()` writes the placeholder, never the value
- `Read()` throws `NotSupportedException`, because the placeholder is not the value. A silent read gives a wrong token.
- `[JsonConverter]` on the type applies everywhere the serializer finds the type. A converter in `JsonSerializerOptions.Converters` or a `[JsonConverter]` on a property wins over it. Do not register another converter for the type.

A team that keeps the Domain layer free of serializer attributes can skip `[JsonConverter]` on the type. It can add the converter to `JsonSerializerOptions.Converters` at the composition root instead.

When the serializer reads JSON, the converter also applies. So each read of JSON that holds the wrapper type fails with the exception of `Read()`. Examples are the request model of an API, an inbound message, and a file that the code reads with `System.Text.Json`. Use a plain `String` only at the input boundary for this conversion. Immediately map the input to its wrapper. The converter masks output only. Do not log or serialize the inbound model.

### Models with a Secret in a Plain String

If a model holds a secret in a plain `String` property, for example `UserCredentials.Password`, put `[JsonIgnore]` on the property. The serializer then leaves out the property. Do not put `[JsonIgnore]` on the secret of an inbound model. `[JsonIgnore]` also stops the read, so the model gets no secret. On .NET 10 and later, `[JsonIgnore(Condition = JsonIgnoreCondition.WhenWriting)]` is an exception: it leaves the property out of the output and still reads it. A better fix is a wrapper type for the secret with a converter as above.

If you cannot change the type, for example a generated model, add a modifier to `DefaultJsonTypeInfoResolver.Modifiers` in the serializer options. The modifier removes the property from `JsonTypeInfo.Properties`.

### Mask, Leave Out, or Encrypt

| Destination | Needs the value back? | What to do |
| --- | --- | --- |
| Logs | No | Do not log the object. If a log call writes the object as JSON with `System.Text.Json`, the converter writes the placeholder. |
| API responses | No | Leave out the secret. The response model has no field for it. If the client must know that a value exists, send the placeholder. |
| Caches | Yes | Encrypt the value, or do not cache it. |
| Messages, for example queue messages and events | Yes | Send a reference to the secret, for example its name in the secret store. Or encrypt the value. |

A mask breaks the round trip. If a cache or a message must give the value back, do not serialize the wrapper type. Map it to a storage model that holds the encrypted value in a `String` property. Use the encryption API of the project, for example the ASP.NET Core Data Protection API (`IDataProtector.Protect()` and `IDataProtector.Unprotect()`). If you do not know which encryption API or secret store the project uses, ask the user.

Some logging libraries build a structure from the properties of an object and do not use the converter. An example is the `@` operator of Serilog. Do not pass an object with sensitive data to such a call. The `[LogProperties]` attribute of the .NET logging extensions logs each public property of an object. By default, it calls `ToString()` on each property, so a property of a wrapper type keeps its placeholder. These cases still log the raw value:

- A plain `String` property logs its value as it is. Put `[LogPropertyIgnore]` on the property, or use a wrapper type.
- `[LogProperties]` on a parameter of a wrapper type logs the public `Value` property of the wrapper. Do not put `[LogProperties]` on a wrapper type.
- With `Transitive = true`, the attribute expands the properties of nested objects. Then it can log the `Value` property of a wrapper type. Keep the default `Transitive = false` for an object that holds a secret.

## Never Log Sensitive Data

These rules hold for session logs and runtime logs:

```csharp
// ❌ NEVER log credentials, keys or tokens
_logger.LogInformation("Authenticating user {Username} with password {Password}", username, password);

// ✅ Log the attempt or the connection without the secret
_logger.LogInformation("Authentication attempt for user {Username}", username);
_logger.LogDebug("Connecting to {ApiEndpoint} with authentication", apiEndpoint);
```

Give a string resource for a log message no placeholder for sensitive data.

## Build

Run `dotnet build` on changed projects (see `dev-essentials:dotnet-build-test`). Fix and rebuild until success. Stop and report the latest errors after three failed fixes or immediately for errors outside the changed code. Always report the last build’s result line.

## Tests and Documentation

- Test that `ToString()` does not show the sensitive data.
- Test that the JSON of each wrapper type with a secret holds only the placeholder.
- Warn about the sensitive data in the documentation of the type.

For the conventions, see [create-tests](../create-tests/SKILL.md), [create-domain-model](../create-domain-model/SKILL.md), [create-primitive-wrapper](../create-primitive-wrapper/SKILL.md) and [add-session-logging](../add-session-logging/SKILL.md).
