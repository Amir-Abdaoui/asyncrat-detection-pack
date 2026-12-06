# VMware notes

## Create the VM

1. Download the Windows 11 Enterprise evaluation ISO.
2. In VMware Workstation, create a new custom VM.
3. Select Windows 11 x64.
4. Use 8 GB RAM, 4 vCPU, 80 GB disk.
5. Use BIOS firmware (legacy). The 26H2 evaluation ISO ships a malformed
   El Torito UEFI entry that VMware EFI cannot boot; the answer file applies
   the Windows 11 hardware check bypasses for BIOS.
6. Install Windows.
7. Install VMware Tools.
8. Power off the VM.
9. Apply the isolation settings:

```powershell
.\lab\scripts\Apply-VMIsolation.ps1 -VmxPath 'C:\Users\<you>\Documents\Virtual Machines\AsyncRAT-Win11-Analysis\AsyncRAT-Win11-Analysis.vmx'
```

10. In VMware Virtual Network Editor, create or confirm `VMnet1` (or `VMnet2`)
    is host-only and has no NAT host adapter.
11. Power on and configure the guest IP `192.168.201.20/24`, DNS
    `192.168.201.1`, no NAT, no bridged adapter.
12. Snapshot as `clean-baseline`.

## Verify isolation

Inside the Windows VM:

```powershell
ipconfig /all
route print
```

Expected:

- One adapter on `192.168.201.20/24`.
- Default gateway `192.168.201.1` only.
- No NAT or bridged network.
- No shared folders.
- Clipboard and drag-and-drop disabled.

## Snapshot names

- `clean-baseline` - after Windows, tools, and Sysmon are installed.
- `pre-detonation` - after sample transfer, immediately before execution.

## VMX keys actually used

From `lab/vmware/windows11-analysis.vmx.template`:

- `firmware = "bios"`, `bios.bootOrder = "cdrom,hdd"`
- `scsi0:0.deviceType = "disk"`, 80 GB lsilogic virtual disk
- `sata0:1` - Windows evaluation ISO (`cdrom-image`)
- `floppy0` - raw 1.44 MB floppy image carrying `Autounattend.xml`
- `ethernet0.connectionType = "custom"`, `ethernet0.vnet = "VMnet1"`
