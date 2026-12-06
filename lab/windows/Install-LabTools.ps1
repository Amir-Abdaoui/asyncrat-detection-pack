# Install-LabTools.ps1
# Runs inside the isolated Windows analysis VM from read-only media.
# Installs Sysmon and baseline telemetry settings used by the detection pack.

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$labRoot = 'C:\lab'
New-Item -ItemType Directory -Force -Path $labRoot | Out-Null

Write-Host "Copying tooling to $labRoot"
Copy-Item "$root\Sysmon64.exe" "$labRoot\Sysmon64.exe" -Force
Copy-Item "$root\sysmon-lab.xml" "$labRoot\sysmon-lab.xml" -Force

Write-Host 'Copying secondary tooling (yara, 7zr, strings) when present on the ISO'
foreach ($tool in @('yara64.exe', '7zr.exe', 'strings64.exe')) {
    $src = Join-Path $root $tool
    if (Test-Path $src) {
        Copy-Item $src "$labRoot\$tool" -Force
        Write-Host "copied: $tool"
    }
}
$libyara = Join-Path $root 'libyara.dll'
if (Test-Path $libyara) { Copy-Item $libyara "$labRoot\libyara.dll" -Force }

Write-Host 'Installing Sysmon'
& "$labRoot\Sysmon64.exe" -accepteula -i "$labRoot\sysmon-lab.xml"
Start-Sleep -Seconds 3
Get-Service Sysmon64 | Select-Object Name, Status, StartType

Write-Host 'Enabling PowerShell script block logging'
$key = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging'
New-Item -Path $key -Force | Out-Null
Set-ItemProperty -Path $key -Name EnableScriptBlockLogging -Type DWord -Value 1

Write-Host 'Enabling command line auditing'
$key = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit'
New-Item -Path $key -Force | Out-Null
Set-ItemProperty -Path $key -Name ProcessCreationIncludeCmdLine_Enabled -Type DWord -Value 1

Write-Host 'Creating sample and evidence directories'
New-Item -ItemType Directory -Force -Path 'C:\lab\samples', 'C:\lab\evidence' | Out-Null

Write-Host 'Adding Defender exclusions for lab-only paths (Defender stays enabled)'
Add-MpPreference -ExclusionPath 'C:\lab' -ErrorAction SilentlyContinue

Write-Host 'Disabling sleep and screensaver for the analysis session'
powercfg /change standby-timeout-ac 0
powercfg /change monitor-timeout-ac 15

Write-Host 'Configuring static host-only network profile'
Get-NetAdapter | Where-Object Status -eq 'Up' | Set-NetConnectionProfile -NetworkCategory Private -ErrorAction SilentlyContinue

Write-Host 'Lab tools installed'
