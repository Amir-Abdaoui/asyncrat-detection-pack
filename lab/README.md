# Lab

## Roles

| System | Role |
|---|---|
| Windows 11 analysis VM | Malware detonation, Sysmon, Procmon, Wireshark, static tools |
| Kali sensor VM | INetSim, Suricata, Zeek, tcpdump |
| Host | VMware Workstation, Git, GitHub CLI, Python tooling |

## Network

```text
VMnet2 (host-only, no host adapter)
├── Windows analysis VM  10.10.10.20/24
└── Kali sensor VM       10.10.10.10/24
```

The Windows VM must not have a NAT or bridged adapter.

## Files

- `windows/` — Windows VM tooling and isolation notes.
- `kali/` — network sensor setup.
- `sysmon/` — lab Sysmon configuration.
- `vmware/` — VM settings template and isolation script.
- `diagrams/` — architecture notes.
- `scripts/` — host inventory and VM isolation helpers.

## Rule

Snapshot, isolate, detonate, collect, revert. Never analyse a sample on the host.
