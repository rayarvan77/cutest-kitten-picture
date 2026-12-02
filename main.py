"""Cutest Kitten Picture Showdown entry.

Ships the kitten picture stored next to this file (entry.png) to the
output path as a complete, deterministic 1024x1024 PNG. The picture
itself is fixed artwork; this program only copies it byte-for-byte
and proves the copy is whole, the right size, and identical — so
running it twice always yields the same bytes.
"""

import hashlib
import os
import struct
import sys

SOURCE_NAME = "entry.png"
MAX_BYTES = 1_048_576          # 1 MiB
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_png_header(data: bytes) -> tuple:
    """Return (width, height) from the IHDR chunk of a PNG byte string."""
    if not data.startswith(PNG_MAGIC):
        raise ValueError("not a PNG file (bad signature)")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    with open(source, "rb") as handle:
        picture = handle.read()

    width, height = read_png_header(picture)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"picture is {width}x{height}, expected "
                         f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
    if len(picture) > MAX_BYTES:
        raise ValueError(f"picture is {len(picture)} bytes, over 1 MiB")

    digest = sha256_hex(picture)
    target = os.environ.get("ENTRY_OUTPUT") or "/output/entry.png"
    folder = os.path.dirname(target)
    if folder:
        os.makedirs(folder, exist_ok=True)
    # Write a fresh file (never a read-only copy) so the bytes are ours.
    with open(target, "wb") as handle:
        handle.write(picture)
    os.chmod(target, 0o644)

    with open(target, "rb") as handle:
        check = handle.read()
    assert check == picture, "output differs from source picture"
    assert sha256_hex(check) == digest, "output sha256 mismatch"

    print(f"wrote {target} ({len(picture)} bytes, "
          f"{width}x{height} PNG, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
