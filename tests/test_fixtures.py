from __future__ import annotations

import json
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"
REQUIRED_KEYS = {"EventID", "Computer", "Image"}


def test_all_fixtures_are_valid_json() -> None:
    files = sorted(FIXTURES.rglob("*.json"))
    assert files, "No fixtures found"

    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(data, dict), f"{path} is not a JSON object"
        missing = REQUIRED_KEYS - data.keys()
        assert not missing, f"{path} missing keys: {sorted(missing)}"
