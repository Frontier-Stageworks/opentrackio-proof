# Findings: Remaining `otrk_math` Discrepancies (§6 items 1, 2b, 3, 4)

Phase 4 (final write-up) of the 4-phase investigation whose plan is in
[`otrk-math-remaining-findings-plan.md`](otrk-math-remaining-findings-plan.md).
Covers the four items in
[`reference-index-otrk-math.md`](reference-index-otrk-math.md) §6 not
already closed by
[`tangential-units-cross-check.md`](tangential-units-cross-check.md) /
[`opencv-projectpoints-cross-check.md`](opencv-projectpoints-cross-check.md).

As instructed: no existing proof, no upstream/reference file, and no entry
in `docs/specification-questions.md` was modified. The one new Lean
artifact lives in its own directory, separate from the audited proof suite
(§2 below).

---

## 1. Quaternion `Re/Im` convention — confirmed documentation-only typo

**Claim investigated**: `doc/OpenTrackIO_Mathematics.tex:230-232` states a
rotation-by-`α`-around-unit-axis-`a` quaternion has `Re(q)=sin(α/2)`,
`Im(q)=cos(α/2)·a` — the reverse of the standard convention and of
`algebra.h:444-449`'s `rotation_quaternion`.

**Method**: dimensional/convention comparison plus a numerical driver
(`battery-tester/otrk_math_cross_check/quaternion_and_inverse_gap/check_quaternion.cpp`,
linked directly against the unmodified `reference/opentrackio/algebra.h`)
running four checks.

**Results**:
1. Right-hand-rule check: `rotate(rotation_quaternion(90°, +z), +x) = (0,1,0)`
   exactly — matches the expected right-hand rotation.
2. Norm preservation: `|rotate(q,v)| = |v|` to float precision for an
   arbitrary `v` and an arbitrary-axis `q` — confirms it's a genuine
   rotation, not merely norm-approximate.
3. Composition homomorphism: `rotate(q1*q2, v) = rotate(q1, rotate(q2, v))`
   to `2.4×10⁻⁷` (float-precision) agreement — confirms the code's
   composition order matches the manuscript's own intended semantics
   (`M1⁻¹` assembled by successive `A(...)∘A(...)` composition, tex:188-203).
4. Literally following the manuscript's stated (swapped) convention at
   `θ=60°` produces a **120° rotation instead of 60°**, exactly matching
   the predicted `(180°−θ)` substitution error — not merely "a different
   number," but precisely the algebraically-predicted wrong angle.

**Conclusion**: the manuscript's prose has a sin/cos typo in one sentence;
the code (`algebra.h`) is correct, standard, and internally consistent
throughout (composition, inversion, and the Euler-angle assembly in
`main.cpp` all check out). No code bug, no proof gap — this is a
documentation issue in an externally-authored reference, not something
this repository's proofs make any claim about.

**Disposition**: no Lean work (justified in the plan, Finding 1). Evidence
above is numerical, reproducible, and sufficient on its own.

---

## 2. Principal-point conversion — confirmed agreement, one Lean lemma added

**Claim investigated**: does the manuscript's own principal-point
conversion (tex:917-928, `s_x = a_x·(c̄_x/b_x − 1/2)`) match our
already-proven **corrected** formula
(`PrincipalPointConversion.lean`'s `principal_point_conversion_necessary`,
`ΔPx = (w/w_shader)·(cx − w_shader/2)`), or the earlier **buggy** formula
our proof refuted (`ΔPx = (w/w_shader)·cx`, missing the `−w_shader/2` term)?

**Method**: symbolic comparison, a numeric three-way cross-check (Phase 1),
and one machine-checked Lean theorem (Phase 3).

**Numeric cross-check** (plausible 35mm-cine-style camera:
`a_x=24mm, b_x=4096px, fx=3400px, cx=2100px`):

```
f/F  (A manuscript) = 19.921875
f/F  (B our Lean)   = 19.921875
f/F  (C official conversion paper, corrected 2025-09-02) = 19.921875

s_x/ΔPx (A manuscript, literal a*(c/b-1/2))  = 0.304688
s_x/ΔPx (B our Lean corrected theorem)        = 0.304688
s_x/ΔPx (C official paper, corrected)         = 0.304688
s_x/ΔPx (buggy formula, for contrast)         = 12.304688
```

All three independently-stated formulas agree to float precision; the
buggy formula is off by nearly 12mm (half the sensor width) — a large,
not subtle, discrepancy, confirming the "buggy" and "corrected" formulas
are easy to tell apart numerically, not a close call.

**Lean theorem** (new, standalone — see §2.1 below):
`manuscript_principal_point_formula_matches_corrected : ∀ a b c : ℝ, b ≠ 0 →
a*(c/b−1/2) = (a/b)*(c−b/2)`, proved by `field_simp` alone. Compiles clean
(`lake build PrincipalPointIdentity`), axiom set `[propext, Classical.choice,
Quot.sound]` (standard Mathlib, no `sorry`, no `native_decide`).

**Conclusion**: the `otrk_math` manuscript's principal-point conversion is
the same (correct) formula as our proof's corrected conclusion, both
pointwise (numeric) and exactly (Lean). This also indirectly confirms the
official `OpenCV_to_OpenTrackIO.pdf`'s "corrected version as of 2025-09-02"
note is reflected consistently across both documents — no new bug found
here, in contrast to the tangential conversion (already reported separately).

### 2.1 New Lean artifact (kept separate from the audited proof suite)

| | |
|---|---|
| File | `investigations/otrk_manuscript_cross_check/PrincipalPointIdentity.lean` |
| Lake target | `PrincipalPointIdentity` (new `[[lean_lib]]`, `lakefile.toml`) |
| LAPS capsule | `docs/laps/otrk-manuscript-principal-point-identity/` (`proof-capsule.md`, `statement-audit.md`, `ambiguity-register.md`, `proof-plan.md`, `proof-run-log.md`, `proof-review.md`) |
| Build check | `lake build PrincipalPointIdentity` → clean; full-project `lake build` → clean (8411 jobs), no regressions |
| Imports | `Mathlib.Tactic` only — does **not** import `opencv_opentrackio_proofs/PrincipalPointConversion.lean`, per the separation requirement |

**Disposition**: this is intentionally the only Lean deliverable from this
whole investigation (plan, Finding 2) — a small, low-effort,
high-clarity-value transcription-fidelity check, not the start of a larger
project. The y-axis analogue and a deeper formalization of the manuscript's
pipeline were considered and explicitly deferred (see
`ambiguity-register.md`), consistent with "do not formalize unnecessarily."

---

## 3. Overscan — scope gap, refined (not resolved) characterization of SQ-OL-02

**Claim investigated**: does `otrk_math`'s rigorous overscan definition
(tex:702-761, `σ̄_D/σ̂_D/σ_D`, `σ̄_U/σ̂_U/σ_U` as set-containment minimizations)
shed light on the existing, deferred `SQ-OL-02` ("Overscan asymmetry")?

**Method**: side-by-side re-reading of the actual OpenLensIO spec equations
(Eq 4, 8, 10, 15 — re-extracted from `docs/OpenLensIO_v1-0-1.pdf` pages 6-7)
against the manuscript's `σ̄/σ̂` construction.

**Refined finding**: `SQ-OL-02` currently says the overscan equations "drop
the ΔC and ΔP offsets asymmetrically between the two forms... with no
explanation." Re-reading the actual equations pins this down more
precisely:

- **Eq (4)** (projection-matrix, no overscan): `ε_u = U(ε_d−ΔC−ΔP) + ΔC + ΔP`.
- **Eq (8)** (projection-matrix, with overscan): `ε_Ω = (1/Ω)·U(ε_d−ΔC−ΔP)`
  — same argument to `U` as Eq (4), but the `+ΔC+ΔP` add-back after `U` is
  dropped.
- **Eq (10)** (FOV, no overscan): `ε'_u = U(ε'_d−ΔC) + ΔC` — note: **primed**
  `ε'_d`, and **no** `ΔP` subtracted (by this point `ΔP` has already been
  absorbed into the prime/unprime relationship, Eq 12-13).
- **Eq (15)** (FOV, with overscan): `ε'_Ω' = (1/Ω')·U(ε_d−ΔC−ΔP)` — uses
  the **unprimed** `ε_d` and **does** subtract `ΔP`, i.e. the same argument
  form as Eq (4)/(8), not the form its own section established two
  equations earlier (Eq 10).

So the "asymmetry" is most precisely located in Eq (15): it appears to copy
Eq (8)'s argument form into the FOV-characterisation section rather than
adapting Eq (10)'s own established convention — consistent with a
copy/paste slip rather than a principled modeling choice, though this
investigation cannot confirm authorial intent.

**Does `otrk_math`'s treatment resolve this?** No — it answers a different
question. Its `σ̄_D` vs. `σ̂_D` split corresponds to the "unfolded"
(separate `M6`) vs. "folded" (`ĉ=c+s`) pipeline factorizations, which the
manuscript itself proves algebraically equivalent elsewhere (verified
independently in this investigation's first turn). Taking `σ_D=max(σ̄_D,σ̂_D)`
is therefore a safety margin between two equal-in-principle quantities, not
a reconciliation of OpenLensIO's genuinely-different FOV vs.
projection-matrix characterisations. The manuscript doesn't attempt that
reconciliation either — tex:753-756 (echoing the spec's own page-7 remark)
explicitly notes `σ_D` and `σ_U` "can indeed be different."

**Disposition**: no Lean work (plan, Finding 3) — `SQ-OL-02` already states,
in this repository's own words, that no overscan theorems are to be
attempted until the specification resolves this, and nothing here changes
that calculus. This refined equation-level characterization is offered as
context for whoever next revisits `SQ-OL-02`; its status is unchanged.

**Update:** a later, deeper focused investigation picked this up again —
independently derived the coverage conditions, found the Eq(8)/Eq(15)
asymmetry is notational rather than mathematical (now a proved Lean
theorem), and identified a genuine, numerically-demonstrated ambiguity in
Appendix A.1's recipe for computing the FOV form's overscan factor. Two new
standalone theorems were added (still outside the audited suite;
`SQ-OL-02`'s status is still unchanged). See
`docs/overscan-asymmetry-investigation.md`.

---

## 4. `M4⁻¹` approximate-inverse gap — quantified numerically

**Claim investigated**: the manuscript states (tex:433-434) "there is no
closed-form expression of the inverse" — `M4⁻¹` is an approximation of
`M4`'s true inverse, not the inverse itself. This is consistent with the
already-open `SQ-OL-07` ("Invertibility and continuity of U") and the
existing `docs/laps/nonconstructive-left-inverse/` work.

**Method**: run the real `lens.cpp`
(`battery-tester/otrk_math_cross_check/quaternion_and_inverse_gap/check_m4_inverse_gap.cpp`,
linked unmodified) with the standard first-order series-inverse
coefficients (`k=−l, g=−h`, the textbook leading-order inversion of the
Brown-Conrady rational series — the same approximation a real-time shader
uses when only one direction's coefficients are available and no iterative
refinement is performed), at realistic magnitudes derived from OpenCV-style
values (`k1=0.02, k2=−0.004, p1=0.003, p2=−0.0015` at `F=25mm`, via the
corrected conversion from `tangential-units-cross-check.md`).

**Result** — round-trip gap `|M4⁻¹(M4(x_U)) − x_U|` vs. distance from the
optical axis:

```
 r(mm)        x_U         gap(mm)        gap/r^2
  1.00  ( 0.96, 0.29)   0.00000007     0.00000007
  2.00  ( 1.92, 0.57)   0.00000040     0.00000010
  4.00  ( 3.83, 1.15)   0.00000346     0.00000022
  8.00  ( 7.66, 2.30)   0.00008380     0.00000131
 12.00  (11.49, 3.45)   0.00057852     0.00000402
 16.00  (15.33, 4.60)   0.00221004     0.00000863
 20.00  (19.16, 5.75)   0.00591118     0.00001478
 24.00  (22.99, 6.90)   0.01222468     0.00002122
```

The gap is negligible near the optical axis (`~7×10⁻⁸mm` at `r=1mm`) and
grows monotonically to a measurable `~0.012mm` at the field edge
(`r=24mm`, roughly half the sensor half-width for a 48mm-wide sensor) — the
`gap/r²` column itself growing (not constant) indicates the residual is a
higher-than-second-order effect, consistent with (though not a tight proof
of) the expected `O(r⁴)` leading-order truncation term of a first-order
series inverse.

**Conclusion**: confirms, with a concrete and realistically-scaled
measurement, exactly what the manuscript and `SQ-OL-07` already say
qualitatively — `M4⁻¹` is a genuine approximation whose error is small but
non-negligible away from the optical axis. No contradiction found; this
strengthens the existing open question's evidentiary basis rather than
resolving it.

**Disposition**: no new Lean work (plan, Finding 4) — formalizing a general
round-trip-error bound for the 6-radial/2-tangential Brown-Conrady series
would duplicate or extend `docs/laps/nonconstructive-left-inverse/`'s
existing, already-scoped territory. This numeric result is filed as
supporting evidence for `SQ-OL-07`, which remains open and unchanged.

---

## Summary table

| # | Finding | Disposition | Evidence produced |
|---|---|---|---|
| 1 | Quaternion sin/cos swap | Documentation typo, no code/proof issue | 4 numerical checks, preserved at `battery-tester/otrk_math_cross_check/quaternion_and_inverse_gap/` |
| 2 | Principal-point conversion | Confirmed correct; one Lean lemma added | Numeric 3-way cross-check (`battery-tester/otrk_math_cross_check/principal_point_numeric/`) + `PrincipalPointIdentity.lean` (new, separate target, builds clean) |
| 3 | Overscan rigor gap | Scope gap, `SQ-OL-02` unchanged; characterization refined | Equation-level re-derivation from the primary spec PDF |
| 4 | `M4⁻¹` approximate inverse | Already-tracked (`SQ-OL-07`), now quantified | Numeric round-trip-gap sweep, preserved at `battery-tester/otrk_math_cross_check/quaternion_and_inverse_gap/` |

## Limitations and unresolved questions

- Finding 1's numerical checks establish the code's *self*-consistency and
  standard-convention compliance; they do not (and were not intended to)
  formally verify the entire `M1`/pose pipeline — no such proof exists in
  this repository, and none was created here (see plan, Finding 1, for why
  that would be scope creep beyond what was flagged).
- Finding 2's Lean theorem is a transcription-fidelity check, not a
  rederivation of the conversion's physical correctness — that question was
  already closed by `PrincipalPointConversion.lean`, which this capsule
  deliberately does not reopen, import, or modify.
- Finding 3 is explicitly *not* resolved — it remains blocked on the
  OpenLensIO spec authors, same as before this investigation. The refined
  Eq-8-vs-Eq-15 characterization is new context, not a fix.
- Finding 4's `gap/r²` trend is observational, not a proved asymptotic
  rate — a tight big-O bound (if ever wanted) belongs in
  `nonconstructive-left-inverse`'s own scope, not here.
- All numerical drivers from this investigation (`check_quaternion.cpp`,
  `check_m4_inverse_gap.cpp`, `check_tangential.cpp`, the `projectpoints_sweep/`
  pipeline, `check_principal_point.py`) are preserved, version-controlled,
  and re-verified reproducible at `battery-tester/otrk_math_cross_check/`
  (see that directory's README for the full index, dependency versions, and
  per-check pointers back to this document, `docs/specification-questions.md`,
  and the relevant Lean theorems). They remain organizationally separate
  from the audited proof suite, consistent with "Keep new proofs and tests
  separate from the existing proof suite" — none of them are wired into
  `lake build` or the main `battery-tester/run.py` JSON-fixture harness.

No existing proof, specification document, or upstream/reference file was
modified. `docs/specification-questions.md`'s `SQ-OL-02`, `SQ-OL-07`, and
`SQ-CV-06` entries are all unchanged.
