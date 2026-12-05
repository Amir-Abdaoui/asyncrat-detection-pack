# YARA rules

These rules are experimental and must be validated against a goodware corpus.

## Rules

| Rule | Purpose | Confidence |
|---|---|---|
| `AsyncRAT_NET_Strings` | .NET PE with AsyncRAT-related namespaces and strings | Medium |
| `AsyncRAT_JS_Loader_Indicators` | JavaScript/HTA loader indicators | Low |

## Compile

```powershell
yara -w rules\yara\asyncrat_net_strings.yar <sample>
yara -w rules\yara\asyncrat_js_loader.yar <sample>
```

## Notes

- `AsyncRAT_NET_Strings` requires a .NET PE and at least two family-related strings.
- `AsyncRAT_JS_Loader_Indicators` is broad by design. Tune it with surrounding context or additional loader strings.
- Do not run YARA against a live malware sample on the host. Use the isolated VM.
