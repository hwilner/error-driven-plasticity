#!/usr/bin/env python3
"""Check the working tree for violations of the documented public boundary.

The scanner obtains its candidate list from "git ls-files". It never walks
untracked directories and only opens tracked, regular files with approved text
suffixes. In particular, it does not open local data, output, or download
locations.

Three owner-approved exemptions exist. Each is scoped to the rules its
justification requires and is listed in "docs/RELEASE_BOUNDARY.md":

* the generated illustration "docs/figures/<name>.png", which is waived from
  the path-name and suffix rules;
* the citation file "docs/INTRODUCTION.md", which is waived from the
  reserved-identifier rule alone;
* this scanner, which holds the pattern definitions it matches against.

The numeric outcome claim rule judges a statement in prose. A number written
as notation is a definition rather than a reported outcome, so the rule is
evaluated against prose only; every other rule still judges the presence of
content and runs against the complete file text.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
TEXT_FILENAMES = {".gitignore"}
TEXT_SUFFIXES = {".cfg", ".ini", ".md", ".py", ".rst", ".toml", ".txt", ".yaml", ".yml"}
BLOCKED_SUFFIXES = {
    ".bz2",
    ".csv",
    ".eps",
    ".feather",
    ".gif",
    ".gz",
    ".h5",
    ".hdf",
    ".hdf5",
    ".ipynb",
    ".jpeg",
    ".jpg",
    ".json",
    ".jsonl",
    ".mat",
    ".mov",
    ".mp4",
    ".npy",
    ".npz",
    ".onnx",
    ".parquet",
    ".pdf",
    ".pkl",
    ".pickle",
    ".png",
    ".pt",
    ".pth",
    ".svg",
    ".tar",
    ".tif",
    ".tiff",
    ".tsv",
    ".webm",
    ".xlsx",
    ".xls",
    ".xz",
    ".zip",
}
BLOCKED_PATH = re.compile(
    r"(?:^|/)(?:access_logs|archive|archives|artifacts|cache|data|datasets?|derived|"
    r"downloads|external|figures?|notebooks?|outputs?|plots?|raw|reports?|"
    r"results?|sources?)(?:/|$)",
    re.IGNORECASE,
)
BLOCKED_TEXT = {
    "contact pattern": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    "reserved identifier pattern": re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.IGNORECASE),
    "unsupported scope language": re.compile(
        r"\b(?:target\s+venue|ready\s+for\s+(?:external\s+)?review)\b",
        re.IGNORECASE,
    ),
    # A reported value is a number whose digits do not run straight into an
    # operand: the first lookahead rejects a trailing letter and the second
    # rejects a decimal point that continues the number, so an expression is
    # not read as a reported value.
    "numeric outcome claim": re.compile(
        r"\b[pr]\s*(?:=|<|>)\s*-?\d+(?:\.\d+)?(?![A-Za-z_])(?!\.\d)",
        re.IGNORECASE,
    ),
}

# The numeric rule judges a statement in prose. A number written as notation is
# a definition rather than a reported outcome, so the rule is evaluated against
# prose only. Every other rule judges the presence of content and therefore
# still runs against the complete file text.
PROSE_ONLY_RULES = frozenset({"numeric outcome claim"})

# Rendered mathematics and inline code spans are notation rather than prose.
# Blanking them keeps a model equation or a worked example from being read as a
# claim about an observed outcome. A backtick is written as \x60 so that the
# patterns below stay readable.
MATH_FENCE_PATTERN = re.compile(r"\x60{3}math\b.*?\x60{3}", re.DOTALL)
MATH_INLINE_PATTERN = re.compile(r"\$\x60[^\x60]*\x60\$")
MATH_INLINE_BARE_PATTERN = re.compile(r"\$[^\x60$\n]+\$")
CODE_SPAN_PATTERN = re.compile(r"\x60[^\x60\n]+\x60")

# Owner-approved exemptions, each scoped to the rules its justification
# requires. The illustration pattern mirrors the "!docs/figures/*.png"
# negation in ".gitignore": a PNG file directly in the illustration
# directory, and nothing else.
APPROVED_ILLUSTRATION_PATTERN = re.compile(r"^docs/figures/[^/]+\.png$")
APPROVED_CITATION_PATH = Path("docs/INTRODUCTION.md")
RESERVED_IDENTIFIER_RULE = "reserved identifier pattern"


def tracked_paths(root: Path) -> list[Path]:
    """Return repository-relative paths reported by Git as tracked.

    Args:
        root: Repository root used as the working directory for Git.

    Returns:
        Tracked paths in Git's current index order.

    Raises:
        RuntimeError: If Git cannot list tracked paths for "root".
    """
    completed = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=root,
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        message = completed.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(message or "git ls-files failed")
    return [Path(item) for item in completed.stdout.decode("utf-8").split("\0") if item]


def prose_only(text: str) -> str:
    """Return "text" with its notation blanked out.

    Rendered mathematics (a fenced math block or an inline math span) and
    inline code spans are replaced by spaces, so the result keeps the length
    and the line structure of "text".

    Args:
        text: Text as read from a tracked file.

    Returns:
        The same text with notation replaced by spaces.
    """
    blanked = text
    patterns = (
        MATH_FENCE_PATTERN,
        MATH_INLINE_PATTERN,
        MATH_INLINE_BARE_PATTERN,
        CODE_SPAN_PATTERN,
    )
    for pattern in patterns:
        blanked = pattern.sub(lambda match: " " * len(match.group(0)), blanked)
    return blanked


def applicable_text_rules(
    relative_path: Path, scanner_path: Path
) -> Mapping[str, re.Pattern[str]]:
    """Return the text rules that apply to "relative_path".

    Args:
        relative_path: Repository-relative path of the inspected file.
        scanner_path: Repository-relative path of this scanner.

    Returns:
        The rules that apply. An empty mapping means the file is not checked
        against any text rule.
    """
    if relative_path == scanner_path:
        # The scanner holds the forbidden-pattern definitions, so it is waived
        # from every text rule and no rule can flag the rulebook.
        return {}
    if relative_path == APPROVED_CITATION_PATH:
        # The citation file carries the formal reference identifiers that the
        # boundary excludes, so it is waived from that rule alone; every other
        # text rule still applies to it.
        return {
            name: pattern
            for name, pattern in BLOCKED_TEXT.items()
            if name != RESERVED_IDENTIFIER_RULE
        }
    return BLOCKED_TEXT


def text_findings(
    label: str, text: str, rules: Mapping[str, re.Pattern[str]]
) -> list[str]:
    """Return the text-rule findings for "text".

    Args:
        label: Path label reported with each finding.
        text: Text as read from a tracked file.
        rules: Rules to apply, keyed by their reportable name.

    Returns:
        One message per match, each naming the file, the line, and the rule.
    """
    findings: list[str] = []
    prose = prose_only(text)
    for name, pattern in rules.items():
        # A prose-only rule reads the notation-free text; every other rule
        # reads the complete file text.
        haystack = prose if name in PROSE_ONLY_RULES else text
        for match in pattern.finditer(haystack):
            line = haystack.count("\n", 0, match.start()) + 1
            findings.append(f"{label}:{line}: {name}")
    return findings


def is_utf8_text(candidate: Path) -> bool:
    """Return True when the file at "candidate" holds UTF-8 text.

    Args:
        candidate: Path of the file in the working tree.

    Returns:
        True when the file decodes as UTF-8 text, otherwise False.
    """
    try:
        candidate.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    return True


def read_as_text(relative_path: Path, candidate: Path) -> bool:
    """Return True when the tracked file should be read as text.

    A file whose name or suffix marks it as text is always read. A tracked file
    with no suffix is read only when its bytes decode as UTF-8 text, so an
    extensionless binary file is not scanned as if it were prose.

    Args:
        relative_path: Repository-relative path of the tracked file.
        candidate: Path of the file in the working tree.

    Returns:
        True when the file should be read as text.
    """
    if relative_path.name in TEXT_FILENAMES:
        return True
    suffix = relative_path.suffix.lower()
    if suffix in TEXT_SUFFIXES:
        return True
    if suffix:
        return False
    return is_utf8_text(candidate)


def violations(root: Path, paths: Iterable[Path]) -> list[str]:
    """Return public-boundary violations found in tracked paths and text.

    Args:
        root: Repository root used to resolve the supplied relative paths.
        paths: Paths obtained from the repository's tracked-file list.

    Returns:
        Human-readable violation messages. An empty list indicates no configured
        rule matched.
    """
    findings: list[str] = []
    scanner_path = Path(__file__).resolve().relative_to(root)
    for relative_path in paths:
        portable_path = relative_path.as_posix()
        if APPROVED_ILLUSTRATION_PATTERN.match(portable_path):
            # Owner-approved generated illustration: waived from the path-name
            # and suffix rules, and matching the .gitignore negation.
            continue
        if BLOCKED_PATH.search(portable_path) or relative_path.suffix.lower() in BLOCKED_SUFFIXES:
            findings.append(f"blocked tracked path: {portable_path}")
            continue

        candidate = root / relative_path
        # A deleted tracked file has no current working-tree text to inspect.
        if not candidate.is_file() or candidate.is_symlink():
            continue
        if not read_as_text(relative_path, candidate):
            continue

        rules = applicable_text_rules(relative_path, scanner_path)
        if not rules:
            continue
        text = candidate.read_text(encoding="utf-8", errors="replace")
        findings.extend(text_findings(portable_path, text, rules))
    return findings


def main() -> int:
    """Run the public-boundary check and report configured violations.

    Returns:
        Process status 0 when no violation is found, 1 when a violation is
        found, and 2 when the check could not run.
    """
    try:
        findings = violations(ROOT, tracked_paths(ROOT))
    except RuntimeError as error:
        print(f"boundary check could not list tracked paths: {error}", file=sys.stderr)
        return 2

    if findings:
        print("Public-boundary check failed:", file=sys.stderr)
        for finding in findings:
            print(f"- {finding}", file=sys.stderr)
        return 1

    print("Public-boundary check passed for tracked paths and approved text files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
