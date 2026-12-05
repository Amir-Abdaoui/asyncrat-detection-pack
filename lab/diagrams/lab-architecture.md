# Lab architecture

```mermaid
flowchart TB
    subgraph Host["Windows 11 Host"]
        VMW["VMware Workstation"]
        GIT["Git / GitHub CLI / Python"]
    end

    subgraph Lab["VMnet2 - host-only, no host adapter"]
        WIN["Windows 11 Analysis VM<br/>10.10.10.20/24<br/>Sysmon, Procmon, Wireshark"]
        KALI["Kali Sensor VM<br/>10.10.10.10/24<br/>INetSim, Suricata, Zeek"]
    end

    VMW --> WIN
    VMW --> KALI
    WIN <-->|controlled traffic| KALI
    GIT -->|rules and reports| WIN
```

## Traffic flow

1. The sample runs in the Windows VM.
2. DNS and HTTP/HTTPS are answered by INetSim on Kali.
3. Suricata/Zeek/tcpdump capture network behavior.
4. Sysmon, Procmon, and Regshot capture host behavior.
5. Evidence is exported and sanitized before publication.

## Isolation properties

- No NAT.
- No bridged adapter.
- No host virtual adapter on `VMnet2`.
- No shared folders.
- No clipboard or drag-and-drop.
- No USB passthrough.
- Snapshot before detonation.
