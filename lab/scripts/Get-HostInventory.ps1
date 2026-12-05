<#
.SYNOPSIS
Collects a read-only host inventory for the AsyncRAT lab.

.DESCRIPTION
Writes a JSON summary of CPU, memory, disk, OS, VMware, WSL, and tooling
status. This script does not modify the system.
#>

[CmdletBinding()]
param(
    [string]$OutFile = "$PSScriptRoot\..\host-inventory.json"
)

$cs = Get-CimInstance Win32_ComputerSystem
$os = Get-CimInstance Win32_OperatingSystem
$disk = Get-PSDrive C
$vmware = Get-Item 'C:\Program Files\VMware\VMware Workstation\vmware.exe' -ErrorAction SilentlyContinue

$tools = 'git', 'gh', 'python', 'code', 'wsl', 'vmrun'
$toolStatus = foreach ($tool in $tools) {
    $command = Get-Command $tool -ErrorAction SilentlyContinue
    [pscustomobject]@{
        name = $tool
        found = [bool]$command
        path = if ($command) { $command.Source } else { $null }
    }
}

$inventory = [pscustomobject]@{
    collected_at_utc = (Get-Date).ToUniversalTime().ToString('o')
    manufacturer = $cs.Manufacturer
    model = $cs.Model
    os = $os.Caption
    os_version = $os.Version
    ram_gb = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
    logical_cpus = $cs.NumberOfLogicalProcessors
    c_free_gb = [math]::Round($disk.Free / 1GB, 1)
    c_used_gb = [math]::Round($disk.Used / 1GB, 1)
    hypervisor_present = $cs.HypervisorPresent
    vmware = if ($vmware) {
        [pscustomobject]@{
            path = $vmware.FullName
            version = $vmware.VersionInfo.ProductVersion
        }
    } else { $null }
    tools = $toolStatus
}

$inventory | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $OutFile -Encoding UTF8
Write-Host "Wrote $OutFile"
