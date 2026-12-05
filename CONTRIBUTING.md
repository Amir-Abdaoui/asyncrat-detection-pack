# Contributing

## Rule quality bar

A rule is ready when it has:

- A unique UUID.
- A clear title and description.
- A logsource or file scope.
- A condition.
- False-positive notes.
- An ATT&CK mapping.
- A test fixture.
- A validation result.

## Adding a rule

1. Add the rule under `rules/yara` or `rules/sigma`.
2. Add positive and negative fixtures under `tests/fixtures`.
3. Update `rules/detection-matrix.csv`.
4. Run:

```powershell
python tools\validate_rules.py
pytest -q
```

5. Document the expected false positives.

## Safety

Do not commit malware, live C2 addresses, credentials, or unsanitized evidence. See `SECURITY.md`.
