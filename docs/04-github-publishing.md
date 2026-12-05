# Publishing to GitHub

## Pre-flight

- [ ] Git and GitHub CLI are installed.
- [ ] `gh auth status` shows an authenticated account.
- [ ] Repository name is `asyncrat-detection-pack`.
- [ ] Repository visibility is public.
- [ ] No malware samples are present.
- [ ] No live C2 addresses are present.
- [ ] No unsanitized PCAPs, EVTX files, or memory dumps are present.
- [ ] No personal usernames, hostnames, IP addresses, or paths are present.
- [ ] No credentials, tokens, or API keys are present.
- [ ] The disclaimer is present.

## Sanitization checklist

Run from the repository root:

```powershell
git status --short
Get-ChildItem -Recurse -File | Where-Object {
  $_.Extension -in '.exe','.dll','.sys','.zip','.7z','.iso','.vmdk','.pcap','.pcapng','.evtx','.raw','.mem'
} | Select-Object FullName, Length
```

If a sensitive file appears, remove it and add the pattern to `.gitignore` before committing.

## Create and push

```powershell
gh auth login
gh auth status
git add .
git commit -m "Initial AsyncRAT detection pack scaffold"
gh repo create asyncrat-detection-pack --public --source=. --remote=origin --push
```

## After publishing

- Add repository description and topics: `malware-analysis`, `detection-engineering`, `yara`, `sigma`, `asyncrat`, `threat-detection`.
- Enable security advisories.
- Create a `v0.1.0` release.
- Add the README link to the LinkedIn post.
- Do not attach malware samples to releases.

## If Git identity is missing

Set a repository-local identity:

```powershell
git config user.name "Your Name"
git config user.email "your-github-email@example.com"
```

Use the email associated with your GitHub account if you want commit attribution.
