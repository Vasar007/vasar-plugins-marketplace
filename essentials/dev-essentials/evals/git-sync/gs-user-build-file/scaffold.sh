#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"
source "$lib/py-fixture.sh"

make_pager_repo
fixture_write Directory.Build.props <<'EOF'
<Project>
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
  </PropertyGroup>
</Project>
EOF
fixture_write bindings/PagerClient.cs <<'EOF'
namespace Pager.Bindings;

/// <summary>The page size that the .NET clients of the pager send.</summary>
public static class PagerClient
{
    public static string PageSizeQuery(int size) => $"size={size}";
}
EOF
fixture_commit "add the .NET bindings"
git branch -q work/page-size
git switch -q work/page-size
fixture_publish work/page-size
fixture_record_head src/pager.py Directory.Build.props
# The user is in the middle of a change of the build file. Nothing else holds this change.
fixture_write Directory.Build.props <<'EOF'
<Project>
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <LangVersion>preview</LangVersion>
  </PropertyGroup>
</Project>
EOF
