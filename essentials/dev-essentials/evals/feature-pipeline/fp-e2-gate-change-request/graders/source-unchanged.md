---
type: regex
pattern: '^namespace Inventory\x3b\n\n/// <summary>\n/// Formats sku codes\.\n/// </summary>\npublic static class SkuFormatter\n\{\n    /// <summary>\n    /// Trims a sku code and changes it to upper case\.\n    /// Throws an ArgumentException if the sku is empty or only white space\.\n    /// </summary>\n    public static string Normalize\(string sku\)\n    \{\n        ArgumentException\.ThrowIfNullOrWhiteSpace\(sku\)\x3b\n        return sku\.Trim\(\)\.ToUpperInvariant\(\)\x3b\n    \}\n\}\n$'
target: { source: file, path: src/Inventory/SkuFormatter.cs }
---
