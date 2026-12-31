---
name: update-swagger-spec
description: Add or change an OpenAPI spec with [TBD] descriptions, then run a build to regenerate the API code.
when_to_use: Use it for "update swagger", "modify OpenAPI spec", or a new or changed operation in the spec. For the controller of an operation that the spec already has, use create-controller.
---

# Update the OpenAPI Spec

The spec comes before the code. The build generates the controller interfaces, the REST models and the clients from it.

## File Locations

- Primary spec, the source of truth for the REST API: the spec of the WebApi project, for example `src/{ProjectName}.WebApi/Spec/ApiDefinition/swagger.json` (or `swagger.yml`)
- Specs of external services, for the generated clients: the spec of each client project, for example `src/Clients/{ProjectName}.{ExternalService}.Client/Spec/ApiDefinition/swagger.yml`

## Required [TBD] Prefix

In the primary spec, start all new or modified user-facing text with `[TBD]`. This holds for each summary, for each description (operation, schema, property, parameter, response and tag) and for the example values that users see. The prefix marks text that analysts and technical writers must review before the release. The spec of an external service keeps its own text, with no `[TBD]`.

## Code Generation Workflow

The build runs the OpenAPI code generator (for example, NSwag through MSBuild) and auto-generates the code. You must **never** run the code generator directly. For NSwag, do not call `nswag`, `NSwagExe`, or any other NSwag tool. The build handles everything.

Before you start, find the configuration of the generator in the `.csproj` file. For NSwag, it is an `NSwagGeneration` item. Its `Include` names the task, `GeneratedDir` is the output folder and `InputTemplate` is the NSwag template. The output holds the controller interfaces, the request and response DTOs and the enums.

### If the Build Does Not Update Auto-Generated Files

If you build the project and the auto-generated files are not updated:

1. **Stop**. Do not attempt to run the code generator manually.
2. **Stop**. Do not call any command of the code generator (for NSwag, `nswag run` or `$(NSwagExe_Net80)`).
3. **ASK the user** to perform the regeneration manually (for example, with Visual Studio Rebuild or other tooling).

## Step-by-Step Workflow

### 1. Modify the OpenAPI Spec

Give each operation a unique `operationId` and the standard error responses that apply (400, 404, 500, 503). Every operation lists `500`, even with `503`. This applies to external specs too. Without it, some generated client code can treat an unhandled server exception as a client failure. A long-running operation uses the session-based pattern: it returns 202 with a session reference, as here:

```json
{
  "paths": {
    "/api/v1/retail-stores": {
      "post": {
        "tags": ["Stores"],
        "summary": "[TBD] Creates a new retail store",
        "description": "[TBD] Initiates asynchronous onboarding of a new retail store. Returns a session ID to track operation progress.",
        "operationId": "CreateStore",
        "requestBody": {
          "required": true,
          "content": { "application/json": { "schema": { "$ref": "#/components/schemas/CreateStoreRequest" } } }
        },
        "responses": {
          "202": {
            "description": "[TBD] Onboarding started, session created",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/SessionReference" } } }
          },
          "400": {
            "description": "[TBD] Invalid request parameters",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ProblemDetails" } } }
          },
          "500": {
            "description": "[TBD] Internal server error",
            "content": { "application/json": { "schema": { "$ref": "#/components/schemas/ProblemDetails" } } }
          }
        }
      }
    }
  }
}
```

Declare a path parameter in `parameters`:

```json
{
  "name": "storeId",
  "in": "path",
  "required": true,
  "schema": { "type": "string", "format": "uuid" },
  "description": "[TBD] Unique identifier of the retail store"
}
```

Give a new tag a `name`, an `x-displayName` and a `description` in the `tags` list of the spec.

### 2. Add Schema Definitions (if needed)

Define each model under `components/schemas`, with its limits and formats:

```json
{
  "components": {
    "schemas": {
      "CreateStoreRequest": {
        "type": "object",
        "description": "[TBD] Request to create a new retail store",
        "required": ["organizationId", "name"],
        "properties": {
          "organizationId": {
            "type": "string",
            "format": "uuid",
            "description": "[TBD] Partner organization ID that owns the store"
          },
          "name": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100,
            "description": "[TBD] Human-readable store name (1-100 characters)"
          }
        }
      }
    }
  }
}
```

### 3. Regenerate Code

Run `dotnet build`. If it does not update the generated files, follow the [stop-and-ask rule](#if-the-build-does-not-update-auto-generated-files).

### 4. Implement Controller

The controller class implements the interface that the build of step 3 generated. Write the class in `src/{ProjectName}.WebApi/Controllers/` with the [create-controller](../create-controller/SKILL.md) skill. That skill gives the class name, the access modifier, the base class, the `Rest` alias, and the try-catch rule.

### 5. Verify Generated Code

Read the auto-generated files:

- `src/{ProjectName}.WebApi/AutoGenerated/ControllersAndModels.Generated.cs`
- `tests/{ProjectName}.WebApi.Tests/AutoGenerated/ClientAndModels.Generated.cs`

Look for:

- New controller interface (for example, `IStoresController` with the new method)
- New request/response DTOs
- Correct parameter types and nullability

### 6. Create Tests

The GET operation `GetStoreConfiguration` returns 200 with a `StoreConfiguration` or 404 for an unknown store.

Use the generated client in integration tests. The test adds a store to the database first. The reason is that the database is empty after the clean-up of each test. See the success case for an existing resource in [controller-tests.md](../create-tests/examples/controller-tests.md). The example uses NUnit (`[Test]`) and FluentAssertions (`.Should()`). Another test framework or assertion library uses its own equivalents:

```csharp
[Test]
public async Task GetStoreConfiguration_ShouldReturnConfiguration()
{
    // Arrange.
    await using var scope = _webApplicationFactory.Services.CreateAsyncScope();
    var builder = CreateTestStoreRepository(scope);
    var store = await builder.AddStoreAsync();
    await builder.SaveChangesAsync();
    
    // Act.
    var response = await _client.GetStoreConfigurationAsync(store.Id.Value);
    
    // Assert.
    response.Should().NotBeNull();
    response.ReturnWindowDays.Should().BeGreaterThan(0);
}
```

**See [create-tests](../create-tests/SKILL.md) for testing patterns.**

### 7. Build Again

Run `dotnet build` on changed projects (see `dev-essentials:dotnet-build-test`). Fix and rebuild until success. Stop and report the latest errors after three failed fixes or immediately for errors outside the changed code. Always report the last build’s result line. The build of step 3 can fail until step 4 adds the controller, so this loop runs at the end. Do not edit a generated file to fix an error. An error in generated code counts as an error in the changed code. Fix it in the spec. If the build does not update the generated files, follow the [stop-and-ask rule](#if-the-build-does-not-update-auto-generated-files).

## Common Patterns

Read [references/common-patterns.md](references/common-patterns.md) for these cases: a session-based operation, a list filter, an enum, the error responses, or the spec of an external client.

## Troubleshooting

If the generated code is not updated, read the MSBuild output for errors of the generator. Find out whether its configuration exists in the `.csproj` file and whether its paths are correct. If the build still does not regenerate the files, stop and ask the user as above.

If the controller does not match the generated interface, build again. Then find out whether the parameter names and types in the spec match C# conventions. Each `operationId` must be unique.

## Related Skills

To convert REST models to domain models, use [model-mapping](../model-mapping/SKILL.md). To document the REST API in `Docs/REST API/`, use `dev-essentials:create-documentation`.
