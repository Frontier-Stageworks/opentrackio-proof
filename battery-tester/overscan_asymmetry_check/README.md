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
- **Lean theorems**: three standalone theorems in
  `investigations/overscan_asymmetry/OverscanAsymmetry.lean` —
  `fov_overscan_literal_matches_self_consistent` (the general algebraic
  fact behind why `Ω` vs `Ω'_correct` legitimately differ),
  `naive_domain_undercovers_witness` (an exact-rational companion witness
  to this script's floating-point demonstration), and
  `naive_domain_undercovers_entire_rectangle` (a follow-up strengthening:
  the witness exceeds *every* point of the naive rectangle, not merely a
  corner — added after a `laps-audit` independently confirmed the witness
  corner is the rectangle's true maximum). LAPS capsule:
  `docs/laps/overscan-asymmetry/` (includes `audit-report.md`). None of
  these import or modify `openlensio_semantics/*`.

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
| `overscan_check_deltaC_sweep.py` | Follow-up audit check: re-runs the same comparison at four nonzero `ΔC` values, confirming the `ΔC=0` simplification used above and in the Lean theorems is not cherry-picked to a special case |
| `expected_output_deltaC_sweep.txt` | Captured output of the sweep |
| `run.sh` | Runs both scripts (no dependencies beyond `python3`) |

## Running

```sh
./run.sh
# or individually: python3 overscan_check.py / python3 overscan_check_deltaC_sweep.py
```

## Expected result

`Ω=1.164`, `Ω'_correct=1.379` — these legitimately differ, exactly as the
spec's own disclaimer right after Eq (15) predicts (not a bug). `Ω'_naive=1.096`
— when used to render, `7175` of `40401` sampled points in the correct
target region (≈18%) fall outside the rendered frame, with a maximum
overshoot of `5.08mm` (≈14% of the sensor width) — a real, substantial
coverage failure, not a rounding-level discrepancy. See
`expected_output.txt` for full numbers.

The `ΔC` sweep confirms the same qualitative undercoverage holds at four
different nonzero `ΔC` values (`(3,−1.5)`, `(10,5)`, `(−8,4)`, alongside the
`(0,0)` baseline) — see `expected_output_deltaC_sweep.txt`.
