# Lab

## Roles

| System | Role |
|---|---|
| Windows 11 analysis VM | Malware detonation, Sysmon, YARA, in-guest static tooling, evidence collection |
| Lab sensor (host) | DNS, TCP/UDP capture, TLS SNI parsing via `tools/lab_sensor.py` |
| Host | VMware Workstation, Git, GitHub CLI, Python tooling |

## Network

```text
VMnet1 - host-only VMware network
  Windows analysis VM     192.168.201.20/24
  Lab sensor (host)       192.168.201.1/24  (tools/lab_sensor.py)
```

The Windows VM must not have a NAT or bridged adapter. A dedicated
`VMnet2` can be created with one-time elevation, but on this host `VMnet1` is
already host-only and is used for the lab segment.

## Files

- `windows/` - Windows VM tooling and isolation notes.
- `kali/` - network sensor setup notes (Kali remains the documented optional
  sensor; the current run uses the host-side sensor in `tools/`).
- `sysmon/` - lab Sysmon configuration.
- `vmware/` - VM settings template and isolation script.
- `diagrams/` - architecture notes.
- `scripts/` - host inventory and VM isolation helpers.

## Rule

Snapshot, isolate, detonate, collect, revert. Never analyse a sample on the host.
