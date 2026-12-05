# Project plan

## Objective

Produce a reproducible AsyncRAT analysis and detection pack that demonstrates malware triage, detection engineering, validation, and technical communication.

## Scope

- One primary public AsyncRAT sample.
- Static analysis and isolated dynamic analysis.
- Behavior mapping to MITRE ATT&CK.
- Two YARA rules and four Sigma rules.
- Validation against a goodware corpus and, if available, additional AsyncRAT samples.
- A public report and LinkedIn-ready demo.

## Non-goals

- Building or operating malware.
- Creating persistence or command-and-control tooling.
- Publishing live samples, active C2 infrastructure, or unsanitized captures.
- Production deployment of unvalidated rules.

## 10-day MVP

| Day | Work | Output |
|---|---|---|
| 1 | Build Windows analysis VM, isolate network, install tooling, snapshot | Working lab |
| 2 | Acquire sample, record chain of custody, run static triage | Sample dossier |
| 3 | Static analysis: PE metadata, .NET inspection, strings, capa, FLOSS | Static report |
| 4 | Dynamic analysis: process tree, registry, files, network | Behavior timeline |
| 5 | Map behavior to ATT&CK, draft detection hypotheses | ATT&CK layer |
| 6 | Refine YARA and Sigma rules | Rule set v0.2 |
| 7 | Validate against goodware and available variants | Validation matrix |
| 8 | Write report and README updates | Report v1.0 |
| 9 | Add CI, test fixtures, and demo assets | Detection-as-code pack |
| 10 | Sanitize, publish to GitHub, draft LinkedIn post | Public release |

## Acceptance criteria

- [ ] Lab is reproducible from the documentation.
- [ ] Sample hash and source are recorded.
- [ ] At least two YARA rules compile.
- [ ] At least four Sigma rules parse and convert.
- [ ] Every rule maps to an ATT&CK technique.
- [ ] Every rule has a documented false-positive hypothesis.
- [ ] Validation results include goodware and variant coverage.
- [ ] Repository contains no malware, live C2, credentials, or personal data.
- [ ] A reader can understand the finding in under five minutes.

## Risks

| Risk | Mitigation |
|---|---|
| Sample source unavailable | Use an alternate documented AsyncRAT sample; analyze public reports if needed |
| Sample will not run on Windows 11 | Document compatibility; use a Windows 10 evaluation VM as fallback |
| Network simulation interferes with analysis | Use a dedicated VMnet, snapshot, and controlled INetSim/FakeNet-NG |
| Rules are too broad | Test against goodware; narrow on parent/child process lineage or path |
| Accidental publication of sensitive data | Run the sanitization checklist before every push |
| Time overrun | Ship the MVP first; add CI and variant testing as the enhancement |
