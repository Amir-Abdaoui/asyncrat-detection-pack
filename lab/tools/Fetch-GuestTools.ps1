# Fetch-GuestTools.ps1
# Downloads the third-party tools that the analysis guest needs, into a local
# cache. Nothing here is committed to Git: the cache is ignored, and the tools
# are copied onto the read-only lab ISO by Build-LabToolsIso.ps1.
#
# Every download is pinned to a version and verified by SHA-256.

[CmdletBinding()]
param(
    [string]$CacheRoot = ''
)

$ErrorActionPreference = 'Stop'
if (-not $CacheRoot) { $CacheRoot = Join-Path $PSScriptRoot 'cache' }
New-Item -ItemType Directory -Force -Path $CacheRoot | Out-Null

$artifacts = @(
    @{
        Name = 'yara-4.6.0-2443-win64.zip'
        Url  = 'https://github.com/VirusTotal/yara/releases/download/v4.6.0/yara-4.6.0-2443-win64.zip'
        Sha256 = '5e7124f173ed442458429ac0f79a4db2c024cc183c595737d477a7575d81e6dc'
        Note = 'YARA 4.6.0 command-line scanner (validated in-guest rules)'
    },
    @{
        Name = '7zr.exe'
        Url  = 'https://www.7-zip.org/a/7zr.exe'
        Sha256 = '256feca8e274e5da655e2a284fabafd9f554365eb164862089dacd4e8276d282'
        Note = '7-Zip console, used to decrypt the AES sample archive inside the guest'
    },
    @{
        Name = 'Strings.zip'
        Url  = 'https://download.sysinternals.com/files/Strings.zip'
        Sha256 = 'b1a0a3dc5f639af1c98ae5832676727646eb3d543640e65e310dff747e733a25'
        Note = 'Sysinternals Strings'
    }
)

function Get-Sha256([string]$Path) {
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

foreach ($artifact in $artifacts) {
    $target = Join-Path $CacheRoot $artifact.Name
    if (Test-Path -LiteralPath $target) {
        Write-Host "cached: $($artifact.Name)"
    }
    else {
        Write-Host "downloading: $($artifact.Url)"
        Invoke-WebRequest -Uri $artifact.Url -OutFile $target -UseBasicParsing
    }

    $actual = Get-Sha256 $target
    if ($artifact.Sha256 -eq 'PLACEHOLDER') {
        Write-Warning "$($artifact.Name) sha256 = $actual (pin this value)"
    }
    elseif ($actual -ne $artifact.Sha256) {
        throw "sha256 mismatch for $($artifact.Name): expected $($artifact.Sha256), got $actual"
    }
    else {
        Write-Host "  sha256 ok: $actual"
    }
}

Write-Host "Cache ready: $CacheRoot"
