# Quaternion Convention & `M4⁻¹` Approximation Gap

Two unrelated checks, both run directly against the real, unmodified
`reference/opentrackio/algebra.h` / `lens.cpp` — grouped in one directory
because both came out of the same follow-up investigation pass
(`docs/otrk-math-remaining-findings.md`).

## `check_quaternion.cpp`

**What it checks**: `doc/OpenTrackIO_Mathematics.tex:230-232` states a
rotation quaternion has `Re(q)=sin(α/2)`, `Im(q)=cos(α/2)·a` — the reverse
of the standard convention and of `algebra.h:444-449`'s
`rotation_quaternion`. Is this a manuscript typo, or does it affect the
code? Four checks: right-hand-rule, norm preservation, composition
homomorphism (`rotate(q1*q2,v)=rotate(q1,rotate(q2,v))`), and what the
manuscript's literal (swapped) convention would actually produce if
followed at `θ=60°` (predicted: a `120°` rotation instead).

- **Findings doc**: `docs/otrk-math-remaining-findings.md` §1.
- **Specification question**: none — explicitly out of scope, see
  `docs/otrk-math-remaining-findings-plan.md` ("Finding 1: no formalization").
  This is a documentation-only typo in an externally-authored manuscript,
  not a gap in any proof this repository makes.
- **Lean theorems**: none — there is no existing Lean model of 3D camera
  pose/quaternions in this repository to check this against (see the plan
  doc for why building one wasn't undertaken here).

## `check_m4_inverse_gap.cpp`

**What it checks**: the manuscript states (tex:433-434) `M4⁻¹` has "no
closed-form expression" and is only an approximation of the true inverse of
`M4`. Quantifies the round-trip gap `|M4⁻¹(M4(x_U)) − x_U|` as a function of
distance from the optical axis, using the standard first-order
series-inverse coefficients (`k=−l, g=−h`) at realistic magnitudes
(OpenCV-style `k1=0.02, k2=−0.004, p1=0.003, p2=−0.0015` at `F=25mm`, via
the corrected conversion from `../tangential_single_example/`'s question).

- **Findings doc**: `docs/otrk-math-remaining-findings.md` §4.
- **Specification question**: `SQ-OL-07` ("Invertibility and continuity of
  U", status unchanged — still open). This check adds a quantified
  illustration, it does not resolve the question.
- **Lean theorems**: none new — formalizing a general round-trip-error
  bound belongs to `docs/laps/nonconstructive-left-inverse/`'s existing,
  already-scoped territory (not touched here); this is numerical evidence
  only.

## Running

```sh
./run.sh          # builds and runs both
```

or individually:

```sh
g++ -std=c++11 -I../../../reference/opentrackio check_quaternion.cpp -o /tmp/check_quaternion
/tmp/check_quaternion

g++ -std=c++11 -I../../../reference/opentrackio check_m4_inverse_gap.cpp \
    ../../../reference/opentrackio/lens.cpp ../../../reference/opentrackio/image.cpp \
    -o /tmp/check_m4_inverse_gap
/tmp/check_m4_inverse_gap
```

Needs `reference/opentrackio/` present — re-clone per
`../../../reference/README.md` if missing (pinned commit
`cb7900ee47fa2af1b381a18018a9b8faeadfa017`).

## Expected results

See `quaternion_expected_output.txt` and `inverse_gap_expected_output.txt`
(captured, re-verified from this committed location). Summary: all four
quaternion checks pass as expected (code is correct and self-consistent);
the inverse-gap grows monotonically from `~7×10⁻⁸mm` at `r=1mm` to
`~0.012mm` at `r=24mm`.
