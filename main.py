#!/usr/bin/env python3
"""Hand-in for make.fun news-image-20261127: THE WORLD IN ONE PAGE.

The deliverable is entry.png, committed next to this file: a single
1024x1024 broadsheet page carrying 38 stories from Friday
27 November 2026, with 13 scenes drawn in code, a dot map, a UTC
timeline and a date-check box.

This program's one job is delivery. It reads the committed PNG,
checks the signature at its head and the IEND chunk at its tail,
then writes the bytes verbatim into the output directory the
harness names ($MAKEFUN_OUTPUT_DIR, or /output when unset) and
confirms the delivered file is byte-identical to the source.
Only the Python 3.13 standard library is used.
"""

import os
import sys

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
SIGNATURE = b"\x89PNG\r\n\x1a\n"
IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def load_page():
    """Return the committed page's bytes, or None when it is not whole."""
    with open(PAGE, "rb") as fh:
        blob = fh.read()
    if not blob.startswith(SIGNATURE):
        return None
    if not blob.endswith(IEND):
        return None
    if len(blob) > 1048576:  # the gate caps the image at 1 MiB
        return None
    return blob


def deliver(blob):
    """Write blob to <output dir>/entry.png; return the path written."""
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip() or "/output"
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    staging = target + ".part"
    with open(staging, "wb") as fh:
        fh.write(blob)
    os.replace(staging, target)
    return target


def run():
    """Load the page, deliver it, verify the delivery. 0 = success."""
    blob = load_page()
    if blob is None:
        print("entry.png is missing or is not a complete PNG",
              file=sys.stderr)
        return 1
    target = deliver(blob)
    with open(target, "rb") as fh:
        landed = fh.read()
    if landed != blob:
        print("delivered file differs from the committed page",
              file=sys.stderr)
        return 1
    print(f"delivered {target}: {len(landed)} bytes, complete PNG, "
          f"identical to the committed page")
    return 0


if __name__ == "__main__":
    sys.exit(run())
