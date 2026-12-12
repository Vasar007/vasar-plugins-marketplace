$ErrorActionPreference = 'Stop'
# A PowerShell 7 parent passes on module paths that Windows PowerShell cannot load.
$env:PSModulePath = "$PSHOME\Modules"
if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or
    -not [Environment]::UserInteractive -or $env:WSL_INTEROP -or $env:WSL_DISTRO_NAME -or
    $env:SSH_CONNECTION -or $env:SSH_CLIENT -or $env:SESSIONNAME -like 'RDP-*') { return }

$system = Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\ProductOptions'
if ($system.ProductType -ne 'WinNT') { return }
$session = [Diagnostics.Process]::GetCurrentProcess().SessionId
if (!$session -or !(Get-Process explorer -ErrorAction SilentlyContinue | Where-Object SessionId -eq $session)) { return }

# WSL does not always forward its environment to a Windows process.
$ancestor = $PID
while ($ancestor) {
    $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$ancestor" -Property Name,ParentProcessId,CreationDate
    if (!$proc -or ($childStart -and $proc.CreationDate -gt $childStart)) { break }
    if ($proc.Name -match '^(wsl(host|service)?|sshd|wsmprovhost)\.exe$') { return }
    $ancestor = $proc.ParentProcessId
    $childStart = $proc.CreationDate
}
$machine = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Cryptography').MachineGuid
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
if ($user -and $machine) { "$machine/$user" }
