param([string]$Python)

$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or $env:WSL_INTEROP -or $env:WSL_DISTRO_NAME) {
    throw 'Use an interactive Windows desktop.'
}
$info = if ($Python -match '^[A-Za-z]:[\\/]' -and (Test-Path -LiteralPath $Python -PathType Leaf)) {
    (Get-Item -LiteralPath $Python).VersionInfo
}
# The py launcher has the same product name. Only the interpreter has this internal name.
if ($info.ProductName -ne 'Python' -or $info.InternalName -ne 'Python Console') {
    throw 'Pass the full path of python.exe of an installed Python. Do not use a launcher, an alias or a venv.'
}
& $Python -I -B "$PSScriptRoot\setup.py" @args
exit $LASTEXITCODE
