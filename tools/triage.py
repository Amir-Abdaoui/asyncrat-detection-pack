#!/usr/bin/env python3
"""Safe static triage for a single file.

This tool never executes the target. It computes hashes, identifies common
file types, and extracts basic PE metadata when pefile is available.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MAGIC_TYPES = [
    (b"MZ", "PE"),
    (b"\x7fELF", "ELF"),
    (b"%PDF", "PDF"),
    (b"PK\x03\x04", "ZIP"),
    (b"Rar!\x1a\x07", "RAR"),
    (b"7z\xbc\xaf\x27\x1c", "7Z"),
    (b"\xd0\xcf\x11\xe0", "OLE"),
    (b"\x1f\x8b", "GZIP"),
]

MACHINES = {
    0x014C: "x86",
    0x8664: "x64",
    0xAA64: "ARM64",
    0x01C0: "ARM",
    0x01C4: "ARMv7",
}

SUBSYSTEMS = {
    1: "NATIVE",
    2: "WINDOWS_GUI",
    3: "WINDOWS_CUI",
    9: "WINDOWS_CE_GUI",
    10: "EFI_APPLICATION",
    11: "EFI_BOOT_SERVICE_DRIVER",
    12: "EFI_RUNTIME_DRIVER",
}


def shannon_entropy(data: bytes) -> float:
    """Return the Shannon entropy of a byte string."""
    if not data:
        return 0.0
    counts = Counter(data)
    length = len(data)
    return -sum((count / length) * math.log2(count / length) for count in counts.values())


def identify_type(head: bytes) -> str:
    for magic, name in MAGIC_TYPES:
        if head.startswith(magic):
            return name
    return "unknown"


def hash_file(path: Path) -> dict[str, str]:
    sha256 = hashlib.sha256()
    sha1 = hashlib.sha1()
    md5 = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            sha256.update(chunk)
            sha1.update(chunk)
            md5.update(chunk)
    return {
        "sha256": sha256.hexdigest(),
        "sha1": sha1.hexdigest(),
        "md5": md5.hexdigest(),
    }


def pe_info(path: Path) -> dict[str, Any]:
    try:
        import pefile  # type: ignore
    except ImportError:
        return {"available": False, "reason": "pefile is not installed"}

    try:
        pe = pefile.PE(str(path), fast_load=True)
        pe.parse_data_directories(
            directories=[
                pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"],
                pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_COM_DESCRIPTOR"],
            ]
        )
    except Exception as exc:  # noqa: BLE001 - triage should report, not crash
        return {"available": False, "reason": f"pefile failed: {exc}"}

    try:
        com_descriptor = pe.OPTIONAL_HEADER.DATA_DIRECTORY[14]
        is_dotnet = com_descriptor.VirtualAddress != 0
        import_count = 0
        if hasattr(pe, "DIRECTORY_ENTRY_IMPORT"):
            import_count = len(pe.DIRECTORY_ENTRY_IMPORT)

        timestamp = pe.FILE_HEADER.TimeDateStamp
        try:
            compile_time = datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()
        except (OverflowError, OSError, ValueError):
            compile_time = None

        sections = []
        for section in pe.sections:
            name = section.Name.rstrip(b"\x00").decode("utf-8", errors="replace")
            sections.append(
                {
                    "name": name,
                    "virtual_size": int(section.Misc_VirtualSize),
                    "raw_size": int(section.SizeOfRawData),
                    "entropy": round(float(section.get_entropy()), 4),
                }
            )

        return {
            "available": True,
            "machine": MACHINES.get(pe.FILE_HEADER.Machine, hex(pe.FILE_HEADER.Machine)),
            "subsystem": SUBSYSTEMS.get(
                pe.OPTIONAL_HEADER.Subsystem, str(pe.OPTIONAL_HEADER.Subsystem)
            ),
            "compile_time_utc": compile_time,
            "is_dotnet": is_dotnet,
            "import_count": import_count,
            "section_count": len(sections),
            "sections": sections,
        }
    finally:
        pe.close()


def triage_file(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Not a file: {path}")

    size = path.stat().st_size
    with path.open("rb") as handle:
        head = handle.read(4096)
        sample = handle.read(1024 * 1024)

    result: dict[str, Any] = {
        "path": str(path),
        "size_bytes": size,
        "file_type": identify_type(head),
        "entropy_sample": round(shannon_entropy(sample), 4),
        **hash_file(path),
    }
    result["pe"] = pe_info(path)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Safe static triage for one file.")
    parser.add_argument("sample", type=Path, help="Path to the file to inspect")
    parser.add_argument("--out", type=Path, help="Write JSON output to this path")
    args = parser.parse_args()

    result = triage_file(args.sample)
    payload = json.dumps(result, indent=2)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload + "\n", encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
