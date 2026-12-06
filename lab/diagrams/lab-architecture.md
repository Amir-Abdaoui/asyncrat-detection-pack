# Lab architecture

```mermaid
flowchart TB
    subgraph Host["Windows 11 Host"]
        VMW["VMware Workstation"]
        GIT["Git / GitHub CLI / Python"]
        SENSOR["tools/lab_sensor.py<br/>DNS + TCP + SNI sensor"]
    end

    subgraph Lab["VMnet1 - host-only VMware network"]
        WIN["Windows 11 Analysis VM<br/>192.168.201.20/24<br/>Sysmon, YARA, in-guest static tooling"]
        KALI["Kali Sensor VM<br/>192.168.201.10/24<br/>INetSim, Suricata, Zeek"]
    end

    VMW --> WIN
    VMW --> KALI
    SENSOR <-- 192.168.201.1 --> WIN
    GIT -->|rules and reports| WIN
```

## Traffic flow

1. The sample runs in the Windows VM.
2. DNS and HTTP/HTTPS are answered by the lab sensor (host process or Kali INetSim).
3. Suricata/Zeek/tcpdump capture network behavior.
4. Sysmon, YARA, Procmon, and Regshot capture host behavior.
5. Evidence is exported and sanitised before publication.

## Isolation properties

- No NAT.
- No bridged adapter.
- No host virtual adapter on the lab segment beyond the documented host sensor.
- No shared folders.
- No clipboard or drag-and-drop.
- No USB passthrough.
- Snapshot before detonation.
