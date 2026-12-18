"""Data-free tests for public-boundary checks and synthetic utilities."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import check_public_boundary as boundary
from src import SyntheticObservation, SyntheticPlasticityModel

# The scanner reads this test file too, so the example strings below are
# assembled from their parts rather than written out. Spelled literally, each
# example would be a claim in this file, and the scanner would flag its own
# test suite.
TICK = chr(96)
DOLLAR = chr(36)


def assemble_claim(symbol: str, operator: str, value: str) -> str:
    """Return a claim-shaped string assembled from its parts.

    Args:
        symbol: Statistic symbol the claim is about.
        operator: Comparison or assignment operator used in the claim.
        value: Numeric value of the claim.

    Returns:
        The assembled claim.
    """
    return symbol + " " + operator + " " + value


def assemble_math(claim: str) -> str:
    """Return an inline rendered-math span around a claim.

    Args:
        claim: The claim written inside the math span.

    Returns:
        The math span, written with the delimiters the documents use.
    """
    return DOLLAR + TICK + claim + TICK + DOLLAR


def assemble_contact() -> str:
    """Return a contact-shaped string assembled from its parts.

    Returns:
        The assembled contact address.
    """
    return "person" + "@" + "example.org"

class PublicBoundaryTest(unittest.TestCase):
    """Verify public-safe behavior without reading or writing research material."""

    def test_synthetic_generation_is_repeatable_for_equal_seeds(self) -> None:
        """Confirm equal seeds produce equal in-memory synthetic observations."""
        first = SyntheticPlasticityModel(seed=3).generate_observations(count=4)
        second = SyntheticPlasticityModel(seed=3).generate_observations(count=4)

        self.assertEqual(first, second)

    def test_generation_rejects_nonpositive_counts(self) -> None:
        """Confirm generation rejects nonpositive counts per its documented contract.

        The ``generate_observations`` docstring promises ``ValueError`` whenever
        ``count`` is not positive, so the boundary value zero and one negative
        value are exercised in memory with a seeded model.
        """
        model = SyntheticPlasticityModel(seed=3)

        # Zero is the contract boundary and -1 stands in for the negative range;
        # both must raise before any observation is constructed.
        for invalid_count in (0, -1):
            with self.subTest(count=invalid_count):
                with self.assertRaises(ValueError):
                    model.generate_observations(count=invalid_count)

    def test_summary_requires_multiple_observations(self) -> None:
        """Confirm association summaries reject underspecified synthetic input."""
        model = SyntheticPlasticityModel(seed=3)
        observation = model.generate_observations(count=1)

        with self.assertRaises(ValueError):
            model.summarize_association(observation)

    def test_summary_requires_variation_in_each_field(self) -> None:
        """Confirm association summaries reject input with a constant field.

        The ``summarize_association`` docstring promises ``ValueError`` when
        either sequence has no variation, because a zero deviation forces the
        association denominator to zero. Two explicitly constructed in-memory
        observations exercise that ``denominator == 0`` safeguard twice: once
        with a constant ``error_signal`` and once with a constant
        ``plasticity_index``. The error message is pinned so the rejection is
        attributed to the no-variation guard rather than the fewer-than-two
        guard.
        """
        model = SyntheticPlasticityModel(seed=3)

        # Each case holds one field constant across two observations while the
        # other field varies, so exactly one deviation sum is zero and the
        # documented denominator safeguard is the only guard that can fire.
        cases = {
            "constant error_signal": [
                SyntheticObservation(
                    identifier=0, error_signal=0.5, plasticity_index=0.1
                ),
                SyntheticObservation(
                    identifier=1, error_signal=0.5, plasticity_index=-0.2
                ),
            ],
            "constant plasticity_index": [
                SyntheticObservation(
                    identifier=0, error_signal=-0.4, plasticity_index=0.3
                ),
                SyntheticObservation(
                    identifier=1, error_signal=0.6, plasticity_index=0.3
                ),
            ],
        }
        for case_name, observations in cases.items():
            with self.subTest(case=case_name):
                with self.assertRaisesRegex(ValueError, "must vary in both fields"):
                    model.summarize_association(observations)

    def test_boundary_rules_flag_a_blocked_path(self) -> None:
        """Confirm path rules reject a prohibited tracked directory name."""
        findings = boundary.violations(ROOT, [Path("results/example.txt")])

        self.assertEqual(findings, ["blocked tracked path: results/example.txt"])

    def test_boundary_rules_flag_a_blocked_suffix(self) -> None:
        """Confirm path rules reject a suffix listed in ``BLOCKED_SUFFIXES``.

        The ``.csv`` suffix is one of the prohibited suffixes, so a tracked
        path carrying it is reported without the file ever being created.
        """
        findings = boundary.violations(ROOT, [Path("data.csv")])

        self.assertEqual(findings, ["blocked tracked path: data.csv"])

    def test_boundary_rules_allow_a_documentation_path(self) -> None:
        """Confirm an allowed path without forbidden text produces no finding."""
        findings = boundary.violations(ROOT, [Path("README.md")])

        self.assertEqual(findings, [])

    def test_scanner_reports_no_violation_in_the_model_algebra(self) -> None:
        """Confirm the model algebra in the extended introduction is accepted.

        The extended introduction states the model equation, the worked
        arithmetic, and the correlation definition of this repository own
        synthetic model. Those are notation rather than claims about an
        observed outcome, so the scanner must report nothing for the document.
        """
        findings = boundary.violations(ROOT, [Path("docs/EXTENDED_INTRODUCTION.md")])

        self.assertEqual(findings, [])

    def test_numeric_rule_reports_a_prose_claim(self) -> None:
        """Confirm a numeric outcome claim written in prose is reported."""
        findings = boundary.text_findings(
            "README.md", assemble_claim("r", "=", "0.87"), boundary.BLOCKED_TEXT
        )

        self.assertEqual(len(findings), 1)
        self.assertIn("numeric outcome claim", findings[0])

    def test_numeric_rule_reports_an_uppercase_prose_claim(self) -> None:
        """Confirm the numeric rule matches an uppercase statistic symbol."""
        findings = boundary.text_findings(
            "README.md", assemble_claim("P", "<", "0.05"), boundary.BLOCKED_TEXT
        )

        self.assertEqual(len(findings), 1)
        self.assertIn("numeric outcome claim", findings[0])

    def test_numeric_rule_ignores_rendered_mathematics(self) -> None:
        """Confirm the numeric rule does not report rendered mathematics."""
        findings = boundary.text_findings(
            "README.md",
            assemble_math(assemble_claim("r", "=", "1")),
            boundary.BLOCKED_TEXT,
        )

        self.assertEqual(findings, [])

    def test_numeric_rule_ignores_a_number_running_into_an_operand(self) -> None:
        """Confirm the numeric rule does not report a number with an operand.

        A number whose digits run straight into an operand letter is an
        expression rather than a reported value, so the rule must leave it
        alone.
        """
        findings = boundary.text_findings(
            "README.md", assemble_claim("p", "=", "0.4e"), boundary.BLOCKED_TEXT
        )

        self.assertEqual(findings, [])


    def test_illustration_exemption_covers_only_the_approved_file(self) -> None:
        """Confirm a prohibited file under the illustration directory is reported.

        The illustration exemption covers the approved generated illustration
        only, so a prohibited suffix placed under the illustration directory
        is still reported.
        """
        findings = boundary.violations(ROOT, [Path("docs/figures/data.csv")])

        self.assertEqual(findings, ["blocked tracked path: docs/figures/data.csv"])

    def test_illustration_exemption_allows_the_approved_illustration(self) -> None:
        """Confirm the approved generated illustration is not reported."""
        findings = boundary.violations(ROOT, [Path("docs/figures/01-concept-schematic.png")])

        self.assertEqual(findings, [])

    def test_citation_file_keeps_the_other_text_rules(self) -> None:
        """Confirm the citation waiver covers the reserved-identifier rule alone.

        The citation file holds the formal reference identifiers the boundary
        excludes, so that rule is waived for it. The remaining text rules must
        still apply to the same file.
        """
        rules = boundary.applicable_text_rules(
            Path("docs/INTRODUCTION.md"), Path("tools/check_public_boundary.py")
        )

        self.assertNotIn("reserved identifier pattern", rules)
        self.assertIn("contact pattern", rules)
        self.assertIn("numeric outcome claim", rules)

    def test_citation_file_reports_a_contact_pattern(self) -> None:
        """Confirm the citation file is still checked for a contact pattern."""
        rules = boundary.applicable_text_rules(
            Path("docs/INTRODUCTION.md"), Path("tools/check_public_boundary.py")
        )

        findings = boundary.text_findings(
            "docs/INTRODUCTION.md", assemble_contact(), rules
        )

        self.assertEqual(len(findings), 1)
        self.assertIn("contact pattern", findings[0])

    def test_extensionless_text_file_is_read(self) -> None:
        """Confirm a tracked file with no suffix is read when it holds text."""
        self.assertTrue(boundary.read_as_text(Path("LICENSE"), ROOT / "LICENSE"))

    def test_binary_file_is_not_read_as_text(self) -> None:
        """Confirm a binary file is not read as if it were prose."""
        illustration = ROOT / "docs/figures/01-concept-schematic.png"

        self.assertFalse(boundary.read_as_text(Path("docs/figures/01-concept-schematic.png"), illustration))
        self.assertFalse(boundary.is_utf8_text(illustration))
if __name__ == "__main__":
    unittest.main()
