from __future__ import annotations

import hashlib
import io
import zipfile
from pathlib import Path

import pytest

from tools.verify_sample_archive import main

PAYLOAD = b"MZ" + b"\x00" * 2048


def make_zip_bytes(name: str = "sample.exe", data: bytes = PAYLOAD) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(name, data)
    return buffer.getvalue()


def make_zip(path: Path, name: str = "sample.exe", data: bytes = PAYLOAD) -> str:
    path.write_bytes(make_zip_bytes(name, data))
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


def test_nested_zip_is_walked(tmp_path: Path, capsys) -> None:
    """MalwareBazaar ships a ZIP inside a ZIP; the inner PE must be found."""
    inner = make_zip_bytes("AsyncRAT/AsyncRAT.exe")
    archive = tmp_path / "infected.zip"
    with zipfile.ZipFile(archive, "w") as outer:
        outer.writestr(hashlib.sha256(inner).hexdigest(), inner)

    digest = hashlib.sha256(PAYLOAD).hexdigest()
    status = main([str(archive), "--password", "", "--expect", digest])

    out = capsys.readouterr().out
    assert status == 0
    assert "!/AsyncRAT/AsyncRAT.exe" in out
    assert "MATCH" in out


def test_aes_archive_is_supported(tmp_path: Path, capsys) -> None:
    pyzipper = pytest.importorskip("pyzipper")

    archive = tmp_path / "infected.zip"
    with pyzipper.AESZipFile(archive, "w", compression=pyzipper.ZIP_DEFLATED, encryption=pyzipper.WZ_AES) as handle:
        handle.setpassword(b"infected")
        handle.writestr("sample.exe", PAYLOAD)

    digest = hashlib.sha256(PAYLOAD).hexdigest()
    status = main([str(archive), "--password", "infected", "--expect", digest])

    assert status == 0
    assert "MATCH" in capsys.readouterr().out


def test_aes_archive_without_password_fails(tmp_path: Path) -> None:
    pyzipper = pytest.importorskip("pyzipper")

    archive = tmp_path / "infected.zip"
    with pyzipper.AESZipFile(archive, "w", compression=pyzipper.ZIP_DEFLATED, encryption=pyzipper.WZ_AES) as handle:
        handle.setpassword(b"infected")
        handle.writestr("sample.exe", PAYLOAD)

    assert main([str(archive), "--password", ""]) == 1
