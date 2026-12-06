#!/usr/bin/env python3
"""Create a 1.44 MB FAT12 floppy image that carries Autounattend.xml.

Windows Setup looks for ``Autounattend.xml`` on the root of removable media.
VMware can attach a raw floppy image, which is the simplest way to hand the
answer file to the installer without modifying the ISO.

The image is intentionally built with no third-party dependencies.

Usage:
    python tools/make_answer_floppy.py lab/vmware/Autounattend.xml lab/vmware/Autounattend.flp
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

SECTOR = 512
SECTORS_PER_TRACK = 18
HEADS = 2
TOTAL_SECTORS = 2880
RESERVED_SECTORS = 1
FAT_COUNT = 2
FAT_SECTORS = 9
ROOT_ENTRIES = 224
ROOT_SECTORS = (ROOT_ENTRIES * 32) // SECTOR
DATA_START = RESERVED_SECTORS + FAT_COUNT * FAT_SECTORS + ROOT_SECTORS
SECTORS_PER_CLUSTER = 1
CLUSTER_BYTES = SECTOR * SECTORS_PER_CLUSTER

FIXED_DATE = ((2026 - 1980) << 9) | (1 << 5) | 1  # 2026-01-01
FIXED_TIME = 0


def short_name(long_name: str) -> bytes:
    base, _, ext = long_name.upper().partition(".")
    base = base[:6] + "~1" if len(base) > 8 else base
    return f"{base:<8}{ext[:3]:<3}".encode("ascii")


def lfn_checksum(short: bytes) -> int:
    checksum = 0
    for byte in short:
        checksum = (((checksum & 1) << 7) + (checksum >> 1) + byte) & 0xFF
    return checksum


def lfn_entries(long_name: str, short: bytes) -> list[bytes]:
    checksum = lfn_checksum(short)
    chars = list(long_name) + ["\x00"]
    while len(chars) % 13:
        chars.append("\uffff")
    groups = [chars[i : i + 13] for i in range(0, len(chars), 13)]

    entries: list[bytes] = []
    for index in range(len(groups), 0, -1):
        sequence = index | (0x40 if index == len(groups) else 0)
        part = groups[index - 1]
        entry = bytearray(32)
        entry[0] = sequence
        entry[1:11] = "".join(part[0:5]).encode("utf-16-le")
        entry[11] = 0x0F
        entry[12] = 0
        entry[13] = checksum
        entry[14:26] = "".join(part[5:11]).encode("utf-16-le")
        entry[26:28] = b"\x00\x00"
        entry[28:32] = "".join(part[11:13]).encode("utf-16-le")
        entries.append(bytes(entry))
    return entries


def dir_entry(short: bytes, attr: int, first_cluster: int, size: int) -> bytes:
    entry = bytearray(32)
    entry[0:11] = short
    entry[11] = attr
    struct.pack_into("<H", entry, 14, FIXED_TIME)
    struct.pack_into("<H", entry, 16, FIXED_DATE)
    struct.pack_into("<H", entry, 18, FIXED_DATE)
    struct.pack_into("<H", entry, 20, 0)
    struct.pack_into("<H", entry, 22, FIXED_TIME)
    struct.pack_into("<H", entry, 24, FIXED_DATE)
    struct.pack_into("<H", entry, 26, first_cluster)
    struct.pack_into("<I", entry, 28, size)
    return bytes(entry)


def fat12_set(fat: bytearray, cluster: int, value: int) -> None:
    offset = cluster * 3 // 2
    if cluster & 1:
        fat[offset] = (fat[offset] & 0x0F) | ((value << 4) & 0xF0)
        fat[offset + 1] = (value >> 4) & 0xFF
    else:
        fat[offset] = value & 0xFF
        fat[offset + 1] = (fat[offset + 1] & 0xF0) | ((value >> 8) & 0x0F)


def boot_sector() -> bytes:
    boot = bytearray(SECTOR)
    boot[0:3] = b"\xEB\x3C\x90"
    boot[3:11] = b"MSDOS5.0"
    struct.pack_into("<H", boot, 11, SECTOR)
    boot[13] = SECTORS_PER_CLUSTER
    struct.pack_into("<H", boot, 14, RESERVED_SECTORS)
    boot[16] = FAT_COUNT
    struct.pack_into("<H", boot, 17, ROOT_ENTRIES)
    struct.pack_into("<H", boot, 19, TOTAL_SECTORS)
    boot[21] = 0xF0
    struct.pack_into("<H", boot, 22, FAT_SECTORS)
    struct.pack_into("<H", boot, 24, SECTORS_PER_TRACK)
    struct.pack_into("<H", boot, 26, HEADS)
    struct.pack_into("<I", boot, 28, 0)
    struct.pack_into("<I", boot, 32, 0)
    boot[38] = 0x29
    struct.pack_into("<I", boot, 39, 0x41534E43)
    boot[43:54] = b"ASYNC-FLOPY"
    boot[54:62] = b"FAT12   "
    boot[510:512] = b"\x55\xAA"
    return bytes(boot)


def build_image(files: list[tuple[str, bytes]]) -> bytes:
    image = bytearray(TOTAL_SECTORS * SECTOR)
    fat = bytearray(FAT_SECTORS * SECTOR)
    fat[0] = 0xF0
    fat[1] = 0xFF
    fat[2] = 0xFF
    root = bytearray(ROOT_SECTORS * SECTOR)
    root_index = 0
    next_cluster = 2

    for long_name, payload in files:
        short = short_name(long_name)
        clusters = max(1, (len(payload) + CLUSTER_BYTES - 1) // CLUSTER_BYTES)
        first_cluster = next_cluster
        for i in range(clusters):
            cluster = next_cluster + i
            fat12_set(fat, cluster, cluster + 1 if i < clusters - 1 else 0xFFF)
            chunk = payload[i * CLUSTER_BYTES : (i + 1) * CLUSTER_BYTES]
            offset = (DATA_START + (cluster - 2) * SECTORS_PER_CLUSTER) * SECTOR
            image[offset : offset + len(chunk)] = chunk
        next_cluster += clusters

        for entry in lfn_entries(long_name, short):
            root[root_index * 32 : root_index * 32 + 32] = entry
            root_index += 1
        root[root_index * 32 : root_index * 32 + 32] = dir_entry(
            short, 0x20, first_cluster, len(payload)
        )
        root_index += 1

    image[0:SECTOR] = boot_sector()
    fat_start = RESERVED_SECTORS * SECTOR
    for copy in range(FAT_COUNT):
        start = fat_start + copy * FAT_SECTORS * SECTOR
        image[start : start + len(fat)] = fat
    root_start = (RESERVED_SECTORS + FAT_COUNT * FAT_SECTORS) * SECTOR
    image[root_start : root_start + len(root)] = root
    return bytes(image)


def main(argv: list[str]) -> int:
    source = Path(argv[1]) if len(argv) > 1 else Path("lab/vmware/Autounattend.xml")
    target = Path(argv[2]) if len(argv) > 2 else Path("lab/vmware/Autounattend.flp")

    payload = source.read_bytes()
    if len(payload) > (TOTAL_SECTORS - DATA_START) * SECTOR:
        print("Answer file is too large for a 1.44 MB floppy image", file=sys.stderr)
        return 1

    image = build_image([("Autounattend.xml", payload)])
    target.write_bytes(image)
    print(f"Wrote {target} ({len(image)} bytes) containing {source.name} ({len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
