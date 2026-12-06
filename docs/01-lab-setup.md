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
| Windows analysis VM | Not yet created |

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
| Network | Custom `VMnet2`, host-only |
| Shared folders | Disabled |
| Clipboard | Disabled |
| Drag-and-drop | Disabled |
| USB | Disabled unless required |
| Snapshot | `clean-baseline` before tooling, `pre-detonation` before sample |

## Network plan

Create a dedicated host-only VMnet with no host adapter:

| System | Address | Notes |
|---|---|---|
| Windows analysis VM | `10.10.10.20/24` | No default gateway except the Kali sensor |
| Kali sensor VM | `10.10.10.10/24` | INetSim, Suricata, Zeek, tcpdump |
| DNS | `10.10.10.10` | Controlled by INetSim |

Do not attach the Windows VM to NAT or bridged networking. If the Kali VM needs updates, use a second NAT adapter temporarily, then disconnect it before detonation.

## Tooling: Windows analysis VM

Install:

- Sysmon with the lab configuration in `lab/sysmon/sysmon-lab.xml`
- Process Monitor
- Process Explorer
- Autoruns
- TCPView
- Wireshark with Npcap
- PEStudio
- capa
- FLOSS
- Detect It Easy
- dnSpy or ILSpy
- HxD
- 7-Zip
- Python 3.12
- YARA
- Regshot
- Timeline Explorer
- FakeNet-NG as a fallback if the Kali sensor is unavailable

Do not install VMware Tools shared folders. VMware Tools itself is fine for display and time sync, but disable shared folders, clipboard, and drag-and-drop.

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
