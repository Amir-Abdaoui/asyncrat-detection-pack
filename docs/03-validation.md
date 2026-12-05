# Validation plan

## Goals

- Prove the YARA rules detect the primary sample.
- Measure false positives on a goodware corpus.
- Test whether the Sigma rules generalize to variants.
- Document gaps honestly.

## Goodware corpus

Use a clean Windows 11 VM snapshot. Collect:

- `C:\Windows\System32` executables.
- `C:\Program Files` and `C:\Program Files (x86)` executables.
- A small set of signed installers and portable applications.
- Common .NET applications.

Target: at least 1,000 PE files.

Do not scan malware or unrelated sensitive files.

## Variant matrix

For each AsyncRAT sample:

| Field | Value |
|---|---|
| SHA256 | |
| Source | |
| First seen | |
| Packed | |
| YARA hit | |
| Sigma process rule | |
| Sigma registry rule | |
| Sigma network rule | |
| Notes | |

Aim for three to five variants. If variants are unavailable, document the limitation and use a benign behavior emulator for telemetry tests.

## Synthetic fixtures

The `tests/fixtures` directory contains JSON event examples for positive and negative cases. These are not malware. They are used to keep the rule expectations explicit.

## Metrics

- True positives on the primary sample.
- Variant coverage: detected / total.
- False positives on goodware.
- False-positive rate per rule.
- Backend compatibility: Splunk, Elastic, or both.

## CI validation

The GitHub Actions workflow:

1. Installs Python dependencies.
2. Compiles YARA rules.
3. Validates Sigma rule structure.
4. Runs unit tests.
5. Optionally converts Sigma rules to a target backend.

CI must never download or execute malware.
