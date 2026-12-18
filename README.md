# Error-Driven Plasticity

This independent research repository contains a small, deterministic synthetic model for exploring how an error-like variable and a response-like variable can be represented in software.

## Introduction

Error-driven learning is the idea that a system compares what it expected with what happened, and adjusts its internal connections by the mismatch. In machine learning this loop is established technology; whether biological synapses implement it is an open hypothesis. This repository does **not** test that hypothesis. It asks a narrower, software-side question: how can an error-like variable and a response-like variable be represented together in a small, deterministic, fully inspectable model?

The answer provided here is a working **synthetic conceptual model**: a seed-controlled generator of error-like values and response-like values, plus a guarded summary of their constructed association. It is not evidence that error-driven plasticity occurs in a biological system, and it has no empirical success or failure result to report. The full motivation is in [Introduction for new readers](docs/INTRODUCTION.md).

## Extended introduction

For readers with no neuroscience background, [Extended introduction](docs/EXTENDED_INTRODUCTION.md) walks from first principles — predictions, mismatches, and synaptic "knobs" — to the exact synthetic construction used here, including the worked single-synapse arithmetic. The concept is summarized in Figure 1.

![Concept schematic: error-driven plasticity as a knob-turning loop, with the small synthetic part this repository simulates shaded.](docs/figures/01-concept-schematic.png)

**Figure 1.** Error-driven learning in one loop. A prediction and an outcome are compared; the mismatch — the error signal — adjusts the connection strengths (knobs) that produced the prediction; the adjusted knobs make the next prediction. The repository simulates only the shaded part: a seeded generator of error-like values and a response that follows them with a fixed slope, plus a descriptive association summary. The relationship the summary finds is programmed in by construction, not discovered, and no biological claim is made. Mermaid text source: [docs/concept_figure.md](docs/concept_figure.md); rendered image: `docs/figures/01-concept-schematic.png` (owner-approved illustration path, exempt from the boundary scanner).

## Materials and methods

The retained model uses only the Python standard library (`dataclasses`, `random`, `math`, `statistics`) and operates entirely in memory — no file reads or writes, no downloads, no network. [Methods for new contributors](docs/METHODS.md) is the full reference; its six core design decisions are:

1. **Standard library only** — zero installation friction, zero dependency risk, and a hard ceiling on hidden machinery.
2. **One private generator per model instance** — the seed feeds an instance-owned `random.Random`, so equal seeds and equal calls produce equal in-memory sequences regardless of process-wide randomness.
3. **Frozen dataclass observations** — `SyntheticObservation` is immutable, so a summary cannot be invalidated by mid-analysis mutation.
4. **In-memory only** — no method writes a file; the release boundary forbids tracked outputs, and making output impossible in code is stronger than promising not to do it.
5. **Fail loudly on underspecified input** — the summary raises `ValueError` for too few observations or zero variation rather than guessing.
6. **A conservative static scanner, plus human review** — `tools/check_public_boundary.py` blocks prohibited tracked paths, suffixes, and text patterns; human review handles the judgment calls the scanner does not make.

Scope and limits are documented in [Methods scope](docs/METHODS_SCOPE.md) and the [Release boundary](docs/RELEASE_BOUNDARY.md); deliberately excluded directions are in [Deferred and dropped directions](docs/DEFERRED_AND_DROPPED_DIRECTIONS.md).

### Getting started

```python
from src import SyntheticPlasticityModel

model = SyntheticPlasticityModel(seed=7)
observations = model.generate_observations(count=12)
summary = model.summarize_association(observations)
```

The generated values are illustrative synthetic values, not measurements.

### Validation

```bash
python tools/check_public_boundary.py
python -m unittest discover -s tests -v
python tools/check_test_count.py
```

The same three commands run on every push to `main` and on every pull request, on Python 3.10, 3.11, and 3.12 (`.github/workflows/ci.yml`).

### Contents

| Path | Purpose |
|---|---|
| `src/synthetic_model.py` | Standard-library synthetic model utilities. |
| `tests/test_public_boundary.py` | Tests for the synthetic summary and boundary rules. |
| `tools/check_public_boundary.py` | Checks tracked paths and text for public-boundary violations. |
| `tools/check_test_count.py` | Collects the data-free test suite and compares it with the quoted test count. |
| `docs/` | Research status, methods scope, deferred directions, and contribution guidance. |

### Mapped plan

Work is tracked as atomic GitHub issues with dependency notes; the table below lists them, and number 18 is unused in this tracker. Open chains: the README-wording integration #15 and the test-integration verification #16 are review cards whose prerequisites are now closed, the scanner-suffix test #13 among them; the gated planning umbrella #17 decomposes into drafting cards #19, #20, and #21; #22 is a free-standing Phase-2 vectorization proposal; and the scanner, exemption, and workflow cards #24, #25, and #26 were closed by the daily sweep of 2026-12-18.

| Issue | Size | Task | Depends on |
|---|---|---|---|
| #1 | XS | Archive seed-controlled synthetic observation generator | — (closed) |
| #2 | XS | Archive synthetic association safeguards and boundary tests | — (closed) |
| #3 | XS | Data-free reproducibility walkthrough for seed-controlled behavior | — (closed, superseded by #8) |
| #4 | XS | Review constructed-versus-observed limitation language | — (closed, superseded by #9) |
| #5 | — | Define a prospective test of independently measured error-like quantities | — (closed, superseded by gated #17) |
| #6 | XS | Archive the completed seed-controlled generation record | — (closed) |
| #7 | XS | Archive completed summary safeguards and boundary-check coverage | — (closed) |
| #8 | XS | Seed-repeatability walkthrough for new contributors | — (closed) |
| #9 | XS | Clarify that the association is constructed by the model | — (closed) |
| #10 | XS | Contributor-facing acceptance criteria for summary safeguards | — (closed) |
| #11 | XS | Data-free test for nonpositive generation counts | — (closed) |
| #12 | S | Data-free test for a no-variation summary input | — (closed) |
| #13 | XS | Scanner test for a prohibited file suffix | — (closed) |
| #14 | XS | Clarify synthetic status of observation fields in the model docstring | — (closed) |
| #15 | S | Integrate completed synthetic-scope wording into the README status | #8, #9, #10 (all closed — prerequisites complete) |
| #16 | S | Verify integration of the completed data-free test additions | #11, #12 (closed), #13 (open — still blocked) |
| #17 | M | Scientific-owner-gated pre-access evaluation plan (umbrella) | none; gated: scientific review; children #19, #20, #21 |
| #19 | S | Draft the prospective plan predefinitions | child of #17 |
| #20 | XS | Draft the outcome-handling statement | child of #17 |
| #21 | XS | Draft the data-boundary and gate-approval requirement | child of #17 |
| #22 | — | Phase 2: vectorized differentiable simulation (sparse COO + JAX/TorchDynamo) | none (free-standing proposal) |
| #24 | S | Make the numeric-outcome rule judge prose so the documented validation command passes | — (closed) |
| #25 | S | Scope each scanner exemption to the rules its justification requires and read every tracked text file | — (closed) |
| #26 | S | Run the documented validation commands in CI and keep the quoted test count honest | — (closed) |

## Results

The result to date is software-level only: the synthetic generator and summary behave as specified, and the boundary scanner detects the documented classes of prohibited paths while accepting the repository own model notation. No empirical analysis has been run, so there is no observed positive, negative, or null plasticity result. The association in generated values is constructed by the model and must not be interpreted as empirical support.

**Table 1. Research status.** Completed work and its outcome; the empirical-analysis row records the current absence of any observed result.

| Completed work | Outcome |
|---|---|
| Seed-controlled synthetic observation generator | Implemented; equal seeds generate repeatable in-memory sequences. |
| Synthetic association summary | Implemented for generated values and guarded against insufficient observations or zero variation. |
| Boundary and unit tests | Passed for the defined synthetic behaviors, the prohibited-path and prohibited-suffix checks, and the scoping of each scanner exemption. |
| Empirical plasticity analysis | Not implemented; the repository contains no observed data, benchmark, figure, or empirical outcome. |

**Current conclusion:** the repository provides a working **synthetic conceptual model**, not evidence that error-driven plasticity occurs in a biological system. It has no empirical success or failure result to report.

The qualitative results register — component status, software-safeguard record, validation record, and the pre-registered tables gated on issue #17 — is maintained in [docs/RESULTS.md](docs/RESULTS.md). Discussion and interpretation limits are in [Current results and discussion](docs/CURRENT_RESULTS_AND_DISCUSSION.md). The root `results.md` is a software-verification log that keeps one dated record per executed run; each record states what the run does not establish.

## Contributing

Contributions are welcome. Useful work includes transparent synthetic-model design, deterministic tests, documentation, numerical validation, and carefully scoped empirical-evaluation proposals. See [Contributing](CONTRIBUTING.md) and the [research status](docs/STATUS_AND_PLAN.md).

## Keywords

Synthetic modeling, error-driven learning, plasticity, independent research, data-free software, repository boundaries.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction for readers with no neuroscience background](docs/EXTENDED_INTRODUCTION.md)
- [Methods for new contributors](docs/METHODS.md)
- [Results register](docs/RESULTS.md)
- [Current results and discussion](docs/CURRENT_RESULTS_AND_DISCUSSION.md)
- [Research status and plan](docs/STATUS_AND_PLAN.md)
- [Methods scope](docs/METHODS_SCOPE.md)
- [Deferred and dropped directions](docs/DEFERRED_AND_DROPPED_DIRECTIONS.md)
- [Release boundary](docs/RELEASE_BOUNDARY.md)
