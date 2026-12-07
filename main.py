#!/usr/bin/env python3
"""Emit the one-line codebase roast for the make.fun harness.

Reads entry.txt next to this script and writes it, byte for byte, to
$MAKEFUN_OUTPUT_DIR/entry.txt. Only the standard library is used and no
network access happens anywhere in this program.
"""

import os
import sys

ENTRY_NAME = "entry.txt"
MAX_BYTES = 1024 * 1024  # 1 MiB


def die(message):
    """Print an error and stop with a non-zero exit code."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_entry(path):
    """Return the entry file's bytes, refusing anything oversized or binary."""
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        die(f"cannot stat {ENTRY_NAME}: {exc}")
    if size > MAX_BYTES:
        die(f"{ENTRY_NAME} is {size} bytes, over the 1 MiB limit")
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        die(f"cannot read {ENTRY_NAME}: {exc}")
    if b"\x00" in data:
        die(f"{ENTRY_NAME} contains NUL bytes, so it is not plain text")
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        die(f"{ENTRY_NAME} is not valid UTF-8 text")
    return data


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, ENTRY_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")

    data = read_entry(source)

    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        die(f"cannot create output directory {out_dir!r}: {exc}")

    target = os.path.join(out_dir, ENTRY_NAME)
    try:
        with open(target, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        die(f"cannot write {target}: {exc}")

    try:
        with open(target, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        die(f"cannot re-read {target} for verification: {exc}")
    if written != data:
        die("verification failed: output differs from entry.txt")

    print(f"wrote {target} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
