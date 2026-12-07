# Validation

This directory contains validation templates and results.

## Files

- `goodware-scan.md` - goodware corpus and false-positive notes.
- `variant-matrix.csv` - variant coverage table.

## Rules

1. Validate YARA rules against the primary sample.
2. Validate Sigma rules against synthetic fixtures.
3. Test Sigma rules against real telemetry from the lab.
4. Test YARA rules against at least 1,000 goodware PE files.
5. Test against available AsyncRAT variants.
6. Record every false positive and false negative.

## Status

| Check | Status |
|---|---|
| YARA compile | Complete - `tools/validate_rules.py` passes |
| Sigma parse | Complete - `pySigma` conversion passes |
| Primary sample detection | Pending (in-guest scan after install completes) |
| Goodware scan | In progress - 56,457 files scanned on host, 0 matches |
| Variant coverage | Pending |
| Backend conversion | Pending |

## Goodware result snapshot

| Rule | Corpus files | Matches | Notes |
|---|---:|---:|
| `AsyncRAT_NET_Strings` | 56,457 | 0 | No AsyncRAT family strings in goodware |
| `AsyncRAT_JS_Loader_Indicators` | 56,457 | 0 | After loader-chain tuning (was 30 FPs) |

See `goodware-scan.md` for the tuning notes and false-positive table.
