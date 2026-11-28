#!/usr/bin/env python3
"""Deliver the front page for news-image-20261127.

The artwork itself — the poster "THE WORLD IN ONE IMAGE - FRIDAY,
NOVEMBER 27, 2026", eight verified stories arranged around a central
globe — is committed to this repository as entry.png, and gen.py holds
the story data it was composed from. Nothing here redraws anything:
this entrypoint's single job is to place a byte-identical copy of
entry.png into whichever output directory the grader supplies, so a
repeat run can never drift from the shipped page.

Only the standard library is used: os, shutil, sys.
"""

import os
import shutil
import sys

PAGE_NAME = "entry.png"
FALLBACK_OUTPUT_DIR = "/output"


def page_source() -> str:
    """Absolute path of the entry.png committed beside this file."""
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(repo_dir, PAGE_NAME)


def output_dir() -> str:
    """Where the grader wants the page: $MAKEFUN_OUTPUT_DIR, else /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or FALLBACK_OUTPUT_DIR


def deliver(source: str, target_dir: str) -> str:
    """Copy the page into target_dir and return the destination path."""
    os.makedirs(target_dir, exist_ok=True)
    destination = os.path.join(target_dir, PAGE_NAME)
    shutil.copyfile(source, destination)
    return destination


def main() -> int:
    source = page_source()
    if not os.path.isfile(source):
        print("entry.png is missing from the repository", file=sys.stderr)
        return 1
    destination = deliver(source, output_dir())
    print("wrote", destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
