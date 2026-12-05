from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def run_sigma_match(event_path: Path, category: str) -> int:
    command = [
        sys.executable,
        "-m",
        "sigma.cli.main",
        "match",
        str(ROOT / "rules" / "sigma"),
        "-e",
        str(event_path),
        "--format",
        "json",
        "--category",
        category,
        "--product",
        "windows",
        "--fail-on-match",
        "--quiet",
    ]
    return subprocess.run(command, cwd=ROOT, check=False).returncode


@pytest.mark.parametrize(
    ("fixture", "category"),
    [
        ("proc_creation_user_writable_payload.json", "process_creation"),
        ("proc_creation_user_writable_child.json", "process_creation"),
        ("registry_run_key_user_writable.json", "registry_set"),
        ("network_user_writable_outbound.json", "network_connection"),
    ],
)
def test_positive_fixture_matches(fixture: str, category: str) -> None:
    assert run_sigma_match(FIXTURES / "positive" / fixture, category) == 1


@pytest.mark.parametrize(
    ("fixture", "category"),
    [
        ("proc_creation_user_writable_payload.json", "process_creation"),
        ("proc_creation_user_writable_child.json", "process_creation"),
        ("registry_run_key_user_writable.json", "registry_set"),
        ("network_user_writable_outbound.json", "network_connection"),
    ],
)
def test_negative_fixture_does_not_match(fixture: str, category: str) -> None:
    assert run_sigma_match(FIXTURES / "negative" / fixture, category) == 0
