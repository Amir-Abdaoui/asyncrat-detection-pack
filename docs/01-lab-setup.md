# Lab setup

## Current host inventory

Captured on 2026-12-06:

| Item | Value |
|---|---|
| Host | Lenovo 82K2 |
| OS | Windows 11 Home Single Language |
| RAM | 27.9 GB |
| Logical CPUs | 12 |
| Free space on C: | 144.7 GB |
| VMware Workstation | 26.0.1 |
| Kali VM | 4 GB RAM, 4 vCPU, currently NAT |
| Kali ISO | `kali-linux-2026.2-installer-amd64.iso` |
| WSL | Ubuntu 24.04 running |
| Docker Desktop | Running |
| Python | 3.12 |
| Git / GitHub CLI | Installed during project setup |
| Windows analysis VM | `AsyncRAT-Win11-Analysis` (Windows 11 installed, OOBE pending) |

## Decision

Use:

- **VMware Workstation** for the lab.
- **Windows 11 Enterprise evaluation** as the malware analysis guest.
- **Kali** as an optional network sensor and service simulator.

Do **not** use WSL as the malware detonation environment. WSL shares the host kernel and network stack and is not a clean isolation boundary. WSL may be used for Git, Python, YARA, or Sigma tooling.

## Windows ISO

Microsoft Windows 11 Enterprise evaluation, English US, 64-bit:

```text
https://go.microsoft.com/fwlink/?LinkId=2382600&clcid=0x409&culture=en-us&country=us
```

The evaluation is valid for 90 days and does not require a product key. Use a throwaway Microsoft account if setup requires one. Do not put personal data in the analysis VM.

> VMware Workstation requires a VM to be encrypted before it can use a virtual TPM. To keep the lab simple and reproducible without a VM encryption password, this VM runs without vTPM/Secure Boot. During Windows 11 setup, the `LabConfig` registry bypass is applied automatically by the answer file.

### Firmware: BIOS instead of UEFI

The `26300.9457.260913` Enterprise evaluation media refreshes ship an El Torito
UEFI entry with a one-sector load size. VMware's EFI firmware times out instead
of chain-loading the Windows boot manager, while the same VM boots the Kali ISO
from the same SATA optical drive without issue.

To keep the build reproducible the analysis VM uses **BIOS (legacy) firmware**
with the Windows 11 hardware checks bypassed. This does not affect the detection
work in this project: Sysmon, Sigma, YARA and network telemetry behave the same.
If you need a UEFI guest, rebuild the ISO with `oscdimg` so the EFI boot catalog
is regenerated, or create the VM from a UEFI-ready image.

### Unattended installation

The VM is installed from the evaluation ISO plus a floppy image that carries
`Autounattend.xml`:

| File | Purpose |
|---|---|
| `lab/vmware/Autounattend.xml` | Disk layout, edition, local account, OOBE skip, first-logon settings |
| `lab/tools/make_answer_floppy.py` | Builds a 1.44 MB FAT12 image containing the answer file |
| `lab/vmware/Autounattend.flp` | Generated floppy image attached to the VM |

Rebuild the floppy image after editing the answer file:

```powershell
python lab\tools\make_answer_floppy.py lab\vmware\Autounattend.xml lab\vmware\Autounattend.flp
```

The installer creates an `analyst` local administrator. The password is
documented in the answer file and exists only inside the isolated VM.

#### OOBE is only skipped with the right components

Two details are required, and both were found the hard way:

- `Microsoft-Windows-International-Core` must also be present in the
  **`oobeSystem`** pass. With it only in `windowsPE`, Windows 11 still shows the
  region and keyboard pages.
- `HideLocalAccountScreen`, `HideOEMRegistrationScreen` and
  `HideOnlineAccountScreens` must all be `true`; otherwise the local-account and
  privacy pages appear even when a local account is defined.

#### Booting the ISO without a keypress

The evaluation ISO contains `boot\bootfix.bin`, so the BIOS shows
"Press any key to boot from CD or DVD" and falls through to the hard disk when
no key arrives. Because the lab is built without synthetic keyboard input, the
VM is created with an **empty disk**: with no bootable hard disk the firmware
boots the CD, Setup wipes the disk and applies the answer file.

If the ISO is ever rebuilt for UEFI, remove `boot\bootfix.bin` so the same
no-input build keeps working.

#### First-logon bootstrap

`FirstLogonCommands` launches `Bootstrap.ps1` from the read-only lab-tools ISO.
The script installs Sysmon, applies the lab configuration, installs VMware Tools
silently from the VMware Tools ISO, writes a completion marker to `C:\lab`, and
reboots once. After that reboot `vmrun` guest operations work, so the rest of
the build can be driven from the host without touching the guest console.

A NAT adapter is attached **only during installation** so the OOBE network page
can complete. It is replaced by the host-only lab network before any sample is
introduced; see the isolation checklist.

## VM settings

| Setting | Value |
|---|---|
| Name | `AsyncRAT-Win11-Analysis` |
| Guest OS | Windows 11 64-bit |
| RAM | 8192 MB |
| vCPU | 4 |
| Disk | 80 GB, single virtual disk |
| Firmware | BIOS (legacy), see note above |
| TPM | Not present |
| Secure Boot | Not applicable with BIOS firmware |
| Network | Custom `VMnet1`, host-only |
| Shared folders | Disabled |
| Clipboard | Disabled |
| Drag-and-drop | Disabled |
| USB | Disabled unless required |
| Snapshot | `clean-baseline` before tooling, `pre-detonation` before sample |

## Network plan

The host-only segment used for the lab is VMware `VMnet1`
(192.168.201.0/24). A fully dedicated `VMnet2` is possible with one-time
elevation of the VMware service, but `VMnet1` is host-only, has no NAT path and
was already present on this host, so it is used here.

| System | Address | Notes |
|---|---|---|
| Windows analysis VM | `192.168.201.20/24` | Isolated from the host and internet |
| Lab sensor (host) | `192.168.201.1/24` | DNS + TCP capture via `tools/lab_sensor.py` |

Do not attach the Windows VM to NAT or bridged networking.

## Tooling: Windows analysis VM

Install (as staged from the lab-tools ISO):

- Sysmon with the lab configuration in `lab/sysmon/sysmon-lab.xml`
- YARA 4.6 (`yara64.exe` from the lab-tools ISO) with the published rules in
  `rules\yara\`
- 7-Zip console (`7zr.exe`) for AES-decrypting the sample archive inside the VM
- Sysinternals Strings (`strings64.exe`)
- Process Monitor / TCPView / Wireshark on the host for live evidence

The in-guest YARA workflow is:

```powershell
yara64.exe -w -r -g! rules\yara\asyncrat_net_strings.yar C:\lab\sample
yara64.exe -w -r -g! rules\yara\asyncrat_js_loader.yar C:\lab\sample
yara64.exe -w -r rules\yara\asyncrat_net_strings.yar C:\Windows\System32
```


## Tooling: Kali sensor VM

- INetSim
- Suricata
- Zeek
- tcpdump
- Optional: mitmproxy

See `lab/kali/README.md`.

## Sample transfer

1. Download the sample on the host into a password-protected archive.
2. Do not extract it on the host.
3. Attach the archive through a read-only ISO or a one-time shared folder while the VM is powered off.
4. Copy the archive into the VM.
5. Disable the shared folder or detach the ISO.
6. Extract the archive inside the VM with the password.
7. Take the `pre-detonation` snapshot.
8. Detonate.

If a one-time shared folder is used, remove it before detonation and verify that it is gone.

## Isolation checklist

- [ ] Windows VM has no NAT or bridged adapter.
- [ ] Windows VM is attached only to the dedicated host-only VMnet.
- [ ] Host virtual adapter for that VMnet is disabled, or host firewall blocks the VM subnet.
- [ ] Shared folders are disabled.
- [ ] Clipboard and drag-and-drop are disabled.
- [ ] USB passthrough is disabled.
- [ ] Snapshot taken.
- [ ] Sample archive is password-protected.
- [ ] No corporate credentials or personal accounts in the VM.
- [ ] Host antivirus is not disabled.
