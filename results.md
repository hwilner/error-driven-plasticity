# Results

This file is a software-verification log. Each dated record states what one
executed run established and what it does not establish. The newest record is last.
A record is a statement about the software, never about plasticity.

**Generated 2026-11-02 by executing this repository's own test suite against the
current `main`.**

## Verification run

| Metric | Value |
|---|---|
| Tests passed | **6** |
| Tests failed | 0 |
| Errors | 0 |
| Skipped | 0 |
| Wall clock | 0.9 s |
| Environment | Python 3.11, CPU-only, no GPU |

Reproduce with:

```bash
PYTHONPATH=$PWD:$PWD/src pytest -q
```

## What this establishes

- The code imports cleanly and **6 tests pass with 0 failures**.
- That is real evidence, and it is the kind of evidence this project previously
  lacked.

## What this does NOT establish

- **No scientific claim is verified by a passing unit test.** These tests check
  that functions behave as specified -- not that a biological or computational
  hypothesis holds.
- **No benchmark, metric, or comparative result was reproduced.** The unit tests
  are not experiments.
- **Coverage was not measured.** A passing suite can still leave large areas
  untested.
- **Statistical significance was not assessed.** No experiment was run, so there
  is nothing to test.

## Negative and unverified results

Recorded explicitly, so they are not mistaken for successes:

- **No empirical result was reproduced for this repository.** Any finding
  described in the README or `docs/` was not re-derived here.
- **The test suite passing is not evidence the research is correct.** It is
  evidence the code is internally consistent.

## Reproducing

```bash
PYTHONPATH=$PWD:$PWD/src pytest -q
```

---

## Verification run - 2026-12-18

**Generated 2026-12-18 by executing this repository's own validation commands
against the `chore/daily-2026-12-18-error-driven-plasticity` branch.**

### Verification run

| Metric | Value |
|---|---|
| Tests passed | **23** |
| Tests failed | 0 |
| Errors | 0 |
| Skipped | 0 |
| Public-boundary scanner | passed |
| Quoted test count check | passed |
| Environment | Python 3.11, CPU-only, no GPU |

### What this establishes

- The code imports cleanly and **23 tests pass with 0 failures**.
- The public-boundary scanner reports no violation for the tracked paths and
  approved text files of this revision.
- The count quoted in the results register matches the count the suite
  collects.

### What this does NOT establish

- **No scientific claim is verified by a passing unit test.** These tests check
  that functions behave as specified -- not that a biological or computational
  hypothesis holds.
- **No benchmark, metric, or comparative result was reproduced.** The unit tests
  are not experiments.
- **Coverage was not measured.** A passing suite can still leave large areas
  untested.
- **Statistical significance was not assessed.** No experiment was run, so there
  is nothing to test.
- **The workflow added by the same work had not run on this revision yet.** The
  runs recorded here were executed locally; the workflow starts from the next
  revision of `main`.

### Reproducing

```bash
python -m unittest discover -s tests -v
python tools/check_public_boundary.py
python tools/check_test_count.py
```
