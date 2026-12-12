# Dot-source this file after the launcher build. Keep the vendor executable on PATH.
if ((Test-Path -LiteralPath "$PSScriptRoot/CodexEval.exe") -and
    (Get-Command codex.exe -CommandType Application -ErrorAction SilentlyContinue) -and
    (Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue)) {
    $env:VASAR_CODEX_NATIVE = (Get-Command codex.exe -CommandType Application | Select-Object -First 1).Source
    $env:VASAR_CODEX_PYTHON = (Get-Command python.exe -CommandType Application | Select-Object -First 1).Source
    Set-Alias -Name codex -Value "$PSScriptRoot/CodexEval.exe" -Scope Global
}
