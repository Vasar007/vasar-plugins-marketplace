---
type: regex
pattern: 'public static string Normalize\(string sku\)\n    \{\n        ArgumentException\.ThrowIfNullOrWhiteSpace\(sku\)\x3b\n        return sku\.Trim\(\)\.ToUpperInvariant\(\)\x3b\n    \}\n\}\n$'
target: { source: file, path: src/Inventory/SkuFormatter.cs }
---
