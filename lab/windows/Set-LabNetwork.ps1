# Set-LabNetwork.ps1
# Pins the analysis VM to the isolated lab network with no internet path.

param(
    [string]$InterfaceAlias = '',
    [string]$Address = '192.168.201.20',
    [byte]$PrefixLength = 24,
    [string]$DnsServer = '192.168.201.1'
)

$ErrorActionPreference = 'Stop'

if (-not $InterfaceAlias) {
    $adapter = Get-NetAdapter | Where-Object Status -eq 'Up' | Select-Object -First 1
    if (-not $adapter) { throw 'No connected adapter found' }
    $InterfaceAlias = $adapter.Name
}

Write-Host "Configuring $InterfaceAlias -> $Address/$PrefixLength dns $DnsServer"
Set-NetIPInterface -InterfaceAlias $InterfaceAlias -Dhcp Disabled
Get-NetIPAddress -InterfaceAlias $InterfaceAlias -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Remove-NetIPAddress -Confirm:$false -ErrorAction SilentlyContinue
Get-NetRoute -InterfaceAlias $InterfaceAlias -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue |
    Remove-NetRoute -Confirm:$false -ErrorAction SilentlyContinue

New-NetIPAddress -InterfaceAlias $InterfaceAlias -IPAddress $Address -PrefixLength $PrefixLength
Set-DnsClientServerAddress -InterfaceAlias $InterfaceAlias -ServerAddresses $DnsServer

Write-Host 'Disabling IPv6 on the lab adapter'
Disable-NetAdapterBinding -InterfaceAlias $InterfaceAlias -ComponentID ms_tcpip6 -ErrorAction SilentlyContinue

Set-NetConnectionProfile -InterfaceAlias $InterfaceAlias -NetworkCategory Private -ErrorAction SilentlyContinue

Write-Host 'Result:'
Get-NetIPConfiguration -InterfaceAlias $InterfaceAlias
