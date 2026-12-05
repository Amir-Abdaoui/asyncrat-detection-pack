from __future__ import annotations

import hashlib
from pathlib import Path

from tools.triage import identify_type, shannon_entropy, triage_file


def test_identify_type_pe() -> None:
    assert identify_type(b"MZ\x90\x00") == "PE"


def test_identify_type_unknown() -> None:
    assert identify_type(b"not-a-known-format") == "unknown"


def test_shannon_entropy_empty() -> None:
    assert shannon_entropy(b"") == 0.0


def test_shannon_entropy_single_byte_value() -> None:
    assert shannon_entropy(b"A" * 100) == 0.0


def test_triage_file(tmp_path: Path) -> None:
    sample = tmp_path / "sample.bin"
    payload = b"MZ" + b"\x00" * 100
    sample.write_bytes(payload)

    result = triage_file(sample)

    assert result["size_bytes"] == len(payload)
    assert result["file_type"] == "PE"
    assert result["sha256"] == hashlib.sha256(payload).hexdigest()
    assert result["md5"] == hashlib.md5(payload).hexdigest()
    assert result["sha1"] == hashlib.sha1(payload).hexdigest()
    assert "pe" in result
