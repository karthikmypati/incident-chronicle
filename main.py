"""Merge timestamped incident notes into a UTC timeline. Remove duplicate source and message pairs at the same instant and compute elapsed seconds from the first event."""
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime, timezone


def analyze(data):
    """Process a decoded JSON value and return a JSON-compatible result."""
    notes = set()
    for stamp, source, message in data:
        when = datetime.fromisoformat(stamp)
        if when.tzinfo is None:
            raise ValueError("Missing timezone")
        notes.add((when.astimezone(timezone.utc), source, message))
    ordered = sorted(notes)
    return [[(t - ordered[0][0]).total_seconds(), s, m] for t, s, m in ordered]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default=Path(__file__).with_name("example.json"),
                        help="JSON input path, or - to read standard input")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8-sig")
        result = analyze(json.loads(raw))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, LookupError, ArithmeticError, AttributeError) as exc:
        parser.error(f"Check the input file and field types ({type(exc).__name__})")


if __name__ == "__main__":
    main()
