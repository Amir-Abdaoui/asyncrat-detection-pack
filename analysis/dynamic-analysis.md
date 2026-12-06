# Dynamic analysis

## Lab state

| Field | Value |
|---|---|
| VM | Windows 11 Enterprise evaluation |
| Snapshot | `pre-detonation` |
| Network | Host-only `VMnet1` (192.168.201.0/24) |
| Sensor | Host `tools/lab_sensor.py` at 192.168.201.1 (Kali documented as alternate sensor) |
| Analysis IP | `192.168.201.20` |
| Sysmon config | `lab/sysmon/sysmon-lab.xml` |
| Date/time | |

## Execution

| Time | Action | Result |
|---|---|---|
| | Sample copied into VM | |
| | Snapshot verified | |
| | Procmon started | |
| | Wireshark started | |
| | Sample executed | |
| | Observation window ended | |
| | VM reverted | |

## Process tree

```text
Parent
    Child
        Grandchild
```

## Persistence

| Type | Location | Value | Defanged |
|---|---|---|---|
| Run key | | | |
| Scheduled task | | | |
| Service | | | |
| Startup folder | | | |

## File activity

| Time | Path | Action | SHA256 | Notes |
|---|---|---|---|---|
| | | | | |

## Registry activity

| Time | Key | Value | Action | Notes |
|---|---|---|---|---|
| | | | | |

## Network activity

| Time | Process | Destination | Port | Protocol | Notes |
|---|---|---|---|---|---|
| | | | | | |

Defang all public indicators. Do not publish live C2 addresses.

## Behavior summary

- 
- 
- 

## Detection opportunities

| Behavior | Telemetry | Candidate rule |
|---|---|---|
| | | |

## Limitations

- 
