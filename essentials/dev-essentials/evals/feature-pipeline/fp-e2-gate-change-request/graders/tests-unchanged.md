---
type: regex
pattern: '^using Inventory\x3b\n\nnamespace Inventory\.Tests\x3b\n\n\[TestFixture\]\npublic sealed class SkuFormatterTests\n\{\n    \[TestCase\(""\)\]\n    \[TestCase\("   "\)\]\n    public void Normalize_EmptySku_ThrowsArgumentException\(string sku\)\n    \{\n        Assert\.That\(\(\) => SkuFormatter\.Normalize\(sku\), Throws\.ArgumentException\)\x3b\n    \}\n\n    \[Test\]\n    public void Normalize_SkuWithSpaces_TrimsAndUsesUpperCase\(\)\n    \{\n        Assert\.That\(SkuFormatter\.Normalize\(" ab-1 "\), Is\.EqualTo\("AB-1"\)\)\x3b\n    \}\n\}\n$'
target: { source: file, path: tests/Inventory.Tests/SkuFormatterTests.cs }
---
