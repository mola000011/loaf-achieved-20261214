"""Entry point for the Loaf Achieved entry.

The grader runs this program with no network. It copies the committed
picture (entry.png, stored beside this file) into the directory named
by MAKEFUN_OUTPUT_DIR — or, when that variable is unset, into this
file's own directory — and then proves the copy is sound: identical
digest, within the 1 MiB cap, and a 1024x1024 image. The picture is
JPEG bytes (the gate accepts PNG or JPEG); its dimensions are read
from the JPEG SOF marker with the standard library only.
"""

import hashlib
import os
import shutil
import struct
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(BASE, "entry.png")
BYTE_CAP = 1024 * 1024
EXPECTED = (1024, 1024)


def digest_of(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as stream:
        while True:
            chunk = stream.read(65536)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def jpeg_dimensions(path):
    with open(path, "rb") as stream:
        data = stream.read()
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        return None
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return (width, height)
        pos += 2 + length
    return None


def run():
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or BASE
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    if os.path.abspath(target) != os.path.abspath(PAGE):
        shutil.copyfile(PAGE, target)
    if digest_of(target) != digest_of(PAGE):
        print("copied picture differs from the committed picture", file=sys.stderr)
        return 1
    if os.path.getsize(target) > BYTE_CAP:
        print("picture exceeds the 1 MiB cap", file=sys.stderr)
        return 1
    if jpeg_dimensions(target) != EXPECTED:
        print("picture is not a whole 1024x1024 JPEG", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
