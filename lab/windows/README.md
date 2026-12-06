# Windows analysis VM

## Build sequence

1. Create an **empty** 80 GB virtual disk and the VM definition from
   `lab/vmware/windows11-analysis.vmx.template`.
2. Generate the answer floppy:
   `python lab\tools\make_answer_floppy.py lab\vmware\Autounattend.xml lab\vmware\Autounattend.flp`
3. Attach the evaluation ISO as a SATA CD-ROM and the floppy image as `floppy0`.
4. Attach a NAT adapter for the duration of the install. Windows Setup
   partitions the empty disk, installs the image, creates the `analyst` local
   administrator and skips OOBE without interaction.
5. Boot the lab-tools ISO (Sysmon + `Bootstrap.ps1`) and the VMware Tools ISO as
   extra SATA CD-ROMs. First logon installs Sysmon and VMware Tools, then
   reboots.
6. Confirm `C:\lab\bootstrap-complete.txt` exists through `vmrun`.
7. Remove the NAT adapter, attach only `VMnet1`, and configure
   `192.168.201.20/24` with DNS `192.168.201.1` (the host sensor).
8. Verify Sysmon, Defender and audit policy.
9. Take the `clean-baseline` snapshot.
10. Transfer the sample archive through a read-only ISO.
11. Take the `pre-detonation` snapshot.
12. Detonate and collect evidence.
13. Revert to `clean-baseline` after analysis.

The ISO prompts "Press any key to boot from CD". That is why step 1 specifies
an empty disk: with no bootable hard disk the firmware boots the CD by itself,
so the build needs no synthetic keyboard input.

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
