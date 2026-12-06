# Windows analysis VM

## Build sequence

1. Create the virtual disk and VM definition from `lab/vmware/windows11-analysis.vmx.template`.
2. Generate the answer floppy: `python lab\tools\make_answer_floppy.py lab\vmware\Autounattend.xml lab\vmware\Autounattend.flp`
3. Attach the evaluation ISO as a SATA CD-ROM and the floppy image as `floppy0`.
4. Power on. Windows Setup partitions the disk, installs the image, creates the
   `analyst` local administrator and skips OOBE without interaction.
5. Install VMware Tools, but keep shared folders, clipboard and drag-and-drop disabled.
6. Attach only `VMnet2` and configure `10.10.10.20/24`, DNS `10.10.10.10`.
7. Install Sysmon with `lab/sysmon/sysmon-lab.xml`.
8. Install the analysis tooling.
9. Take the `clean-baseline` snapshot.
10. Transfer the sample archive.
11. Take the `pre-detonation` snapshot.
12. Detonate and collect evidence.
13. Revert to `clean-baseline` after analysis.

## Firmware note

The 26H2 evaluation ISO has a malformed El Torito UEFI entry (one-sector load
size) that VMware EFI cannot boot. The lab VM therefore uses BIOS firmware and
the answer file applies the Windows 11 `LabConfig` bypasses automatically.
UEFI is not required for any part of the detection work.

## Manual fallback

If the answer file is not picked up, install interactively. At the
"This PC can't run Windows 11" screen:

1. Press `Shift+F10`.
2. Run:

```cmd
reg add HKLM\SYSTEM\Setup\LabConfig /v BypassTPMCheck /t REG_DWORD /d 1 /f
reg add HKLM\SYSTEM\Setup\LabConfig /v BypassSecureBootCheck /t REG_DWORD /d 1 /f
reg add HKLM\SYSTEM\Setup\LabConfig /v BypassRAMCheck /t REG_DWORD /d 1 /f
reg add HKLM\SYSTEM\Setup\LabConfig /v BypassCPUCheck /t REG_DWORD /d 1 /f
```

3. Close the command prompt, click **Back**, then **Next**.
4. Choose **Windows 11 Enterprise Evaluation** and **Custom install**.
5. At OOBE, create a local account. If the option is hidden, press `Shift+F10`
   and run `start ms-cxh:localonly`.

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
