<#
.SYNOPSIS
Applies lab isolation settings to a powered-off VMware .vmx file.

.DESCRIPTION
Backs up the .vmx file, removes existing conflicting keys, and appends
host-only networking, shared-folder, clipboard, drag-and-drop, and USB
isolation settings.

The VM must be powered off before running this script.
#>

[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [string]$VmxPath,

    [string]$BackupPath,

    # Host-only segment. VMnet1 is created by the Workstation installer;
    # a dedicated VMnet2 needs one-time elevation in the Virtual Network Editor.
    [string]$Vnet = 'VMnet1'
)

if (-not (Test-Path -LiteralPath $VmxPath)) {
    throw "VMX file not found: $VmxPath"
}

if (-not $BackupPath) {
    $BackupPath = "$VmxPath.bak"
}

$settings = [ordered]@{
    'ethernet0.connectionType'          = 'custom'
    'ethernet0.vnet'                    = $Vnet
    'ethernet0.startConnected'          = 'TRUE'
    'isolation.tools.copy.disable'      = 'TRUE'
    'isolation.tools.paste.disable'     = 'TRUE'
    'isolation.tools.dnd.disable'       = 'TRUE'
    'isolation.tools.setGUIOptions.enable' = 'FALSE'
    'isolation.tools.hgfs.disable'      = 'TRUE'
    'sharedFolder.maxNum'               = '0'
    'usb.present'                       = 'FALSE'
    'floppy0.present'                   = 'FALSE'
}

if ($PSCmdlet.ShouldProcess($VmxPath, 'Apply lab isolation settings')) {
    Copy-Item -LiteralPath $VmxPath -Destination $BackupPath -Force

    $lines = Get-Content -LiteralPath $VmxPath
    $keys = @($settings.Keys)
    $filtered = foreach ($line in $lines) {
        $isSetting = $false
        foreach ($key in $keys) {
            if ($line -match "^\s*$([regex]::Escape($key))\s*=") {
                $isSetting = $true
                break
            }
        }
        if (-not $isSetting) { $line }
    }

    foreach ($key in $keys) {
        $filtered += "$key = `"$($settings[$key])`""
    }

    Set-Content -LiteralPath $VmxPath -Value $filtered -Encoding ASCII
    Write-Host "Updated $VmxPath"
    Write-Host "Backup: $BackupPath"
    Write-Host "Adapter bound to $Vnet. Confirm in the Virtual Network Editor that $Vnet is host-only and has no NAT."
}
