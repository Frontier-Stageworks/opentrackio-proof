# Proof Capsule: `overscan-asymmetry`

## Context

Continuation of the overscan-asymmetry investigation
(`docs/overscan-asymmetry-investigation.md`), itself a focused follow-up on
`docs/specification-questions.md` SQ-OL-02 ("Overscan asymmetry", status
**deferred** — not changed by this capsule). Section 6 of that document
identifies exactly two theorems to formalize; this capsule builds them.

This capsule is **separate** from `docs/laps/principal-point-conversion/`,
`docs/laps/otrk-manuscript-principal-point-identity/`, and every capsule
under `openlensio_semantics/`. Nothing in `openlensio_semantics/` is
modified — `DeltaSemantics.lean`, `ProjectionModel.lean`, `FovModel.lean`
are imported read-only.

## Target theorems (plain English)

**Theorem 1 — `fov_overscan_literal_matches_self_consistent`.** The
OpenLensIO spec's Eq (15) (FOV-characterisation overscan), written exactly
as printed (`ε'_Ω' = (1/Ω')·U(ε_d−ΔC−ΔP)`, using the unprimed `ε_d` and an
explicit `ΔP` subtraction — the same argument shape as Eq (8)), equals what
Eq (15) would look like if it used the FOV section's own established Eq
(10) convention instead (`ε'_Ω' = (1/Ω')·U(ε'_d−ΔC)`, primed `ε'_d`, no
`ΔP`), given Eq (13)'s stated relation `ε_d = ε'_d + ΔP`. Resolves finding
(a) of the investigation doc: the apparent Eq(15)/Eq(10) inconsistency is
notational, not mathematical.

**Theorem 2 — `naive_domain_undercovers_witness`.** A concrete, fully
rational counterexample: a specific point in the *correctly* `ΔP`-shifted
overscan-sampling domain produces a larger-magnitude undistorted coordinate
than every corner of the *naively unshifted* domain — i.e. a kernel-checked
witness that reusing the real sensor rectangle's bounds directly as bounds
on `ε'_d` (a plausible misreading of Appendix A.1's "modifying the
definition of `ε_u^i` in Equation (22)") can genuinely fail to bound the
required region. Resolves finding (c).

## Copied target statements

```lean
def scaleSensorPoint (s : ℝ) (q : SensorPoint) : SensorPoint := ⟨s * q.x, s * q.y⟩

noncomputable def fovOverscanCoord_literal
    (k : RadialCoefficients) (p : TangentialCoefficients)
    (Ω' : ℝ) (ε_d ΔC ΔP : SensorPoint)
    (h : denominatorNonzero k (sensorRadius (subSensorPoints (subSensorPoints ε_d ΔC) ΔP))) :
    SensorPoint :=
  scaleSensorPoint (1 / Ω') (undistortPoint k p (subSensorPoints (subSensorPoints ε_d ΔC) ΔP) h)

noncomputable def fovOverscanCoord_selfConsistent
    (k : RadialCoefficients) (p : TangentialCoefficients)
    (Ω' : ℝ) (ε'_d ΔC : SensorPoint)
    (h : denominatorNonzero k (sensorRadius (subSensorPoints ε'_d ΔC))) :
    SensorPoint :=
  scaleSensorPoint (1 / Ω') (undistortPoint k p (subSensorPoints ε'_d ΔC) h)

theorem fov_overscan_literal_matches_self_consistent
    (k : RadialCoefficients) (p : TangentialCoefficients)
    (Ω' : ℝ) (ε'_d ΔC ΔP : SensorPoint)
    (h  : denominatorNonzero k (sensorRadius (subSensorPoints ε'_d ΔC)))
    (h' : denominatorNonzero k (sensorRadius (subSensorPoints (subSensorPoints (addSensorPoints ε'_d ΔP) ΔC) ΔP))) :
    fovOverscanCoord_literal k p Ω' (addSensorPoints ε'_d ΔP) ΔC ΔP h' =
    fovOverscanCoord_selfConsistent k p Ω' ε'_d ΔC h := ...

theorem naive_domain_undercovers_witness :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    let a : SensorPoint := ⟨2, 1⟩
    let b : SensorPoint := ⟨-3, 1⟩
    ∃ (ha : denominatorNonzero k (sensorRadius a)) (hb : denominatorNonzero k (sensorRadius b)),
      |(undistortPoint k p a ha).x| < |(undistortPoint k p b hb).x| := ...
```

## Objects and parameters

- `k : RadialCoefficients`, `p : TangentialCoefficients` — existing, from
  `RadialPolynomial.lean`/`DistortionModel.lean`.
- `ε'_d, ΔC, ΔP, ε_d : SensorPoint` — existing, from `CoordinateTypes.lean`.
- `Ω' : ℝ` — new, the FOV overscan scalar (Eq 15's `Ω'`). No positivity
  constraint needed for Theorem 1 (pure algebraic identity holds for any
  `Ω' ≠ 0`... actually holds even at `Ω'=0` since both sides use the same
  `1/Ω'` factor and `1/0=0` in Lean — no hypothesis on `Ω'` needed at all).
- `h, h'` — existing `denominatorNonzero` evidence, dependent on the
  (definitionally different but propositionally equal) `SensorPoint`
  arguments, same pattern `fov_undistort_eq` already uses.

## Conclusion

Theorem 1: `fovOverscanCoord_literal ... = fovOverscanCoord_selfConsistent ...`
Theorem 2: existence of `ha, hb` making a strict magnitude inequality hold
at the fixed concrete points.

## Theorem 3 (added as a follow-up, per `laps-audit`'s Finding 2)

**`naive_domain_undercovers_entire_rectangle`** — strengthens Theorem 2
(without modifying it): the existing witness compared `b` against only one
corner (`a=(2,1)`) of the naive rectangle. The audit
(`docs/laps/overscan-asymmetry/audit-report.md`, Finding 2) independently
re-derived, by hand, that `a` is in fact the *global maximum* of
`|undistortX|` over the *entire* rectangle `[-2,2]×[-1,1]`
(`f(x,y)=(1+x²+y²)x` has `∂f/∂x=1+3x²+y²>0` everywhere, so `f` is strictly
increasing in `x` for any fixed `y`, hence maximized over the whole
rectangle — not merely among corners — at `x=2`, and then increasing in
`y²`, maximized at `|y|=1`). This theorem makes that fact itself
machine-checked: **every** point `q` in the naive rectangle (universally
quantified, not sampled) has strictly smaller `|undistortX|` than the
witness `b`.

```lean
theorem naive_domain_undercovers_entire_rectangle :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    let b : SensorPoint := ⟨-3, 1⟩
    ∃ (hb : denominatorNonzero k (sensorRadius b)),
      ∀ (q : SensorPoint), |q.x| ≤ 2 → |q.y| ≤ 1 →
        ∀ (hq : denominatorNonzero k (sensorRadius q)),
          |(undistortPoint k p q hq).x| < |(undistortPoint k p b hb).x| := ...
```

Reuses the exact same `k`, `p`, `b` as `naive_domain_undercovers_witness`
(not restated independently) so the connection between the two theorems is
direct, not coincidental.

## Definitions expected

`scaleSensorPoint`, `fovOverscanCoord_literal`, `fovOverscanCoord_selfConsistent`
— all new, all local to this capsule's file. A local private helper lemma
`undistortPoint_congr'` (re-derivation of `FovModel.lean`'s `private`
`undistortPoint_congr`, which cannot be imported across file boundaries due
to Lean's privacy rules — a 3-line `subst; rfl`, not a modification of that
file).

## Load-bearing definitions

None beyond the above — everything else is reused, unmodified, from
`openlensio_semantics`.

## Theorem families expected

Three theorems: the original two independent ones, plus Theorem 3 which
directly strengthens Theorem 2 (shares its concrete data) — not a fully
independent family member, but also not a helper internal to Theorem 2's
own proof (Theorem 2 is not modified). Different proof shapes across the
three: an algebraic congruence identity (1), a concrete numeric existence
witness (2), and a bounded universal inequality (3).

## Executable/packaging artifacts expected

None required by this capsule — the richer numerical illustration is
`battery-tester/overscan_asymmetry_check/overscan_check.py`, already built
and preserved separately (not duplicated here).

## Theorems 4-6 (added as a second follow-up, per explicit user request)

Everything proved so far (Theorems 1-3) is **x-component only**. OpenLensIO
Eq (23)/(24)'s actual overscan factor combines *both* axes:
`w_Ω = 2·max(maxX, (w/h)·maxY)`, `Ω = w_Ω/w`. This follow-up proves the
exact aspect-ratio-preserving `Ω` for the *same* worked example already in
the file (`k=(1,0,0,0,0,0)`, `p=0`, naive rectangle `[-2,2]×[-1,1]`
i.e. `w=4,h=2`, correct/shifted rectangle `[-3,1]×[-1,1]`), now accounting
for the y-axis.

**Target values** (independently re-derived by hand before any Lean work,
not merely asserted — see `docs/overscan-asymmetry-investigation.md` §11
for the full derivation): `Ω_naive = 6`, `Ω_correct = 16.5`.

```lean
noncomputable def aspectPreservingOverscan (w h maxX maxY : ℝ) : ℝ :=
  (2 * max maxX ((w / h) * maxY)) / w

theorem naive_rectangle_axis_bounds :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    ∀ (q : SensorPoint), |q.x| ≤ 2 → |q.y| ≤ 1 →
      ∀ (hq : denominatorNonzero k (sensorRadius q)),
        |(undistortPoint k p q hq).x| ≤ 12 ∧ |(undistortPoint k p q hq).y| ≤ 6 := ...

theorem correct_rectangle_axis_bounds :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    ∀ (q : SensorPoint), -3 ≤ q.x → q.x ≤ 1 → |q.y| ≤ 1 →
      ∀ (hq : denominatorNonzero k (sensorRadius q)),
        |(undistortPoint k p q hq).x| ≤ 33 ∧ |(undistortPoint k p q hq).y| ≤ 11 := ...

theorem aspect_preserving_overscan_factors_exact :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    let a : SensorPoint := ⟨2, 1⟩
    let b : SensorPoint := ⟨-3, 1⟩
    ∃ (ha : denominatorNonzero k (sensorRadius a)) (hb : denominatorNonzero k (sensorRadius b)),
      |(undistortPoint k p a ha).x| = 12 ∧ |(undistortPoint k p a ha).y| = 6 ∧
      |(undistortPoint k p b hb).x| = 33 ∧ |(undistortPoint k p b hb).y| = 11 ∧
      aspectPreservingOverscan 4 2 12 6 = 6 ∧
      aspectPreservingOverscan 4 2 33 11 = 16.5 := ...
```

`naive_rectangle_axis_bounds`'s x-half re-derives what
`naive_domain_undercovers_entire_rectangle` already established internally
(that proof's `≤12` bound was never exposed as a standalone, reusable
fact); its y-half, and all of `correct_rectangle_axis_bounds`, are
genuinely new. `aspect_preserving_overscan_factors_exact` reuses the exact
same points `a=(2,1)`, `b=(-3,1)` as `naive_domain_undercovers_witness`
(not restated independently), combining the already-proven x-values (12,
33) with newly-proven y-values (6, 11) and the overscan-factor formula.

**Scope boundary (explicit, per instruction not to broaden)**: fixed to
this one `k,p` pair and these two specific rectangles — not a general
`∀ k,p,w,h` theorem. No new numerical test harness was added; the existing
`battery-tester/overscan_asymmetry_check/overscan_check.py` already
illustrates the same Eq (23)/(24) formula at different (floating-point,
richer) parameters.
