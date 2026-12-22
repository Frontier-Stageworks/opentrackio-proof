# Overscan Asymmetry Numeric Counterexample

## What this checks

`docs/specification-questions.md` SQ-OL-02 ("Overscan asymmetry", status
unchanged by this check — still **deferred**): does the OpenLensIO spec's
FOV-characterisation overscan computation (Eq 15, Appendix A.1) produce
correct, complete-coverage results, or can a plausible reading of
"modifying the definition of `ε_u^i` in Equation (22)" leave genuine
unfilled regions in the rendered image?

Directly transcribes `openlensio_semantics/DistortionModel.lean` +
`RadialPolynomial.lean`'s `U` (Eq 16/17) — the same formula this
repository's own Lean model proves properties about, not a reimplementation
with different semantics.

- **Findings doc**: `docs/overscan-asymmetry-investigation.md` §5 (and §2,
  §4 for the independent derivation and determination).
- **Specification question**: `SQ-OL-02` (status unchanged — still
  "deferred").
- **Lean theorems**: two new, standalone theorems in
  `investigations/overscan_asymmetry/OverscanAsymmetry.lean` —
  `fov_overscan_literal_matches_self_consistent` (the general algebraic
  fact behind why `Ω` vs `Ω'_correct` legitimately differ) and
  `naive_domain_undercovers_witness` (an exact-rational companion witness
  to this script's floating-point demonstration). LAPS capsule:
  `docs/laps/overscan-asymmetry/`. Neither imports nor modifies
  `openlensio_semantics/*`.

## Setup

An asymmetric 3:2 sensor (`w=36mm, h=24mm`), nonzero perspective offset
(`ΔP=(4,−2.5)mm`), mild barrel distortion (`k1=1.5×10⁻⁴mm⁻²`), and nonzero,
independently-signed tangential distortion (`p1=3×10⁻⁴mm⁻¹,
p2=−2×10⁻⁴mm⁻¹`) — deliberately exercising every axis the investigation
was asked to cover (nonzero offsets, tangential distortion, asymmetric
sensor dimensions).

## Files

| File | Contents |
|---|---|
| `overscan_check.py` | Computes `Ω` (projection-matrix, Eq 8/22 literal), `Ω'_correct` (FOV, Appendix A.1 applied with the ΔP-shifted sampling domain), and `Ω'_naive` (FOV, Appendix A.1 applied with the UNSHIFTED domain — the plausible misreading); then checks whether rendering at `Ω'_naive` actually covers the correctly-computed target region |
| `expected_output.txt` | Captured output, re-verified from this committed location |
| `run.sh` | Runs it (no dependencies beyond `python3`) |

## Running

```sh
./run.sh
# or: python3 overscan_check.py
```

## Expected result

`Ω=1.164`, `Ω'_correct=1.379` — these legitimately differ, exactly as the
spec's own disclaimer right after Eq (15) predicts (not a bug). `Ω'_naive=1.096`
— when used to render, `7175` of `40401` sampled points in the correct
target region (≈18%) fall outside the rendered frame, with a maximum
overshoot of `5.08mm` (≈14% of the sensor width) — a real, substantial
coverage failure, not a rounding-level discrepancy. See
`expected_output.txt` for full numbers.
