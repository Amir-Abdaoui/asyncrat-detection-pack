# Build-LabToolsIso.ps1
# Assembles the read-only "lab tools" ISO that is attached to the analysis VM.
#
# Contents:
#   Bootstrap.ps1          first-logon automation (Sysmon, logging, VMware Tools)
#   Install-LabTools.ps1   Sysmon + audit policy + C:\lab layout
#   Collect-Evidence.ps1   post-detonation export
#   Set-LabNetwork.ps1     pin the guest to the lab segment
#   sysmon-lab.xml         Sysmon configuration
#   Sysmon64.exe           Sysmon
#   yara64.exe (+dll)      in-guest YARA validation
#   rules\yara\*.yar       the detection pack's own rules
#   7zr.exe                decrypts the AES sample archive inside the guest
#   strings64.exe          Sysinternals Strings
#
# Run Fetch-GuestTools.ps1 first.

[CmdletBinding()]
param(
    [string]$Destination = (Join-Path $PSScriptRoot '..\..\out\lab-tools.iso'),
    [string]$VolumeName = 'LABTOOLS'
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$cache = Join-Path $PSScriptRoot 'cache'
$stage = Join-Path $PSScriptRoot 'stage'

if (-not (Test-Path $cache)) { throw "Tool cache missing: run Fetch-GuestTools.ps1 first" }

# Fresh staging directory.
$toolsStage = Join-Path $stage 'tools'
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Force -Path $toolsStage, (Join-Path $stage 'rules\yara'), (Join-Path $stage 'Windows') | Out-Null

# 1. Lab scripts.
Copy-Item (Join-Path $repo 'lab\windows\Bootstrap.ps1') $stage
Copy-Item (Join-Path $repo 'lab\windows\Install-LabTools.ps1') $stage
Copy-Item (Join-Path $repo 'lab\windows\Collect-Evidence.ps1') $stage
Copy-Item (Join-Path $repo 'lab\windows\Set-LabNetwork.ps1') $stage
Copy-Item (Join-Path $repo 'lab\sysmon\sysmon-lab.xml') $stage

# 2. Sysmon.
$sysmon = Join-Path $PSScriptRoot 'Sysmon\Sysmon64.exe'
if (-not (Test-Path $sysmon)) { throw "Sysmon64.exe not found at $sysmon" }
Copy-Item $sysmon $stage

# 3. YARA.
$yaraZip = Join-Path $cache 'yara-4.6.0-2443-win64.zip'
Expand-Archive -LiteralPath $yaraZip -DestinationPath $toolsStage -Force
Get-ChildItem $toolsStage -Recurse -Filter 'yara64.exe' | Select-Object -First 1 |
    ForEach-Object { Copy-Item $_.FullName $stage; Copy-Item (Join-Path $_.DirectoryName 'libyara.dll') $stage -ErrorAction SilentlyContinue }

# 4. 7-Zip console (AES decryption inside the guest).
Copy-Item (Join-Path $cache '7zr.exe') $stage

# 5. Sysinternals Strings.
$stringsZip = Join-Path $cache 'Strings.zip'
Expand-Archive -LiteralPath $stringsZip -DestinationPath $toolsStage -Force
Get-ChildItem $toolsStage -Recurse -Filter 'strings64.exe' | Select-Object -First 1 |
    ForEach-Object { Copy-Item $_.FullName $stage }

# 6. Our own rules, so the guest validates exactly what is published.
Copy-Item (Join-Path $repo 'rules\yara\*.yar') (Join-Path $stage 'rules\yara')
Copy-Item (Join-Path $repo 'rules\detection-matrix.csv') $stage

$isoScript = Join-Path $repo 'lab\scripts\New-LabIso.ps1'
& powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File $isoScript -Source $stage -Destination $Destination -VolumeName $VolumeName
if ($LASTEXITCODE -ne 0) { throw "ISO build failed with exit code $LASTEXITCODE" }

Write-Host "Lab tools ISO: $Destination"
Get-ChildItem $stage | Select-Object Name, @{N='KB';E={[math]::Round($_.Length/1KB,1)}}
