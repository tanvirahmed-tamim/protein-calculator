#!/usr/bin/env python
"""Tiny test harness for scripts/validate.py.

Each fixture is its own site root. The good fixture must pass; each bad fixture
must fail and mention the expected problem.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "scripts" / "validate.py"
FIXTURES = ROOT / "scripts" / "tests" / "fixtures"

CASES = [
    ("good", 0, None),
    ("bad-multiple-h1", 1, "expected exactly one h1"),
    ("bad-title", 1, "over 60"),
    ("bad-internal-link", 1, "ends in .html"),
    ("bad-root-relative-link", 1, "root-relative"),
]


def main() -> int:
    failures = 0
    for name, expected_code, expected_text in CASES:
        fixture = FIXTURES / name
        result = subprocess.run(
            [sys.executable, str(VALIDATOR), "--root", str(fixture), "--no-pages"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        okay = result.returncode == expected_code
        if expected_text:
            okay = okay and expected_text.lower() in result.stdout.lower()
        label = "PASS" if okay else "FAIL"
        print(f"{label}  {name} (exit {result.returncode}, expected {expected_code})")
        if not okay:
            failures += 1
            print(result.stdout)
            print(result.stderr)
    print(f"{len(CASES) - failures} of {len(CASES)} fixtures behaved as expected")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
