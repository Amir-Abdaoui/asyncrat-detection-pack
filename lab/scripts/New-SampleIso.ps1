# New-SampleIso.ps1
# Packages a password-protected sample archive onto a read-only ISO.
#
# The archive is never opened or extracted here. The caller verifies its
# contents first with tools\verify_sample_archive.py, which hashes the members
# in memory.
#
# Example:
#   powershell -File lab\scripts\New-SampleIso.ps1 `
#       -Archive "$env:USERPROFILE\Downloads\infected.zip" `
#       -Destination out\sample.iso

param(
    [Parameter(Mandatory = $true)][string]$Archive,
    [string]$Destination = "out\sample.iso",
    [string]$VolumeName = "SAMPLE"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $Archive)) { throw "Archive not found: $Archive" }

$source = (Resolve-Path $Archive).Path
$staging = Join-Path $PSScriptRoot "..\tools\sample-stage"
New-Item -ItemType Directory -Force -Path $staging | Out-Null
Get-ChildItem $staging -File -ErrorAction SilentlyContinue | Remove-Item -Force

$copy = Join-Path $staging (Split-Path $source -Leaf)
Copy-Item $source $copy -Force

$isoScript = Join-Path $PSScriptRoot "New-LabIso.ps1"
& powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File $isoScript -Source $staging -Destination $Destination -VolumeName $VolumeName

Remove-Item $copy -Force
Write-Host "Sample ISO ready: $Destination"
Write-Host "Attach it read-only, extract the archive inside the VM only."
