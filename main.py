#!/usr/bin/env python3
"""Deliver the hand-in for make.fun news-image-20261127.

The deliverable is entry.png, committed next to this file: one
1024x1024 broadsheet page carrying 35 stories from Friday
27 November 2026, with 13 scenes drawn in code, a dot map, a UTC
timeline and a date-check box.

This program only delivers. It reads the committed PNG, checks the
signature at its head and the IEND chunk at its tail, then copies the
bytes verbatim into the output directory the harness names
($MAKEFUN_OUTPUT_DIR, or /output when the variable is unset) and
confirms the file that landed is byte-identical to the source. Only the
Python 3.13 standard library is used: os and sys, nothing else.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE_PATH = os.path.join(HERE, "entry.png")

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_TAIL = b"\x00\x00\x00\x00IEND\xaeB`\x82"
SIZE_LIMIT = 1048576  # the gate caps the image at 1 MiB


def page_is_whole(blob):
    """True when blob looks like a complete PNG under the size cap."""
    checks = (
        blob.startswith(PNG_MAGIC),
        blob.endswith(PNG_TAIL),
        len(blob) <= SIZE_LIMIT,
    )
    return all(checks)


def read_page():
    """Return the committed page's bytes, or None when it is not whole."""
    with open(PAGE_PATH, "rb") as handle:
        blob = handle.read()
    if not page_is_whole(blob):
        return None
    return blob


def output_dir():
    """The harness output dir, or /output when the variable is unset."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return chosen if chosen else "/output"


def deliver(blob):
    """Write blob to <output dir>/entry.png via a staging file."""
    folder = output_dir()
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.png")
    staging = target + ".part"
    with open(staging, "wb") as handle:
        handle.write(blob)
    os.replace(staging, target)
    return target


def main():
    """Load the page, deliver it, verify the delivery. 0 means success."""
    blob = read_page()
    if blob is None:
        print("entry.png is missing or is not a complete PNG",
              file=sys.stderr)
        return 1
    target = deliver(blob)
    with open(target, "rb") as handle:
        landed = handle.read()
    if landed != blob:
        print("delivered file differs from the committed page",
              file=sys.stderr)
        return 1
    print(f"delivered {target}: {len(landed)} bytes, complete PNG, "
          f"identical to the committed page")
    return 0


if __name__ == "__main__":
    sys.exit(main())
