#!/usr/bin/env python3
"""Scan files with the YARA rules in this repository.

Used for two jobs:

* false-positive checks against a goodware directory
* scoring the analysis sample and its variants

Only reads bytes; it never executes anything.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yara

ROOT = Path(__file__).resolve().parents[1]


def compile_rules(directory: Path) -> yara.Rules:
    files = sorted(directory.rglob("*.yar")) + sorted(directory.rglob("*.yara"))
    if not files:
        raise SystemExit(f"No YARA files found in {directory}")
    return yara.compile(filepaths={path.stem: str(path) for path in files})


def iter_files(root: Path, max_bytes: int) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        try:
            if path.stat().st_size <= max_bytes:
                files.append(path)
        except OSError:
            continue
    return files


def scan_files(files: list[Path], rules: yara.Rules, timeout: int) -> list[dict[str, object]]:
    hits: list[dict[str, object]] = []
    for path in files:
        try:
            matches = rules.match(str(path), timeout=timeout)
        except yara.TimeoutError:
            hits.append({"path": str(path), "rules": ["<timeout>"], "tags": []})
            continue
        except yara.Error:
            continue
        if matches:
            hits.append({
                "path": str(path),
                "rules": sorted(match.rule for match in matches),
                "tags": sorted({tag for match in matches for tag in match.tags}),
            })
    return hits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan a file or directory with this repo's YARA rules")
    parser.add_argument("target", type=Path, help="File or directory to scan")
    parser.add_argument("--rules", type=Path, default=ROOT / "rules" / "yara")
    parser.add_argument("--max-size-mb", type=int, default=50)
    parser.add_argument("--timeout", type=int, default=15)
    parser.add_argument("--json", type=Path, help="Write full results as JSON")
    parser.add_argument(
        "--fail-on-match",
        action="store_true",
        help="Exit with status 1 when at least one rule matches",
    )
    args = parser.parse_args(argv)

    rules = compile_rules(args.rules)
    target = args.target
    if target.is_file():
        files = [target]
    elif target.is_dir():
        files = iter_files(target, args.max_size_mb * 1024 * 1024)
    else:
        raise SystemExit(f"Target does not exist: {target}")

    hits = scan_files(files, rules, args.timeout)
    for hit in hits:
        print(f"MATCH {hit['path']}: {', '.join(hit['rules'])}")
    if not hits:
        print(f"No matches in {target} ({len(files)} files scanned)")

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(hits, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.json}")

    return 1 if hits and args.fail_on_match else 0


if __name__ == "__main__":
    raise SystemExit(main())
