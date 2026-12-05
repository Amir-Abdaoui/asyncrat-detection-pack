# Windows analysis VM

## Build sequence

1. Create a Windows 11 Enterprise evaluation VM in VMware Workstation.
2. Use 8 GB RAM, 4 vCPU, 80 GB disk, UEFI, vTPM, Secure Boot.
3. Install Windows and create a local analysis account.
4. Install VMware Tools, but disable shared folders, clipboard, and drag-and-drop.
5. Attach only `VMnet2`.
6. Install Sysmon and the lab config.
7. Install analysis tooling.
8. Take the `clean-baseline` snapshot.
9. Transfer the sample archive.
10. Take the `pre-detonation` snapshot.
11. Detonate and collect evidence.
12. Revert to `clean-baseline` after analysis.

## Tooling

| Tool | Purpose |
|---|---|
| Sysmon | Process, network, registry, file telemetry |
| Process Monitor | Detailed file/registry/process timeline |
| Process Explorer | Process tree and handles |
| Autoruns | Persistence review |
| TCPView | Live connections |
| Wireshark + Npcap | Packet capture |
| PEStudio | Static PE triage |
| capa | Capability detection |
| FLOSS | Obfuscated string extraction |
| Detect It Easy | File type and packer identification |
| dnSpy / ILSpy | .NET decompilation |
| HxD | Hex inspection |
| 7-Zip | Archive handling |
| Python | Tooling and scripts |
| YARA | Rule testing |
| Regshot | Registry diff |
| Timeline Explorer | CSV timeline review |
| FakeNet-NG | Fallback network simulation |

## Safety

- Do not install shared folders.
- Do not enable clipboard sharing.
- Do not mount a host drive.
- Do not use personal accounts.
- Do not disable host antivirus.
- Revert the VM after analysis.
