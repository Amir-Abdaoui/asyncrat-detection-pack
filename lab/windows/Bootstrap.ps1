# Bootstrap.ps1
# First-logon automation for the analysis VM.
#
# Runs from the read-only lab-tools ISO. Installs Sysmon + logging, then
# VMware Tools from the VMware Tools ISO, then reboots once. After the reboot
# the VM is ready for `vmrun` guest operations, so no further guest input is
# needed.
#
# Everything is logged to C:\lab\logs so the build can be audited later.

param(
    [string]$LabRoot = 'C:\lab'
)

$ErrorActionPreference = 'Continue'
$logDir = Join-Path $LabRoot 'logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir ("bootstrap-{0}.log" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
Start-Transcript -Path $log -Force | Out-Null

Write-Host "Bootstrap starting from $PSScriptRoot"

try {
    # 1. Sysmon, audit policy, lab directories.
    $installer = Join-Path $PSScriptRoot 'Install-LabTools.ps1'
    if (Test-Path $installer) {
        Write-Host '--- Install-LabTools.ps1 ---'
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $installer
        Write-Host "Install-LabTools exit code: $LASTEXITCODE"
    }
    else {
        Write-Warning "Install-LabTools.ps1 not found next to $PSScriptRoot"
    }

    # 2. VMware Tools, silent install from its ISO. Detect by a file that only
    #    exists on the tools media, so the Windows install ISO is ignored.
    $toolsInstalled = $false
    foreach ($drive in (Get-PSDrive -PSProvider FileSystem | Select-Object -ExpandProperty Root)) {
        $setup = Join-Path $drive 'setup.exe'
        $marker = Join-Path $drive 'VMwareToolsUpgrader.exe'
        if ((Test-Path $marker) -and (Test-Path $setup)) {
            Write-Host "--- VMware Tools installer: $setup ---"
            $proc = Start-Process -FilePath $setup -ArgumentList '/S', '/v"/qn REBOOT=R"' -Wait -PassThru
            Write-Host "VMware Tools exit code: $($proc.ExitCode)"
            $toolsInstalled = $true
            break
        }
    }
    if (-not $toolsInstalled) {
        Write-Warning 'VMware Tools ISO not found; guest operations will be unavailable'
    }

    # 3. Build marker used by the host to confirm the bootstrap ran.
    Set-Content -Path (Join-Path $LabRoot 'bootstrap-complete.txt') -Value @(
        "completed=$(Get-Date -Format o)"
        "host=$env:COMPUTERNAME"
        "user=$env:USERNAME"
        "tools=$toolsInstalled"
    )
}
catch {
    Write-Error $_
}
finally {
    Stop-Transcript | Out-Null
}

Write-Host 'Bootstrap finished; rebooting in 15 seconds'
& shutdown.exe /r /t 15 /f /c "Lab bootstrap complete" | Out-Null
