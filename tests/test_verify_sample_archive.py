from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

from tools.verify_sample_archive import main

PAYLOAD = b"MZ" + b"\x00" * 2048


def make_zip(path: Path, name: str = "sample.exe", data: bytes = PAYLOAD) -> str:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(name, data)
    return hashlib.sha256(data).hexdigest()


def test_matching_hash_verifies(tmp_path: Path, capsys) -> None:
    archive = tmp_path / "infected.zip"
    digest = make_zip(archive)

    status = main([str(archive), "--password", "", "--expect", digest])

    assert status == 0
    assert "MATCH" in capsys.readouterr().out


def test_mismatched_hash_fails(tmp_path: Path, capsys) -> None:
    archive = tmp_path / "infected.zip"
    make_zip(archive)

    status = main([str(archive), "--password", "", "--expect", "00" * 32])

    assert status == 1
    assert "no member matched" in capsys.readouterr().err


def test_list_only_does_not_hash(tmp_path: Path, capsys) -> None:
    archive = tmp_path / "infected.zip"
    make_zip(archive, name="dropper.bin")

    status = main([str(archive), "--list-only"])

    out = capsys.readouterr().out
    assert status == 0
    assert "dropper.bin" in out
    assert "sha256" not in out


def test_missing_archive_fails(tmp_path: Path) -> None:
    assert main([str(tmp_path / "nope.zip")]) == 1
