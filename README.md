# AsyncRAT Detection Pack

> End-to-end malware analysis and validated YARA/Sigma detections for a public AsyncRAT sample.

![Status](https://img.shields.io/badge/status-phase%200%20scaffolding-yellow)
![Rules](https://img.shields.io/badge/rules-experimental-orange)
![Platform](https://img.shields.io/badge/platform-Windows%2011-blue)

## Why this project exists

Most malware writeups stop at indicators of compromise. This project goes one step further: it turns observed AsyncRAT behavior into detection content, then validates that content against goodware and additional samples.

The goal is a small, reproducible detection product:

- Analyse one documented AsyncRAT sample in an isolated Windows VM.
- Map behavior to MITRE ATT&CK.
- Write YARA and Sigma rules based on behavior, not only hashes.
- Validate the rules and document false positives.
- Publish the analysis, rules, validation results, and lab workflow.

**No malware samples, live command-and-control infrastructure, VM images, or unsanitized packet captures belong in this repository.**

## Project status

| Phase | Status |
|---|---|
| Repository scaffold | Complete |
| Lab design | Complete |
| Windows analysis VM | Unattended install in progress (`AsyncRAT-Win11-Analysis`) |
| Sample acquisition | Acquired; archive verified in memory against SHA256 `0689…008E5` |
| Static analysis | Pending |
| Dynamic analysis | Pending |
| Rule development | Draft rules present; loader rule tuned, 0 goodware false positives |
| Validation | In progress (56,457 goodware files scanned, 0 matches) |
| Report and LinkedIn post | Draft templates present |

## Lab architecture

```mermaid
flowchart LR
    A[Public AsyncRAT sample] --> B[Isolated Windows 11 VM]
    B --> C[Sysmon / Procmon / Wireshark]
    C --> D[Behavior timeline]
    D --> E[YARA + Sigma rules]
    E --> F[Validation: goodware + variants]
    F --> G[Report + GitHub + LinkedIn]
    H[Kali sensor VM] -. INetSim / Suricata / Zeek .-> B
```

The Windows VM has no NAT, no shared folders, no clipboard, and no drag-and-drop. The Kali VM provides controlled network services and packet capture on a private host-only VMnet.

## What is in this repository

```text
asyncrat-detection-pack/
├─ README.md
├─ analysis/                 # Sample intake, static/dynamic notes, IOCs, report
├─ docs/                     # Lab, validation, publishing, LinkedIn drafts
├─ lab/                      # VM settings, Sysmon config, Kali sensor setup
├─ rules/
│  ├─ yara/                  # Candidate YARA rules
│  └─ sigma/                 # Candidate Sigma rules
├─ tests/                    # Unit tests and event fixtures
├─ tools/                    # Safe static triage and rule validation
├─ validation/               # Goodware and variant validation templates
└─ .github/workflows/        # Detection-as-code CI
```

## Detection coverage

The initial rule set targets these ATT&CK techniques:

| Technique | Detection idea |
|---|---|
| T1204.002 | Office or script host launches a payload from a user-writable directory |
| T1059.001 / T1059.003 / T1059.005 | User-writable process spawns a command or script interpreter |
| T1547.001 | Run/RunOnce key points into a user-writable directory |
| T1071.001 | User-writable process makes outbound HTTP/HTTPS connections |

These rules are **experimental**. They must be tuned against a goodware corpus before production use.

## Quick start

### Validate rules locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python tools\validate_rules.py
pytest -q
```

### Build the lab

Read:

1. `docs/01-lab-setup.md`
2. `lab/windows/README.md`
3. `lab/kali/README.md`
4. `lab/sysmon/README.md`

The Windows guest is built without manual clicks:

```powershell
# 1. Build the answer floppy
python lab\tools\make_answer_floppy.py lab\vmware\Autounattend.xml lab\vmware\Autounattend.flp

# 2. Build the read-only tooling ISO (Sysmon + install script)
powershell -STA -File lab\scripts\New-LabIso.ps1 -Source lab\tools\stage -Destination out\lab-tools.iso

# 3. VM helpers: send keys, click, and capture the VM window
powershell -File lab\scripts\Invoke-VMInput.ps1 -Click -Keys "{ENTER}"
powershell -File lab\scripts\Capture-VMWindow.ps1 -OutFile out\vm.png
```

### Publish to GitHub

After authenticating the GitHub CLI:

```powershell
gh auth login
gh repo create asyncrat-detection-pack --public --source=. --remote=origin --push
```

See `docs/04-github-publishing.md` for the sanitization checklist.

## Sample under analysis

Candidate sample, acquired and verified:

```text
Family: AsyncRAT
SHA256: 06899071233D61009A64C726A4523AA13D81C2517A0486CC99AC5931837008E5
MD5:   97a429c4b6a2cb95ece0ddb24c3c2152
Size:  6,706,688 bytes
Type:  32-bit .NET PE (AsyncRAT 0.5.8.0, build NYAN CAT)
Source: Public sandbox reports (Joe Sandbox 1707422, Triage 261204-yhkmzs1w2k)

The download is a password-protected archive (password `infected`) that wraps
the AsyncRAT builder bundle; the primary payload is
`AsyncRAT/AsyncRAT.exe` inside the nested archive. Verification was performed
in memory with `tools/verify_sample_archive.py`, which walks AES-wrapped and
nested ZIPs without extracting to disk.
```

The sample must be downloaded and handled only inside the isolated Windows VM. Do not submit the binary to this repository.

## Safety

- Use a dedicated analysis VM with a snapshot.
- Use host-only networking and controlled network simulation.
- Do not use a corporate device or a shared network.
- Do not publish live C2 addresses or unverified indicators.
- Defang IOCs in public writeups.
- Follow applicable law and the terms of any sample source.

See `SECURITY.md` and `DISCLAIMER.md`.

## License

MIT for code, rules, and documentation. See `LICENSE`.
