# This file is part of PrivTool, see <https://github.com/MestreLion/privtool>
# License: GPLv3 or later, at your choice.

"""Reader for PREDIT PRECS.DAT preset databases."""

from dataclasses import dataclass
from pathlib import Path


BUNDLED_DATABASE = Path(__file__).with_name("PRECS.DAT")


@dataclass(frozen=True)
class Preset:
    name: str
    data: bytes
    description: str
    active: bool


def read_presets(path):
    raw = Path(path).read_bytes()
    presets = []
    for start in _entry_starts(raw):
        pos = start + 4

        if pos + 4 > len(raw) or raw[pos:pos + 3] != b"K&W":
            continue
        record_size = raw[pos + 3]
        pos += 4

        if record_size == 1:
            name = "F"
            data = raw[pos:pos + record_size]
            pos += record_size
        else:
            name_end = raw.find(b"\0", pos)
            if name_end < 0:
                continue
            name = raw[pos:name_end].decode("ascii", "replace")
            pos = name_end + 1

            if pos >= len(raw) or raw[pos] != 0:
                continue
            pos += 1

            if pos + 2 > len(raw):
                continue
            data_size = int.from_bytes(raw[pos:pos + 2], "big")
            pos += 2

            data = raw[pos:pos + data_size]
            pos += data_size

        description_end = pos
        while description_end + 1 < len(raw):
            if raw[description_end:description_end + 2] == b"\0\0":
                break
            description_end += 1

        description = raw[pos:description_end].decode("ascii", "replace").rstrip("\0")
        presets.append(Preset(
            name=name,
            data=data,
            description=description,
            active=raw[start:start + 4] == b"\xff\xff\xff\xff",
        ))

    return presets


def _entry_starts(raw):
    marker = b"\xff\xff\xff\xff"
    return [index for index in range(len(raw) - 3) if raw[index:index + 4] == marker]
