param([string]$Client)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

function Test-LocalFile([string]$Path) {
    $item = Get-Item -LiteralPath $Path -Force
    return (!$item.PSIsContainer -and !($item.Attributes -band [IO.FileAttributes]::ReparsePoint))
}

function Invoke-Sound {
    if ($Client -cnotin 'claude', 'codex') { return }
    $identity = & "$PSScriptRoot\desktop.ps1"
    if (!$identity) { return }
    $root = Join-Path $env:LOCALAPPDATA 'desktop-sounds'
    $file = Join-Path $root "$Client.json"
    $state = Get-Content -Raw -Encoding UTF8 -LiteralPath $file | ConvertFrom-Json
    if (!$state.enabled -or $state.identity -cne $identity -or $state.muted -or
        $PSScriptRoot -ne (Join-Path $root "$Client\$($state.version)\scripts")) { return }
    $volume = [double]$state.volume
    if (!($volume -gt 0 -and $volume -le 1)) { return }

    $event = [Console]::In.ReadToEnd() | ConvertFrom-Json
    if ($event.stop_hook_active -or $event.agent_id -or $event.interrupted) { return }
    $name = $event.hook_event_name
    $route = $state.routes.PSObject.Properties | Where-Object Name -CEQ $name
    if (!$route) { return }
    $rule = $route.Value
    if ($rule.field -and $rule.matcher -and $event.($rule.field) -cne $rule.matcher) { return }

    $pack = $state.pack
    if ($pack -notmatch '^[A-Za-z]:\\' -or [IO.DriveInfo]::new($pack.Substring(0, 3)).DriveType -ne 'Fixed') { return }
    $directory = $pack.Substring(0, 3)
    foreach ($part in $pack.Substring(3).Split('\')) {
        if (!$part -or $part -in '.', '..' -or $part.Contains(':')) { return }
        $directory = Join-Path $directory $part
        if ([IO.File]::GetAttributes($directory) -band [IO.FileAttributes]::ReparsePoint) { return }
    }
    $manifest = Join-Path $pack 'pack.json'
    if (!(Test-Path -LiteralPath $manifest)) { $manifest = "$PSScriptRoot\..\references\pack.example.json" }
    if (!(Test-LocalFile $manifest)) { return }
    $files = Get-Content -Raw -Encoding UTF8 -LiteralPath $manifest | ConvertFrom-Json
    $clip = $files.($rule.action)
    if ($clip -isnot [string] -or $clip -notmatch '^[^\\/:*?"<>|\x00-\x1f]+\.(wav|mp3)\z') { return }
    $path = Join-Path $pack $clip
    if (Test-LocalFile $path) { & "$PSScriptRoot\player.ps1" -Path $path -Volume $volume }
}

try { $null = Invoke-Sound } catch { }
[Console]::WriteLine('{}')
exit 0
