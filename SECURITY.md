# Security and safe-handling policy

## Scope

This repository contains defensive analysis notes, detection rules, and lab automation. It does **not** contain malware binaries, live command-and-control infrastructure, credentials, or production data.

## Safe handling requirements

- Analyse samples only in a dedicated, isolated VM.
- Use host-only networking with a controlled network simulator.
- Take a VM snapshot before every detonation.
- Disable shared folders, clipboard sharing, drag-and-drop, and USB passthrough.
- Do not analyse samples on a corporate device or a shared network.
- Do not publish live malware, active C2 addresses, or unsanitized packet captures.
- Defang indicators in public documentation, for example `hxxps://example[.]com`.

## Reporting a problem

If you find a safety issue, a false-positive risk in a rule, or accidentally committed sensitive data, open a private security advisory or contact the repository maintainer. Do not open a public issue that contains live malware or sensitive indicators.

## Rule safety

The rules in this repository are experimental. Test them against a representative goodware corpus before deploying them. A detection rule that is too broad can cause operational disruption.
