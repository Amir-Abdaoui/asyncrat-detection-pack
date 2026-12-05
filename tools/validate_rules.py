#!/usr/bin/env python3
"""Validate YARA and Sigma rule files without executing anything."""

from __future__ import annotations

import argparse
import sys
import uuid
from pathlib import Path
from typing import Any

import yaml


def validate_yara_files(directory: Path) -> list[str]:
    errors: list[str] = []
    try:
        import yara  # type: ignore
    except ImportError:
        return ["yara-python is not installed; cannot validate YARA rules"]

    files = sorted(directory.rglob("*.yar"))
    if not files:
        return [f"No .yar files found in {directory}"]

    for path in files:
        try:
            yara.compile(filepath=str(path))
            print(f"OK   YARA  {path}")
        except Exception as exc:  # noqa: BLE001 - report compile failures
            errors.append(f"YARA syntax error in {path}: {exc}")
    return errors


def validate_sigma_files(directory: Path) -> list[str]:
    errors: list[str] = []
    files = sorted(directory.rglob("*.yml")) + sorted(directory.rglob("*.yaml"))
    if not files:
        return [f"No Sigma files found in {directory}"]

    try:
        from sigma.collection import SigmaCollection  # type: ignore
    except ImportError:
        SigmaCollection = None  # type: ignore[assignment]

    required = {"title", "id", "logsource", "detection", "level"}
    for path in files:
        try:
            data: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"YAML parse error in {path}: {exc}")
            continue

        if not isinstance(data, dict):
            errors.append(f"Sigma rule is not a mapping: {path}")
            continue

        missing = required - data.keys()
        if missing:
            errors.append(f"Missing keys in {path}: {', '.join(sorted(missing))}")
            continue

        try:
            uuid.UUID(str(data["id"]))
        except ValueError:
            errors.append(f"Invalid UUID in {path}: {data['id']}")
            continue

        detection = data.get("detection")
        if not isinstance(detection, dict) or "condition" not in detection:
            errors.append(f"Missing detection.condition in {path}")
            continue

        if SigmaCollection is not None:
            try:
                collection = SigmaCollection.from_yaml(path.read_text(encoding="utf-8"))
                if collection.errors:
                    errors.append(f"pySigma parse errors in {path}: {collection.errors}")
                    continue
            except Exception as exc:  # noqa: BLE001 - report parse failures
                errors.append(f"pySigma parse error in {path}: {exc}")
                continue
            print(f"OK   SIGMA {path} (pySigma)")
        else:
            print(f"OK   SIGMA {path} (YAML only)")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate detection rules.")
    parser.add_argument("--yara-dir", type=Path, default=Path("rules/yara"))
    parser.add_argument("--sigma-dir", type=Path, default=Path("rules/sigma"))
    args = parser.parse_args()

    errors: list[str] = []
    errors.extend(validate_yara_files(args.yara_dir))
    errors.extend(validate_sigma_files(args.sigma_dir))

    if errors:
        print("\nValidation failed:", file=sys.stderr)
        for error in errors:
            print(f" - {error}", file=sys.stderr)
        return 1

    print("\nAll rules validated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
