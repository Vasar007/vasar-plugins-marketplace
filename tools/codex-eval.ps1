# Dot-source this file from a user profile. The native application stays on PATH.
if (-not (Get-Command codex.exe -CommandType Application -ErrorAction SilentlyContinue)) {
    return
}
function global:codex {
    if ($args.Count -ge 2 -and $args[0] -ceq 'plugin' -and $args[1] -ceq 'eval') {
        $evalArguments = @($args | Select-Object -Skip 2)
        & python.exe -I -B (Join-Path $PSScriptRoot 'codex_eval.py') @evalArguments
    }
    elseif ($MyInvocation.ExpectingInput) {
        $input | & codex.exe @args
    }
    else {
        & codex.exe @args
    }
}
