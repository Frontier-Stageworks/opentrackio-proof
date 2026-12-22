# Principal-Point Numeric Cross-Check

## What this checks

Does the `otrk_math` manuscript's principal-point / projection-offset
conversion (`reference/opentrackio/doc/OpenTrackIO_Mathematics.tex:917-928`,
`s_x = a_x·(c̄_x/b_x − 1/2)`) match our already-proven **corrected** formula,
or the earlier **buggy** one our proof already refuted? Pure arithmetic — no
distortion-formula logic, no C++, just evaluating three independently-stated
formulas on the same numbers.

- **Findings doc**: `docs/otrk-math-remaining-findings.md` §2.
- **Specification question**: none open — this confirms agreement, it
  doesn't investigate a live discrepancy.
- **Lean theorems**: `opencv_opentrackio_proofs/PrincipalPointConversion.lean`'s
  `principal_point_conversion_necessary` (corrected conclusion) and
  `buggy_principal_point_conversion_inconsistent` (the refuted formula) —
  not imported or modified here. The **exact** (all-real-numbers, not just
  this one data point) version of this same check is a separate, standalone
  Lean theorem:
  `investigations/otrk_manuscript_cross_check/PrincipalPointIdentity.lean`
  (`manuscript_principal_point_formula_matches_corrected`), with its own
  LAPS capsule at `docs/laps/otrk-manuscript-principal-point-identity/`.
  This directory's script is the numeric companion to that proof, not a
  replacement for it.

## Setup

A plausible 35mm-cine-style camera: `a_x=24mm` sensor width, `b_x=4096px`
pixel width, OpenCV `fx=3400px`, `cx=2100px` (slightly off-center).

## Files

| File | Contents |
|---|---|
| `check_principal_point.py` | Evaluates (A) the manuscript's literal formula, (B) our corrected Lean theorem's conclusion, (C) the official `OpenCV_to_OpenTrackIO.pdf`'s corrected-as-of-2025-09-02 formula, and (D) the buggy formula, on the same inputs |
| `expected_output.txt` | Captured output, re-verified from this committed location |
| `run.sh` | Runs it (no dependencies beyond `python3`) |

## Running

```sh
./run.sh
# or: python3 check_principal_point.py
```

## Expected result

(A), (B), and (C) agree to float precision (`0.304688`); the buggy formula
(D) gives `12.304688` — off by nearly 12mm, half the sensor width. See
`expected_output.txt`.
