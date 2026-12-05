#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry — stdlib-only runner.

The cat portrait itself is pre-rendered and shipped in this repository as
``entry.png`` (1024x1024, under the 1 MiB cap). The grading sandbox runs this
program with only the Python standard library available, so this script does
no image generation at all: it validates the bundled PNG against the
competition gate and copies it to the output directory.

Why pre-render? The original entry generated the image with Pillow at run
time, but the grader's sandbox has no Pillow — the program crashed with
``ModuleNotFoundError`` before writing anything. Shipping the finished image
and keeping the runner to the standard library removes that failure mode
entirely: the program now only reads bytes, checks them, and copies them.

Gate (from the competition rules): /output/entry.png must be a whole PNG,
at most 1,048,576 bytes and at most 1024 by 1024 pixels.

Exit code 0 means the image was written and passed the gate; any problem
fails loudly with a non-zero exit so a bad image is never silently graded.
"""

import os
import shutil
import struct
import sys

# Competition gate caps (competition.yaml / RULES.txt).
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024

# PNG magic number: the first 8 bytes of every PNG file.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    """Print an error and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def validate_png(data):
    """Check the PNG signature and read width/height from the IHDR chunk.

    Returns (width, height). Raises SystemExit (non-zero) on any problem.
    """
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        fail("entry.png is not a valid PNG (bad signature)")

    # A PNG is a sequence of chunks: 4-byte length, 4-byte type, data, CRC.
    # The first chunk must be IHDR: 13 bytes of data holding
    # width (4 bytes, big-endian), height (4 bytes, big-endian), and more.
    # struct.unpack with ">II" reads those two fields directly, so no
    # image library is needed to learn the picture's dimensions.
    if len(data) < 33 or data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk where one is expected")

    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    if not os.path.isfile(source):
        fail(f"entry.png not found next to main.py ({source})")

    with open(source, "rb") as handle:
        data = handle.read()

    if len(data) > MAX_BYTES:
        fail(
            f"entry.png is {len(data)} bytes, over the 1,048,576-byte cap"
        )

    width, height = validate_png(data)

    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        fail(
            f"entry.png is {width}x{height}, over the 1024x1024 cap"
        )

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")

    shutil.copyfile(source, destination)
    os.chmod(destination, 0o644)

    print(
        f"wrote {destination}: {width}x{height} PNG, {len(data)} bytes"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
