#!/usr/bin/env python3

import argparse
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


CHECKSUM_MAGIC = 0xB1B0AFBA


def checksum(data):
    padded = data + b"\0" * (-len(data) % 4)
    words = struct.unpack(">%dI" % (len(padded) // 4), padded)
    return sum(words) & 0xFFFFFFFF


def table_records(data):
    table_count = struct.unpack_from(">H", data, 4)[0]
    records = {}
    for index in range(table_count):
        record_offset = 12 + index * 16
        tag, _, offset, length = struct.unpack_from(">4sIII", data, record_offset)
        records[tag.decode("ascii")] = (record_offset, offset, length)
    return records


def set_cff_fixed_pitch(path):
    with tempfile.TemporaryDirectory() as directory:
        directory = Path(directory)
        xml_path = directory / "cff.ttx"
        rebuilt_path = directory / path.name
        subprocess.run(
            ["ttx", "-q", "-t", "CFF ", "-o", str(xml_path), str(path)],
            check=True,
        )
        tree = ET.parse(xml_path)
        values = tree.findall(".//CFFFont/isFixedPitch")
        if len(values) != 1:
            raise ValueError("%s does not have one CFF isFixedPitch value" % path)
        values[0].set("value", "1")
        tree.write(xml_path, encoding="UTF-8", xml_declaration=True)
        subprocess.run(
            ["ttx", "-q", "-m", str(path), "-o", str(rebuilt_path), str(xml_path)],
            check=True,
        )
        return bytearray(rebuilt_path.read_bytes())


def set_fixed_pitch(path):
    data = set_cff_fixed_pitch(path)
    records = table_records(data)
    for required in ("head", "post"):
        if required not in records:
            raise ValueError("%s is missing the %s table" % (path, required))

    post_record, post_offset, post_length = records["post"]
    if post_length < 16:
        raise ValueError("%s has a truncated post table" % path)
    struct.pack_into(">I", data, post_offset + 12, 1)
    struct.pack_into(
        ">I",
        data,
        post_record + 4,
        checksum(bytes(data[post_offset : post_offset + post_length])),
    )

    head_record, head_offset, head_length = records["head"]
    if head_length < 12:
        raise ValueError("%s has a truncated head table" % path)
    struct.pack_into(">I", data, head_offset + 8, 0)
    struct.pack_into(
        ">I",
        data,
        head_record + 4,
        checksum(bytes(data[head_offset : head_offset + head_length])),
    )
    adjustment = (CHECKSUM_MAGIC - checksum(bytes(data))) & 0xFFFFFFFF
    struct.pack_into(">I", data, head_offset + 8, adjustment)

    if checksum(bytes(data)) != CHECKSUM_MAGIC:
        raise ValueError("failed to update %s checksum" % path)
    if struct.unpack_from(">I", data, post_offset + 12)[0] != 1:
        raise ValueError("failed to set fixed-pitch metadata in %s" % path)
    path.write_bytes(data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("font", type=Path)
    args = parser.parse_args()
    set_fixed_pitch(args.font)


if __name__ == "__main__":
    main()
