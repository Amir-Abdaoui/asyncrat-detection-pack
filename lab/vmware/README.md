# VMware notes

## Create the VM

1. Download the Windows 11 Enterprise evaluation ISO.
2. In VMware Workstation, create a new custom VM.
3. Select Windows 11 x64.
4. Use 8 GB RAM, 4 vCPU, 80 GB disk.
5. Enable UEFI, virtual TPM, and Secure Boot.
6. Install Windows.
7. Install VMware Tools.
8. Power off the VM.
9. Apply the isolation settings:

```powershell
.\lab\scripts\Apply-VMIsolation.ps1 -VmxPath 'C:\Users\<you>\Documents\Virtual Machines\AsyncRAT-Win11-Analysis\AsyncRAT-Win11-Analysis.vmx'
```

10. In VMware Virtual Network Editor, create or confirm `VMnet2` is host-only and has no host adapter.
11. Power on and configure the guest IP `10.10.10.20/24`, gateway/DNS `10.10.10.10`.
12. Snapshot as `clean-baseline`.

## Verify isolation

Inside the Windows VM:

```powershell
ipconfig /all
route print
```

Expected:

- One adapter on `10.10.10.20/24`.
- Default gateway `10.10.10.10` only.
- No NAT or bridged network.
- No shared folders.
- Clipboard and drag-and-drop disabled.

## Snapshot names

- `clean-baseline` — after Windows, tools, and Sysmon are installed.
- `pre-detonation` — after sample transfer, immediately before execution.
