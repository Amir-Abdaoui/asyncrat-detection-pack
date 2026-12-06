# Sample intake

## Chain of custody

| Field | Value |
|---|---|
| Case ID | ASYNCRAT-001 |
| Sample name | `AsyncRAT BacteriaGroup.exe` (public report name) |
| SHA256 | `06899071233D61009A64C726A4523AA13D81C2517A0486CC99AC5931837008E5` |
| SHA1 | `6fcc26793dd474c0c7113b3360ff29240d9a9020` |
| MD5 | `97a429c4b6a2cb95ece0ddb24c3c2152` |
| File size | 6,706,688 bytes |
| File type | PE32 executable (GUI), .NET assembly, 32-bit |
| Source | Public sandbox report collection |
| Source URL | `https://tria.ge/261204-yhkmzs1w2k` (see notes) |
| Download date | 2026-12-06 |
| Analyst | Lab analyst |
| Lab host | `ASYNC-DETONATE` (Windows 11 Enterprise evaluation, VMware `VMnet1` host-only) |
| VM snapshot before detonation | `pre-detonation` (pending) |
| Authorization / scope | Educational malware analysis in an isolated lab |

## Archive layout

The password-protected archive (`infected.zip`, password `infected`) wraps
another ZIP (AES, WinZip algorithm) whose members are the AsyncRAT builder
bundle:

```text
infected.zip                        (AES-256, password `infected`)
└── 338d89cd1ee1ca2a1163dc5703982e6edf7af8626204544c6b2629212e5c3765   (sha256 = inner archive name)
    └── AsyncRAT/
        ├── AsyncRAT.exe                        -> sha256 0689...008E5  (primary sample, verified)
        ├── AsyncRAT.exe.config
        └── Plugins/
            ├── Chat.dll
            ├── Extra.dll
            ├── FileManager.dll
            ├── FileSearcher.dll
            ├── LimeLogger.dll
            ├── Miscellaneous.dll
            ├── Options.dll
            ├── ProcessManager.dll
            ├── Recovery.dll
            ├── RemoteCamera.dll
            ├── RemoteDesktop.dll
            ├── SendFile.dll
            ├── SendMemory.dll
            ├── Fun.dll
            └── Ransomware.dll
        └── Stub/
            └── Stub.exe    -> sha256 0e19...2ba07e (stage used to deliver the payload)
```

Verification command used during intake:

```bash
python tools/verify_sample_archive.py infected.zip \
    --password infected \
    --expect 06899071233D61009A64C726A4523AA13D81C2517A0486CC99AC5931837008E5
```

## Public metadata (verified against public reports, not yet against the binary)

| Field | Value |
|---|---|
| Family | AsyncRAT |
| Version | 0.5.8.0 |
| Original filename | `AsyncRAT.exe` |
| PE timestamp comments | `NYAN CAT` |
| Signed | No |
| Imphash | `f34d5f2d4577ed6d9ceec516c1f5a744` |
| ssdeep | `98304:+bPmDVa3VxobFwUN5xXhAqin1MNuSZTKA0t9FFPEG6xJJ33Je2PsBpCz6Ry:+7aIXUN5htin2bk9fcPHJDE7Cz60` |
| Public reports | Joe Sandbox analysis 1707422, Triage `261108-y78q4sft7z`, `261204-yhkmzs1w2k` |

Known behavior reported publicly: process enumeration, shell-tray window use,
`SendNotifyMessage`, execution from `%TEMP%\AsyncRAT v0.5.8\`, and a second-stage
XMRig payload delivered through Costura assembly loading.

These values are cross-checks only. The lab analysis must confirm every claim
against the actual binary.

## Handling

- [ ] Sample downloaded on host into a password-protected archive.
- [ ] Archive transferred to the Windows analysis VM through a read-only ISO or one-time share.
- [ ] Archive extracted only inside the VM.
- [ ] VM network set to host-only.
- [ ] Shared folders, clipboard, drag-and-drop, and USB disabled.
- [ ] Snapshot `pre-detonation` created.
- [ ] Host antivirus remained enabled.

## Initial assessment

| Question | Answer |
|---|---|
| Suspected family | AsyncRAT |
| File format | .NET PE |
| Packed? | To confirm (Costura assembly loader reported) |
| Signed? | No |
| .NET? | Yes (to confirm) |
| First seen | 2025-06-05 (public reports) |
| Public reports | Joe Sandbox 1707422, Triage 261108-y78q4sft7z, Triage 261204-yhkmzs1w2k |
| Related samples | Second stage reported as XMRig |

## Notes

Record any deviations from the plan, download issues, or source restrictions here.

- MalwareBazaar no longer serves this hash (sample expired); the API requires an
  Auth-Key and the public page returns no sample.
- Triage public reports list the sample; downloading requires a free researcher
  account.
- The exact hash is kept so the analysis can be reproduced from any authorized
  source. Substitute samples must be documented as a new case.
