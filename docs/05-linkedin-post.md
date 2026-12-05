# LinkedIn post draft

Replace the bracketed values with real results. Do not include live malware, active C2 addresses, or unverified indicators.

## Option A: Short technical post

> Most malware writeups stop at IOCs.
>
> I wanted to know whether the detections actually work.
>
> I analysed a public AsyncRAT sample in an isolated Windows lab, mapped its behavior to ATT&CK, and wrote YARA + Sigma rules based on process lineage, persistence, and network behavior—not just the hash.
>
> Validation:
> - [X/Y] AsyncRAT variants detected
> - [Z] false positives across [N] goodware files
> - Rules tested in [Splunk/Elastic]
>
> The biggest lesson: [the most reliable signal] was more durable than [the obvious indicator].
>
> Repo and report: [link]
>
> #MalwareAnalysis #DetectionEngineering #YARA #Sigma #CyberSecurity

## Option B: Demo-first post

> I built a small detection lab for AsyncRAT and tested the rules instead of assuming they work.
>
> The demo shows:
> 1. Sample execution in an isolated Windows VM
> 2. Sysmon telemetry
> 3. Sigma rule firing
> 4. ATT&CK mapping
> 5. Validation against goodware and variants
>
> Result: [summary]
>
> Full analysis and rules: [link]
>
> Feedback welcome—especially if you would tune the rules differently.

## Visual assets

- Lab architecture diagram.
- Process tree screenshot.
- Sigma rule + alert screenshot.
- ATT&CK Navigator heatmap.
- Validation table.
- 60–90 second screen recording.

## Do not post

- Live malware binaries or download links.
- Active C2 domains or IPs.
- Unredacted hostnames, usernames, or internal IPs.
- Unverified IOCs presented as confirmed.
