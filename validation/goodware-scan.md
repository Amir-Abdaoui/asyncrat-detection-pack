# Goodware scan

## Corpus

| Source | Path | File count | Notes |
|---|---|---|---|
| Windows system binaries | `C:\Windows\System32` | 23,336 | Files ≤ 5 MB |
| Program Files | `C:\Program Files` | 16,181 | Files ≤ 20 MB |
| Program Files x86 | `C:\Program Files (x86)` | 16,940 | Files ≤ 20 MB |
| **Total** | | **56,457** | Host goodware, real-world mix of PE, HTML, JS and data |

The first corpus pass ran on the analysis host, not inside the VM. It is a
real-world false-positive check, not a substitute for scanning a clean guest.
The VM pass is tracked as a separate row once the guest exists.

## Commands

```powershell
python tools\scan_yara.py "C:\Windows\System32" --max-size-mb 5 --json out\goodware-system32.json
python tools\scan_yara.py "C:\Program Files" --max-size-mb 20 --json out\goodware-programfiles.json
python tools\scan_yara.py "C:\Program Files (x86)" --max-size-mb 20 --json out\goodware-programfiles-x86.json
```

## Results

| Rule | Files scanned | Matches | False positives | Notes |
|---|---|---|---|---|
| `AsyncRAT_NET_Strings` | 56,457 | 0 | 0 | No .NET RAT strings in goodware |
| `AsyncRAT_JS_Loader_Indicators` | 56,457 | 0 | 0 | After tuning; see below |

## False positives

### First run (rule as originally written)

The original loader rule required three of `ActiveXObject`, `WScript.Shell`,
`MSXML2.XMLHTTP`, `fromCharCode`, `AsyncRAT`, and `eval(`, under 1 MB. That
matched **30 goodware files**:

| File | Rule | Why it matched |
|---|---|---|
| `C:\Program Files\NVIDIA Corporation\...\PrivacyPolicy_*.htm` (29 files) | `AsyncRAT_JS_Loader_Indicators` | Bundled HTML contains `ActiveXObject`, `fromCharCode` and `Eval(` for legacy-browser handling |
| `C:\Program Files (x86)\Steam\steamui\libraries\libraries~00299a408.js` | `AsyncRAT_JS_Loader_Indicators` | Minified UI bundle uses `ActiveXObject`, `fromCharCode` and `eval(` |

All 30 were generic script-engine constructs, not loader behavior.

### Tuning action

The rule now requires a **script-host plus remote-fetch chain**:

- `WScript.Shell` **and** at least one of `MSXML2.XMLHTTP`, `Microsoft.XMLHTTP`, `WinHttp.WinHttpRequest`
- **and** either the string `AsyncRAT`, or `ADODB.Stream` + `FromBase64String`, or `.Run(`/`.Exec(` + `FromBase64String`

A regression fixture (`tests/fixtures/goodware/generic-script.js`) contains the
old trigger set and must never match.

## Conclusion

- The tuned rules produce **0 matches across 56,457 goodware files**.
- The loader rule's false positives were caused by generic JavaScript APIs, not
  AsyncRAT behavior; the tuning is documented in the rule metadata.
- Remaining work: repeat the scan inside the clean Windows VM and add the
  analysis sample plus at least one AsyncRAT variant to the true-positive set.
