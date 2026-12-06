# Collect-Evidence.ps1
# Collects host telemetry and volatile state after a detonation.
# Run inside the analysis VM, then move the archive out through read-only media.

param(
    [string]$OutDir = 'C:\lab\evidence'
)

$ErrorActionPreference = 'Continue'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$dir = Join-Path $OutDir $stamp
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Write-Host "Collecting into $dir"

function Export-EventLog {
    param([string]$LogName, [string]$FileName)
    $log = Get-WinEvent -ListLog $LogName -ErrorAction SilentlyContinue
    if ($null -eq $log) { Write-Host "skip (missing): $LogName"; return }
    $path = Join-Path $dir $FileName
    & wevtutil.exe epl $LogName $path /ow:true | Out-Null
    Write-Host "exported: $LogName"
}

Export-EventLog 'Microsoft-Windows-Sysmon/Operational' 'sysmon.evtx'
Export-EventLog 'Security' 'security.evtx'
Export-EventLog 'System' 'system.evtx'
Export-EventLog 'Microsoft-Windows-PowerShell/Operational' 'powershell.evtx'
Export-EventLog 'Microsoft-Windows-TaskScheduler/Operational' 'taskscheduler.evtx'
Export-EventLog 'Microsoft-Windows-Windows Defender/Operational' 'defender.evtx'

Write-Host 'Flattening Sysmon to CSV'
Get-WinEvent -LogName 'Microsoft-Windows-Sysmon/Operational' -MaxEvents 50000 -ErrorAction SilentlyContinue |
    Select-Object TimeCreated, Id, LevelDisplayName, @{n = 'Message'; e = { $_.Message } } |
    Export-Csv (Join-Path $dir 'sysmon.csv') -NoTypeInformation

Write-Host 'Exporting registry Run keys'
& reg.exe export 'HKCU\Software\Microsoft\Windows\CurrentVersion\Run' (Join-Path $dir 'run-hkcu.reg') /y | Out-Null
& reg.exe export 'HKLM\Software\Microsoft\Windows\CurrentVersion\Run' (Join-Path $dir 'run-hklm.reg') /y | Out-Null
& reg.exe export 'HKCU\Software\Microsoft\Windows\CurrentVersion\RunOnce' (Join-Path $dir 'runonce-hkcu.reg') /y | Out-Null

Write-Host 'Exporting process, service, network and autorun state'
Get-Process | Select-Object Id, ProcessName, Path, StartTime, Company |
    Export-Csv (Join-Path $dir 'processes.csv') -NoTypeInformation

Get-CimInstance Win32_Service |
    Select-Object Name, DisplayName, State, StartMode, PathName |
    Export-Csv (Join-Path $dir 'services.csv') -NoTypeInformation

Get-NetTCPConnection -ErrorAction SilentlyContinue |
    Select-Object LocalAddress, LocalPort, RemoteAddress, RemotePort, State, OwningProcess |
    Export-Csv (Join-Path $dir 'tcp.csv') -NoTypeInformation

Get-CimInstance Win32_StartupCommand |
    Select-Object Name, Command, Location, User |
    Export-Csv (Join-Path $dir 'startup.csv') -NoTypeInformation

Write-Host 'Hashing sample directory'
if (Test-Path 'C:\lab\samples') {
    Get-ChildItem 'C:\lab\samples' -Recurse -File |
        Get-FileHash -Algorithm SHA256 |
        Select-Object Hash, Path |
        Export-Csv (Join-Path $dir 'sample-hashes.csv') -NoTypeInformation
}

$archive = "$dir.zip"
Compress-Archive -Path (Join-Path $dir '*') -DestinationPath $archive -Force
Write-Host "Evidence archive: $archive"
Get-Item $archive | Select-Object FullName, Length
