# Validation

This directory contains validation templates and results.

## Files

- `goodware-scan.md` — goodware corpus and false-positive notes.
- `variant-matrix.csv` — variant coverage table.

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
| YARA compile | Pending |
| Sigma parse | Pending |
| Primary sample detection | Pending |
| Goodware scan | Pending |
| Variant coverage | Pending |
| Backend conversion | Pending |
