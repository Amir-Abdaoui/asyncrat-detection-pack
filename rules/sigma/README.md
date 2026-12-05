# Sigma rules

These rules are experimental and require tuning.

## Rules

| Rule | Logsource | ATT&CK |
|---|---|---|
| `proc_creation_user_writable_payload.yml` | process_creation | T1204.002, T1059 |
| `proc_creation_user_writable_child.yml` | process_creation | T1059, T1218 |
| `registry_run_key_user_writable.yml` | registry_set | T1547.001 |
| `network_user_writable_outbound.yml` | network_connection | T1071.001 |

## Validate

```powershell
python tools\validate_rules.py
```

If a Sigma backend is installed, convert the rules to your target query language:

```powershell
sigma convert -t splunk rules\sigma
```

## Test fixtures

Positive and negative event examples are in `tests/fixtures`.

## Tuning notes

- The network rule is intentionally broad. Add destination reputation or signing status in production.
- The registry rule can match legitimate portable applications. Tune by parent process or signer.
- Process-lineage rules should be tested against software installers and updaters.
