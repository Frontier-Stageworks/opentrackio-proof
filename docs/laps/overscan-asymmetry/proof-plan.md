# Proof Plan: `overscan-asymmetry`

## Theorem 1 — `fov_overscan_literal_matches_self_consistent`

**Goal shape**: equality of two `SensorPoint`-valued expressions, each
built as `scaleSensorPoint (1/Ω') (undistortPoint k p <arg> h)` for
definitionally-different but propositionally-equal `<arg>`.

**Opening move**: `unfold fovOverscanCoord_literal fovOverscanCoord_selfConsistent`
(or `simp only [...]`), exposing both sides as `scaleSensorPoint (1/Ω') (undistortPoint ...)`.

**Why it matches**: identical outer-wrapper shape on both sides means the
goal reduces to `congr 1` (match the `undistortPoint` arguments), at which
point only the inner argument-equality is left to prove — exactly
`fov_undistort_eq`'s own strategy minus its final add-back step.

**Expected hard step**: none — the inner argument-equality is exactly
`distortion_center_translation_commutes ε'_d ΔP ΔC`, already proven; the
proof-irrelevance step across the two different (but propositionally
equal) `h`/`h'` proofs needs the same local congruence helper
`fov_undistort_eq` uses (reimplemented locally since it's `private`).

**Helper lemmas**: one local, private `undistortPoint_congr'` — a 3-line
restatement of `FovModel.lean`'s own private helper (`subst hε; rfl`),
justified by Lean's privacy rules blocking reuse, not independent
mathematical content.

**Definitions to unfold**: `fovOverscanCoord_literal`,
`fovOverscanCoord_selfConsistent`, `scaleSensorPoint` (only as far as
needed for `congr` to isolate the `undistortPoint` subterms).

**Automation budget**: `unfold`/`simp only` once, `congr 1` once or twice,
`exact`/`rw` with `distortion_center_translation_commutes` once. No
`ring`/`nlinarith`/`field_simp` expected (no raw arithmetic left after the
congruence step — `distortion_center_translation_commutes` already
supplies the needed `SensorPoint` equality).

## Theorem 2 — `naive_domain_undercovers_witness`

**Goal shape**: `∃ ha hb, |x-component of undistortPoint at a| < |x-component at b|`
for fixed concrete `k, p, a, b`.

**Opening move**: provide `ha, hb` directly (both via
`by simp [denominatorNonzero]` — the denominator is literally `1` since
`k.k2=k.k4=k.k6=0`, independent of `r`), then reduce the inequality goal by
unfolding `undistortPoint`/`undistortX`/`radialTerm`/`sensorRadius` and
computing both sides to concrete rationals.

**Why it matches**: the only non-trivial step is resolving
`(sensorRadius a)^2` and `(sensorRadius b)^2` to `5` and `10` respectively
via `Real.sq_sqrt` (needs `0 ≤ a.x^2+a.y^2` etc., closed by `positivity` or
`add_nonneg (sq_nonneg _) (sq_nonneg _)`); `k3=k5=0` means `(sensorRadius·)^4`
and `^6` never need to be evaluated at all (their coefficients kill the
terms regardless of value).

**Expected hard step**: getting Lean to use `(sensorRadius a)^2 = 5` rather
than leaving `Real.sqrt 5` unresolved inside `^2` — standard
`Real.sq_sqrt`/`norm_num` interaction; if `simp`/`norm_num` alone don't
close it, an explicit `rw [show (sensorRadius a) ^ 2 = 5 from ...]` step
closes the gap.

**Helper lemmas**: none beyond the standard Mathlib `Real.sq_sqrt`.

**Definitions to unfold**: `undistortPoint`, `undistortX`, `radialTerm`,
`sensorRadius`, `denominatorNonzero`, `TangentialCoefficients.zero`.

**Automation budget**: `simp`/`norm_num` with the unfolded definitions and
`Real.sq_sqrt` as simp lemmas; `decide` NOT used (real-number arithmetic,
not decidable); no `native_decide`.

**Scope note** (see `ambiguity-register.md` item 1): this proves existence
of a concrete undercovering instance, not a universal theorem over all
parameters — deliberately excluded to avoid real-analysis/compactness
machinery disproportionate to the finding.

## File and build placement

- New file: `investigations/overscan_asymmetry/OverscanAsymmetry.lean`.
- New `[[lean_lib]]` target `OverscanAsymmetry` in `lakefile.toml`,
  `srcDir = "investigations/overscan_asymmetry"`, appended after the
  existing targets (including `PrincipalPointIdentity`), with its name
  appended to `defaultTargets`.
- Imports: `FovModel` (which transitively brings in `ProjectionModel`,
  `DeltaSemantics`, `DistortionModel`, `RadialPolynomial`, `LensSemantics`,
  `CoordinateTypes`) — no other new imports needed.
- Lean check command: `lake build OverscanAsymmetry`.

## Theorem 3 — `naive_domain_undercovers_entire_rectangle` (follow-up)

**Goal shape**: `∃ hb, ∀ q, |q.x|≤2 → |q.y|≤1 → ∀ hq, |undistortX ... q hq| < |undistortX ... b hb|` — existence of `hb` plus a universal bound over the naive rectangle, strictly dominated by the fixed witness `b`.

**Opening move**: `refine ⟨by simp [denominatorNonzero], fun q hx hy hq => ?_⟩` to discharge `hb` (identical to Theorem 2's `ha`/`hb` — denominator is literally `1` regardless of `r`) and introduce the universal variable `q` with its hypotheses.

**Why it matches**: identical structure to Theorem 2's existence packaging, just with an additional `∀ q` layer before the final inequality — reuses exactly the same proof technique for the trivial domain obligation.

**Expected hard step**: proving `|(1+q.x^2+q.y^2)*q.x| ≤ 12` for arbitrary `q` (not a concrete literal) with `|q.x|≤2, |q.y|≤1`. Two sub-steps:
1. `(sensorRadius q)^2 = q.x^2+q.y^2` via `Real.sq_sqrt`, same technique as Theorem 2's `hra`/`hrb` but now symbolic in `q` rather than at a fixed point — expected to go through identically since `Real.sq_sqrt` doesn't care whether its argument is a literal or a variable, only that it's proved nonneg (`by positivity` works symbolically too).
2. The bounded polynomial inequality itself — expected to close via `nlinarith` given the box-constraint hypotheses (`abs_le.mp hx`, `abs_le.mp hy`) as direct arguments, falling back to explicit product hints (`mul_nonneg`/`sq_nonneg` on `(2-q.x), (2+q.x), (1-q.y), (1+q.y)`) if `nlinarith` doesn't find the degree-3 certificate unaided.

**Helper lemmas**: none promoted to the top level — the `≤12` bound is a local `have` inside this one theorem (see `ambiguity-register.md` item 6).

**Definitions to unfold**: `undistortPoint`, `undistortX`, `radialTerm`, `sensorRadius`, `denominatorNonzero`, `TangentialCoefficients.zero` — identical unfold set to Theorem 2.

**Automation budget**: `simp`/`norm_num` for the trivial domain obligation and the `Real.sq_sqrt` rewrite; `nlinarith` (with explicit hint terms if needed) for the bounded inequality; final combination with `b`'s already-known value (`33`, same computation as Theorem 2) via `linarith` or direct numeric comparison.

**Scope note**: proves the bound for the fixed `k,p,b` reused from Theorem 2 — not a general theorem over all radial coefficients (see `ambiguity-register.md` item 5).

**File placement**: same file (`investigations/overscan_asymmetry/OverscanAsymmetry.lean`), appended after `naive_domain_undercovers_witness`, not modifying it. No `lakefile.toml` change needed (target already registered).

## Theorems 4-6 — y-axis bounds and exact overscan-factor corollary (second follow-up)

**Goal shape**: a definition (`aspectPreservingOverscan`, Eq 23/24) plus
two `∀`-bound theorems (x∧y, one per rectangle) plus one numeric corollary
combining attainment at the known points with the formula.

**Opening move**: for `naive_rectangle_axis_bounds` and
`correct_rectangle_axis_bounds`, mirror `naive_domain_undercovers_entire_rectangle`'s
exact proof shape (`refine ⟨by simp [denominatorNonzero], fun q hx hy hq => ?_⟩`
style intro, `Real.sq_sqrt` to resolve `sensorRadius q^2` symbolically,
`nlinarith` with box-constraint product hints for each of the two
conjuncts). For `aspect_preserving_overscan_factors_exact`, reuse the exact
`Real.sq_sqrt`-at-a-literal-point technique `naive_domain_undercovers_witness`
already used for `a`'s and `b`'s x-values, extended to their y-values, then
close the two `aspectPreservingOverscan ... = ...` conjuncts by unfolding
the definition and `norm_num`.

**Why it matches**: identical technique to already-accepted theorems in
this file — no new proof strategy introduced, only a new domain (asymmetric
rectangle) and a new target component (y instead of x).

**Expected hard step**: the asymmetric correct-rectangle domain
(`-3≤q.x≤1`) needs different `nlinarith` hint products than the symmetric
naive-rectangle domain (`(q.x+3)*(1-q.x)≥0`, `(1-q.y)*(1+q.y)≥0` instead of
`(2-q.x)*(2+q.x)≥0`) — expected to be a direct, mechanical adaptation, not a
new proof idea.

**Helper lemmas**: none promoted to the top level — same Local-First Rule
rationale as Theorem 3.

**Definitions to unfold**: `aspectPreservingOverscan` (new),
`undistortPoint`, `undistortX`, `undistortY`, `radialTerm`, `sensorRadius`,
`denominatorNonzero`, `TangentialCoefficients.zero` (all existing).

**Automation budget**: `simp`/`norm_num` for domain obligations and
`Real.sq_sqrt` rewrites; `nlinarith` with explicit hint terms for each
bound conjunct; `norm_num` for the final numeral arithmetic
(`aspectPreservingOverscan 4 2 12 6 = 6`, `aspectPreservingOverscan 4 2 33 11 = 16.5`).

**Scope note**: fixed `k,p` and the two existing rectangles only — no
general `∀ k,p,w,h` theorem, no sup/compactness machinery (see
`ambiguity-register.md` items 7-9).

**File placement**: same file, appended after
`naive_domain_undercovers_entire_rectangle`, not modifying any existing
content. No `lakefile.toml` change needed.
