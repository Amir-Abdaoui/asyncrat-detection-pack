# Detection engineering

## Principle

Prefer behavior and lineage over brittle indicators. Hashes and domains are useful for confirmation, but they do not generalize. The rules in this repository focus on:

- Where the process ran from.
- What spawned it.
- What it spawned.
- What persistence it created.
- Where it connected.

## Telemetry

| Source | Events | Use |
|---|---|---|
| Sysmon Event ID 1 | Process creation | Parent/child lineage, command lines |
| Sysmon Event ID 3 | Network connection | Destination port, process image |
| Sysmon Event ID 11 | File create | Dropped payloads, scripts |
| Sysmon Event ID 12/13/14 | Registry | Run key persistence |
| Sysmon Event ID 22 | DNS query | Domain lookups |
| Procmon | File, registry, process, network | Detailed timeline |
| Wireshark | Packet capture | Protocol and C2 context |
| Regshot | Registry diff | Persistence and configuration changes |

## Rule hypotheses

### H1: Phishing-style execution from a user-writable path

Office applications and script hosts should not normally launch executables from `%TEMP%`, `%APPDATA%`, `Downloads`, or `ProgramData`. A match is high signal when the parent is `WINWORD.EXE`, `EXCEL.EXE`, `OUTLOOK.EXE`, `wscript.exe`, `cscript.exe`, `mshta.exe`, or `powershell.exe`.

### H2: User-writable process spawns a command interpreter

A process running from a user-writable directory that spawns `cmd.exe`, `powershell.exe`, `wscript.exe`, `mshta.exe`, `rundll32.exe`, or `regsvr32.exe` is suspicious. Legitimate installers can do this, so tune by parent and command line.

### H3: Run key points into a user-writable directory

Persistence through `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` is common. The rule should match a Run/RunOnce value whose data points into `AppData`, `Temp`, `Downloads`, `ProgramData`, or `Users\Public`.

### H4: User-writable process makes outbound HTTP/HTTPS connections

A process running from a user-writable directory that connects to common web ports is suspicious. This rule is intentionally broad and should be tuned with destination reputation, signing status, and parent lineage.

## YARA design

YARA rules target file traits:

- .NET PE markers.
- AsyncRAT-specific namespace and class strings.
- JavaScript/HTA loader indicators.

They are **experimental**. Validate them against a goodware corpus and document false positives.

## Sigma design

Sigma rules target log telemetry:

- Process creation lineage.
- Registry persistence.
- Outbound network behavior.

Each rule must include:

- A unique UUID.
- A logsource.
- A clear condition.
- False-positive notes.
- ATT&CK tags.
- A test fixture.

## Tuning workflow

1. Run the rule against the sample and variants.
2. Run the rule against goodware.
3. Record false positives.
4. Narrow the rule using parent image, command line, or path.
5. Re-test.
6. Update the detection matrix.
