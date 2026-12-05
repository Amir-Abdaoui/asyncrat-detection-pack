# Sysmon lab configuration

This configuration is for an isolated analysis VM only. It is not a production configuration.

## Install

Copy Sysmon into the VM and run an elevated PowerShell:

```powershell
.\Sysmon64.exe -accepteula -i .\sysmon-lab.xml
```

## Verify

```powershell
Get-Service Sysmon64
Get-WinEvent -LogName 'Microsoft-Windows-Sysmon/Operational' -MaxEvents 5
```

## Relevant events

| Event ID | Event |
|---|---|
| 1 | Process creation |
| 3 | Network connection |
| 11 | File create |
| 12/13/14 | Registry events |
| 22 | DNS query |

## Notes

- The config includes broad event classes for analysis.
- Reduce noise only after the first full timeline is captured.
- Export events as EVTX or CSV and keep them out of the public repository unless sanitized.
