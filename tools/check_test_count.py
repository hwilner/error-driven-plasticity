#!/usr/bin/env python3
"""Check that the quoted test count matches the collected test count.

The check collects the suite with the documented discovery command and compares
the collected count with the count the results register quotes. The
verification log holds dated records of past runs, so only its newest dated
record is compared; the reason for that exemption is printed on every run.

Process status 0 means the check passed, 1 means a quoted count disagrees or
no document quotes a count at all, and 2 means the check could not run.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
REGISTER = Path("docs/RESULTS.md")
VERIFICATION_LOG = Path("results.md")

# The phrasing the results register uses for the live count of the suite.
REGISTER_CLAIM_PATTERN = re.compile(r"\b(\d+)\s+tests; see the validation record")

# The phrasing the verification log uses for the count of one dated run.
LOG_CLAIM_PATTERN = re.compile(r"\|\s*Tests passed\s*\|\s*\*\*(\d+)\*\*\s*\|")


def collect_test_count(root: Path) -> int:
    """Return the number of tests the documented discovery command collects.

    Args:
        root: Repository root used as the working directory.

    Returns:
        The number of tests the suite collects.

    Raises:
        RuntimeError: If the suite does not report a collected count.
    """
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    match = re.search(r"^Ran (\d+) tests?", completed.stderr, re.MULTILINE)
    if match is None:
        raise RuntimeError("the suite did not report a collected count")
    return int(match.group(1))


def register_claims(text: str) -> list[int]:
    """Return the test counts the results register quotes.

    Args:
        text: Text of the results register.

    Returns:
        One count for every quoted count.
    """
    return [int(match.group(1)) for match in REGISTER_CLAIM_PATTERN.finditer(text)]


def newest_record_count(text: str) -> int | None:
    """Return the test count quoted by the newest dated verification record.

    The verification log keeps one dated record per executed run, oldest first,
    so the last quoted count belongs to the newest record. The older records
    are history: they state what was true at their own revision and are not
    compared with the suite as it stands now.

    Args:
        text: Text of the verification log.

    Returns:
        The count of the newest record, or None when the log quotes none.
    """
    counts = [int(match.group(1)) for match in LOG_CLAIM_PATTERN.finditer(text)]
    return counts[-1] if counts else None


def check_quoted_counts(
    claims: Mapping[str, Sequence[int]], collected: int
) -> list[str]:
    """Return findings for quoted counts that disagree with the collected count.

    Args:
        claims: The quoted counts, keyed by the document that quotes them.
        collected: The number of tests the suite collects.

    Returns:
        One message per disagreement, and one message when no document quotes
        a count at all, so the check cannot pass vacuously.
    """
    findings: list[str] = []
    checked = 0
    for name in sorted(claims):
        for claim in claims[name]:
            checked += 1
            if claim != collected:
                findings.append(
                    f"{name} quotes {claim} tests, but the suite collects {collected}"
                )
    if checked == 0:
        findings.append(
            "no document quotes a test count, so the check would pass vacuously"
        )
    return findings


def main() -> int:
    """Run the test-count check and report disagreements.

    Returns:
        Process status 0 when the check passed, 1 when a quoted count
        disagrees, and 2 when the check could not run.
    """
    try:
        collected = collect_test_count(ROOT)
    except RuntimeError as error:
        print(f"test-count check could not collect the suite: {error}", file=sys.stderr)
        return 2

    documents: dict[str, str] = {}
    for path in (REGISTER, VERIFICATION_LOG):
        try:
            documents[path.as_posix()] = (ROOT / path).read_text(encoding="utf-8")
        except OSError as error:
            print(f"test-count check could not read {path}: {error}", file=sys.stderr)
            return 2

    claims: dict[str, list[int]] = {}
    register_counts = register_claims(documents[REGISTER.as_posix()])
    if register_counts:
        claims[REGISTER.as_posix()] = register_counts
    newest = newest_record_count(documents[VERIFICATION_LOG.as_posix()])
    if newest is not None:
        claims[VERIFICATION_LOG.as_posix()] = [newest]

    print(
        f"exempt from the comparison of every dated record except the newest:"
        f" {VERIFICATION_LOG.as_posix()} states what was true at each record's own"
        " revision, so only its newest record is compared with the suite as it"
        " stands now"
    )
    print(f"collected {collected} tests")

    findings = check_quoted_counts(claims, collected)
    if findings:
        print("Test-count check failed:", file=sys.stderr)
        for finding in findings:
            print(f"- {finding}", file=sys.stderr)
        return 1

    print("Test-count check passed: the quoted counts match the collected count.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
