# YARA rules

These rules are experimental and must be validated against a goodware corpus.

## Rules

| Rule | Purpose | Confidence |
|---|---|---|
| `AsyncRAT_NET_Strings` | .NET PE with AsyncRAT-related namespaces and strings | Medium |
| `AsyncRAT_JS_Loader_Indicators` | JavaScript/HTA loader that fetches and runs a remote payload | Medium |

## Validation status

| Rule | Goodware files | Matches | True positives |
|---|---|---|---|
| `AsyncRAT_NET_Strings` | 56,457 | 0 | Pending sample |
| `AsyncRAT_JS_Loader_Indicators` | 56,457 | 0 | Pending sample |

The loader rule originally matched 30 goodware files (NVIDIA privacy pages and
a Steam bundle) because it accepted generic `ActiveXObject`/`fromCharCode`/
`eval(`. It now requires a script-host plus remote-fetch chain. Details:
`validation/goodware-scan.md`.

## Compile

```powershell
yara -w rules\yara\asyncrat_net_strings.yar <sample>
yara -w rules\yara\asyncrat_js_loader.yar <sample>
```

## Notes

- `AsyncRAT_NET_Strings` requires a .NET PE and at least two family-related strings.
- `AsyncRAT_JS_Loader_Indicators` requires `WScript.Shell` plus a remote-fetch
  API, and either the `AsyncRAT` string or a base64 download-and-exec chain.
- Do not run YARA against a live malware sample on the host. Use the isolated VM.
- `python tools\scan_yara.py <target>` runs the same rules and can emit JSON for
  the validation tables.
