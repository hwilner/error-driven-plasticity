# Results Register

This file is the repository's paper-style results register. Because the
[release boundary](RELEASE_BOUNDARY.md) excludes empirical material,
generated outputs, and result-bearing analysis from this public tree, the
register is **qualitative-only**: it records software-level outcomes and
pre-registered plan structure, never observed values. The root `results.md`
is a software-verification log that keeps one dated record per executed run; this
register cites it rather than duplicating it.

## Completed tables

**Table 1. Component status.** Each implemented component of the synthetic
conceptual model, with its verification. "Implemented" means the component
behaves as documented under the data-free test suite; it does not mean any
empirical claim is supported.

| Component | Status | Verification |
|---|---|---|
| Seed-controlled synthetic observation generator (`SyntheticPlasticityModel.generate_observations`) | Implemented | Equal seeds and equal calls produce equal in-memory sequences (repeatability test) |
| Guarded association summary (`SyntheticPlasticityModel.summarize_association`) | Implemented | Returns means and a linear association coefficient; rejects underspecified input (guard tests, Table 2) |
| Public-boundary scanner (`tools/check_public_boundary.py`) | Implemented | Flags prohibited tracked paths, suffixes, and text patterns (scanner tests) |
| Data-free test suite (`tests/test_public_boundary.py`) | Implemented | 23 tests; see the validation record (Table 3) |
| Empirical plasticity evaluation | Not implemented | No data ingestion, benchmark, provenance layer, or result-reporting workflow exists in this tree; gated on issue #17 |

**Table 2. Software-safeguard record.** Input and boundary safeguards, the
behavior each enforces, and the test that pins it. These are software input
checks on synthetic values; they are not evidence about observed plasticity.

| Safeguard | Enforced behavior | Pinning test |
|---|---|---|
| Nonpositive generation count | `generate_observations` raises `ValueError` | `test_generation_rejects_nonpositive_counts` |
| Fewer than two observations | `summarize_association` raises `ValueError` | `test_summary_requires_multiple_observations` |
| Zero variation in either field | `summarize_association` raises `ValueError` before division by zero | `test_summary_requires_variation_in_each_field` |
| Prohibited tracked path | Scanner reports a blocked-path finding | `test_boundary_rules_flag_a_blocked_path` |
| Prohibited tracked suffix | Scanner reports a blocked-path finding for a listed prohibited suffix | `test_boundary_rules_flag_a_blocked_suffix` |
| Allowed documentation path | Scanner reports no finding | `test_boundary_rules_allow_a_documentation_path` |
| Numeric outcome claim in prose | The scanner reports a claim written in prose, and does not report rendered mathematics or a number whose digits run into an operand | `test_numeric_rule_reports_a_prose_claim`, `test_numeric_rule_ignores_rendered_mathematics`, `test_numeric_rule_ignores_a_number_running_into_an_operand` |
| Scoped scanner exemptions | Each owner-approved exemption is waived from the rules its justification requires, and every other rule still applies to the exempted path | `test_illustration_exemption_covers_only_the_approved_file`, `test_citation_file_keeps_the_other_text_rules` |
| Quoted test count | The count this register quotes is compared with the count the suite collects, and the check refuses to pass when no count is quoted at all | `test_disagreeing_quote_is_reported`, `test_missing_quote_is_reported` |

**Table 3. Validation record.** Each row is one executed run of the cheap
validation suite. Test success is a software-consistency statement, never a
scientific result.

| Date | Branch and revision | Command | Outcome |
|---|---|---|---|
| 2026-11-02 | `main` (auto-generated log, root `results.md`) | `pytest -q` | 6 passed, 0 failed; Python 3.11, CPU-only |
| 2026-12-03 | `main` at `610097f` (clean-room reconstruction, this register's commit run) | `python -m unittest discover -s tests -v` and `python tools/check_public_boundary.py` | 6 passed, 0 failed; scanner passed; Python 3.12, CPU-only |
| 2026-12-03 | `fix/scanner-numeric-outcome-claim-math-false-positive` at `42d4aba` | not run here | Deferred — the branch is under review as open pull request #23 (scanner false-positive fixes); its suite runs with that review, and this register does not pre-empt it |
| 2026-12-18 | `main` at `6c3908d` (merge of the daily sweep of 2026-12-18) | `python -m unittest discover -s tests -v`, `python tools/check_public_boundary.py`, `python tools/check_test_count.py` | 23 passed, 0 failed; scanner passed; count check passed; Python 3.10, 3.11, and 3.12, CPU-only (CI run 50245534678) |
| 2026-12-18 | `main` at `6c3908d` | not applicable | Superseded: the scanner false positive that pull request #23 addressed is fixed on `main` by issue #24, so that pull request no longer needs to be rebased |

## Pre-registered tables (shells)

The following tables are registered in advance so that any future gated work
fills a predefined structure instead of inventing one after seeing outcomes.
They remain empty shells until the scientific-owner gate (issue #17) approves
a plan and the drafting cards #19–#21 complete the predefinitions. No row of
either table may ever be filled inside this public tree; they exist to fix
the reporting structure and to make the gate auditable.

**Table 4. Predefined evaluation structure for the gated empirical plan.**
Registered on 2026-12-03; gated on issue #17; predefinitions to be drafted
under issue #19.

| Element | Predefinition | Status |
|---|---|---|
| Setting | — | pending #19, gated on #17 |
| Independently measured error-like quantity | — | pending #19, gated on #17 |
| Independently measured response-like quantity | — | pending #19, gated on #17 |
| Inclusion rules | — | pending #19, gated on #17 |
| Comparison conditions | — | pending #19, gated on #17 |
| Analysis rule | — | pending #19, gated on #17 |
| Interpretation limits | — | pending #19, gated on #17 |

**Table 5. Outcome-handling register.** Registered on 2026-12-03; the
handling statements are to be drafted under issues #20 and #21 before any
results are accessed.

| Possible outcome | Predefined handling | Status |
|---|---|---|
| Support | — | pending #20, gated on #17 |
| Non-support | — | pending #20, gated on #17 |
| Inconclusive | — | pending #20, gated on #17 |
| Data boundary and gate approval | — | pending #21, gated on #17 |

## Figure inventory

**Figure 1.** Concept schematic: error-driven plasticity as a knob-turning
loop, with the small synthetic part this repository simulates shaded
(`docs/figures/01-concept-schematic.png`; Mermaid text source in
`docs/concept_figure.md`). This is the only figure in the public tree. It is
an explanatory illustration, not a result figure; the repository has no
empirical figures and none are planned in this tree.

## Provenance and null-result policy

- Every value this register could ever report about the synthetic model is
  traceable to code and seeds checked into this tree; anything not traceable
  to the code does not belong here.
- The association the model summarizes is constructed by the implementation
  and is never a finding. Null, negative, or conflicting empirical outcomes —
  should a gated study ever be approved and run elsewhere — would be reported
  in that study's own location, not reinterpreted into this tree.
- Scanner success is a static boundary check, not evidence beyond the
  documented synthetic scope.
