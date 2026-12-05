# AsyncRAT Analysis Report

> Status: draft. Replace placeholders after lab analysis.

## Executive summary

This report documents the analysis of a public AsyncRAT sample and the detection content created from its behavior. The sample was handled in an isolated Windows 11 virtual machine with controlled network simulation.

Key findings:

- 
- 
- 

## Sample identification

| Field | Value |
|---|---|
| Family | AsyncRAT |
| SHA256 | 06899071233D61009A64C726A4523AA13D81C2517A0486CC99AC5931837008E5 |
| File type | 32-bit .NET PE |
| Source | ANY.RUN |
| Analysis date | |
| Analyst | |

## Lab environment

- Windows 11 Enterprise evaluation VM.
- Host-only VMnet with no NAT.
- Kali sensor with INetSim, Suricata, Zeek, and tcpdump.
- Sysmon, Procmon, Wireshark, Regshot, and static analysis tooling.

## Static analysis

### File characteristics

- 
- 

### .NET inspection

- 
- 

### Capabilities

| Capability | Evidence | ATT&CK |
|---|---|---|
| | | |

## Dynamic analysis

### Execution chain

```text
Parent
└── Child
```

### Persistence

- 

### Network behavior

- 

### Files and registry

- 

## Detection engineering

| Rule | Type | ATT&CK | Rationale |
|---|---|---|---|
| | | | |

## Validation

| Test | Result |
|---|---|
| Primary sample | |
| Variant coverage | |
| Goodware false positives | |
| Backend conversion | |

## Limitations

- 
- 

## Recommendations

- 
- 

## Indicators

Defanged indicators are in `analysis/iocs.csv`. Do not publish live C2 infrastructure.

## References

- 
