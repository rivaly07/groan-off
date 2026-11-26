#!/usr/bin/env python3
"""Write the repository's single-line joke to the grading output path."""

from pathlib import Path
import argparse
import os
import sys


ENTRY = Path(__file__).resolve().parent / "entry" / "line.txt"


def read_joke() -> str:
    try:
        text = ENTRY.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot read {ENTRY}: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if not text:
        raise ValueError("entry must not be empty")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must contain exactly one line")
    if len(text) > 140:
        raise ValueError(f"entry is {len(text)} characters; maximum is 140")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--bare", action="store_true", help="print only the joke; do not write a file")
    modes.add_argument("--check", action="store_true", help="validate the joke without writing a file")
    args = parser.parse_args()

    try:
        joke = read_joke()
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.bare:
        print(joke)
        return 0
    if args.check:
        print("OK: entry is non-empty, single-line, and within 140 characters")
        return 0

    preferred = Path("/output")
    fallback = Path(__file__).resolve().parent / "output"
    destination = preferred / "entry.txt" if preferred.is_dir() and os.access(preferred, os.W_OK) else fallback / "entry.txt"
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(joke + "\n", encoding="utf-8")
    except OSError as exc:
        if destination.parent == preferred:
            destination = fallback / "entry.txt"
            try:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(joke + "\n", encoding="utf-8")
            except OSError as fallback_exc:
                print(f"Error: cannot write output ({exc}); fallback failed ({fallback_exc})", file=sys.stderr)
                return 1
        else:
            print(f"Error: cannot write {destination}: {exc}", file=sys.stderr)
            return 1

    print(f"Wrote {destination} ({len(joke)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
