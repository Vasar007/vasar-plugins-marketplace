param([string]$Python)

$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or $env:WSL_INTEROP -or $env:WSL_DISTRO_NAME) {
    throw 'Use an interactive Windows desktop.'
}
if ($Python -notmatch '^[A-Za-z]:[\\/]' -or !(Test-Path -LiteralPath $Python -PathType Leaf) -or
    (Get-Item -LiteralPath $Python).VersionInfo.ProductName -ne 'Python') {
    throw 'Pass the full path of an installed Python interpreter. Do not use a launcher.'
}
& $Python -I -B "$PSScriptRoot\setup.py" @args
exit $LASTEXITCODE
