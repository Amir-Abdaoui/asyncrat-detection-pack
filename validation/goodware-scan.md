# Goodware scan

## Corpus

| Source | Path | File count | Notes |
|---|---|---|---|
| Windows system binaries | `C:\Windows\System32` | | |
| Program Files | `C:\Program Files` | | |
| Program Files x86 | `C:\Program Files (x86)` | | |
| Signed installers | | | |
| .NET applications | | | |

Target: at least 1,000 PE files.

## Commands

Run inside the clean Windows VM or against a copied corpus, never against the malware sample directory:

```powershell
yara -r rules\yara\asyncrat_net_strings.yar C:\Windows\System32
yara -r rules\yara\asyncrat_js_loader.yar C:\Windows\System32
```

## Results

| Rule | Files scanned | Matches | False positives | Notes |
|---|---|---|---|---|
| `AsyncRAT_NET_Strings` | | | | |
| `AsyncRAT_JS_Loader_Indicators` | | | | |

## False positives

| File | SHA256 | Rule | Why it matched | Tuning action |
|---|---|---|---|---|
| | | | | |

## Conclusion

- 
