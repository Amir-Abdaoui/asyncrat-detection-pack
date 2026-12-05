from __future__ import annotations

from pathlib import Path

from tools.validate_rules import validate_sigma_files, validate_yara_files

ROOT = Path(__file__).resolve().parents[1]


def test_yara_rules_compile() -> None:
    errors = validate_yara_files(ROOT / "rules" / "yara")
    assert errors == []


def test_sigma_rules_are_valid() -> None:
    errors = validate_sigma_files(ROOT / "rules" / "sigma")
    assert errors == []
