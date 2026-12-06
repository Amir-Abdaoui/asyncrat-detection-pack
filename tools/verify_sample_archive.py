#!/usr/bin/env python3
"""Inspect and hash a sample archive without extracting it.

The host must never write the raw sample to disk, so this tool streams each
archive member through SHA-256 in memory. It understands the ZipCrypto archives
that public sandboxes produce (password ``infected``) and falls back to plain
ZIPs.

Typical use:

    python tools/verify_sample_archive.py infected.zip \
        --password infected \
        --expect 06899071233D61009A64C726A4523AA13D81C2517A0486CC99AC5931837008E5

Exit codes: 0 = verified, 1 = mismatch or unreadable archive.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

CHUNK = 1024 * 1024


def human(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GB"


def hash_member(archive: zipfile.ZipFile, info: zipfile.ZipInfo, password: bytes | None) -> str:
    digest = hashlib.sha256()
    with archive.open(info, "r", pwd=password) as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hash a sample archive without extracting it")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--password", default="infected")
    parser.add_argument("--expect", help="Expected SHA-256 of the sample")
    parser.add_argument("--list-only", action="store_true", help="Only list members")
    args = parser.parse_args(argv)

    if not args.archive.is_file():
        print(f"error: archive not found: {args.archive}", file=sys.stderr)
        return 1

    password = args.password.encode("utf-8") if args.password else None
    matches = 0

    try:
        with zipfile.ZipFile(args.archive) as archive:
            members = [info for info in archive.infolist() if not info.is_dir()]
            if not members:
                print("error: archive has no files", file=sys.stderr)
                return 1

            for info in members:
                print(f"{human(info.file_size):>10}  {info.filename}")
                if args.list_only:
                    continue
                try:
                    digest = hash_member(archive, info, password)
                except RuntimeError as exc:
                    print(f"  cannot read (bad password?): {exc}", file=sys.stderr)
                    return 1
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

    if args.expect and not args.list_only:
        if matches == 0:
            print("error: no member matched the expected SHA-256", file=sys.stderr)
            return 1
        print("verified: archive contains the expected sample")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
