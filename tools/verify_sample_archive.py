#!/usr/bin/env python3
"""Inspect and hash a sample archive without extracting it.

Public sandboxes hand out samples in awkward shapes: a WinZip AES archive
containing a plain ZIP, containing the actual PE. This tool walks that nesting
and streams every file through SHA-256 in memory, so the host never writes raw
malware to disk.

It understands:

- plain ZIP
- WinZip AES ZIP (compression method 99), the format MalwareBazaar uses with
  the password ``infected`` (requires ``pyzipper``)
- nested ZIPs, detected by the ``PK\\x03\\x04`` signature

Typical use:

    python tools/verify_sample_archive.py infected.zip \\
        --password infected \\
        --expect 06899071233D61009A64C726A4523AA13D81C2517A0486CC99AC5931837008E5

Exit codes: 0 = verified (or listed), 1 = mismatch or unreadable archive.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import sys
import zipfile
from pathlib import Path

CHUNK = 1024 * 1024
ZIP_MAGIC = b"PK\x03\x04"
AES_METHOD = 99
MAX_DEPTH = 4


def human(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GB"


def open_archive(data: bytes, password: bytes | None):
    """Open ZIP bytes, preferring an AES-capable implementation when needed."""
    with zipfile.ZipFile(io.BytesIO(data)) as probe:
        needs_aes = any(info.compress_type == AES_METHOD for info in probe.infolist())

    if needs_aes:
        try:
            import pyzipper
        except ImportError:  # pragma: no cover - exercised only without the extra
            raise SystemExit(
                "error: archive uses WinZip AES; install pyzipper "
                "(`python -m pip install pyzipper`)"
            )
        archive = pyzipper.AESZipFile(io.BytesIO(data))
    else:
        archive = zipfile.ZipFile(io.BytesIO(data))

    if password:
        archive.setpassword(password)
    return archive


def walk(data: bytes, password: bytes | None, prefix: str, depth: int):
    """Yield (display_path, size, sha256, payload) for every file in the tree."""
    if depth > MAX_DEPTH:
        raise SystemExit("error: archive nesting is too deep")

    archive = open_archive(data, password)
    try:
        members = [info for info in archive.infolist() if not info.is_dir()]
        for info in members:
            display = f"{prefix}{info.filename}"
            if info.flag_bits & 0x1 and not password:
                raise SystemExit(f"error: {display} is encrypted; pass --password")
            try:
                with archive.open(info) as handle:
                    payload = handle.read()
            except RuntimeError as exc:
                raise SystemExit(f"error: cannot read {display}: {exc}")

            digest = hashlib.sha256(payload).hexdigest()
            if payload[:4] == ZIP_MAGIC:
                yield display, len(payload), digest, None
                yield from walk(payload, None, f"{display}!/", depth + 1)
            else:
                yield display, len(payload), digest, payload
    finally:
        archive.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hash a sample archive without extracting it")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--password", default="infected")
    parser.add_argument("--expect", help="Expected SHA-256 of any file in the tree")
    parser.add_argument("--list-only", action="store_true", help="Only list members")
    args = parser.parse_args(argv)

    if not args.archive.is_file():
        print(f"error: archive not found: {args.archive}", file=sys.stderr)
        return 1

    password = args.password.encode("utf-8") if args.password else None
    matches = 0
    seen = 0

    try:
        for display, size, digest, payload in walk(args.archive.read_bytes(), password, "", 0):
            seen += 1
            kind = ""
            if payload is None:
                kind = "  [archive]"
            elif payload[:2] == b"MZ":
                kind = "  [PE]"
            print(f"{human(size):>10}  {display}{kind}")
            if args.list_only:
                continue
            print(f"  sha256 {digest}")
            if args.expect:
                if digest.lower() == args.expect.lower():
                    print("  MATCH")
                    matches += 1
                else:
                    print("  does not match --expect")
    except zipfile.BadZipFile as exc:
        print(f"error: not a readable ZIP: {exc}", file=sys.stderr)
        return 1
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 1

    if seen == 0:
        print("error: archive has no files", file=sys.stderr)
        return 1

    if args.expect and not args.list_only:
        if matches == 0:
            print("error: no member matched the expected SHA-256", file=sys.stderr)
            return 1
        print("verified: archive contains the expected sample")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
