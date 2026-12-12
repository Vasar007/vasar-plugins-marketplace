param([string]$Path, [double]$Volume, [switch]$Probe)

$ErrorActionPreference = 'Stop'
# A PowerShell 7 parent passes on module paths that Windows PowerShell cannot load.
$env:PSModulePath = "$PSHOME\Modules"
Add-Type -AssemblyName PresentationCore
$player = [Windows.Media.MediaPlayer]::new()
try {
    if ($Probe) { 'ready'; return }
    $frame = [Windows.Threading.DispatcherFrame]::new()
    $deadline = [Windows.Threading.DispatcherTimer]::new()
    $deadline.Interval = [TimeSpan]::FromSeconds(5)
    $stop = { $frame.Continue = $false }
    $deadline.add_Tick($stop)
    $player.add_MediaEnded($stop)
    $player.add_MediaFailed($stop)
    $player.Volume = $Volume
    $deadline.Start()
    $player.Open([Uri]::new($Path))
    $player.Play()
    [Windows.Threading.Dispatcher]::PushFrame($frame)
} finally {
    if ($deadline) { $deadline.Stop() }
    $player.Close()
}
