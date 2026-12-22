# Proof Run Log: `overscan-asymmetry`

## Theorem 1 — `fov_overscan_literal_matches_self_consistent`

- **Tactic**: `simp only [fovOverscanCoord_literal, fovOverscanCoord_selfConsistent]`
  then `congr 1` then `exact undistortPoint_congr' k p (distortion_center_translation_commutes ε'_d ΔP ΔC) h' h`
- **Result**: SUCCESS on the first attempt — exactly the planned proof shape
  (mirroring `fov_undistort_eq`), no revision needed.

## Theorem 2 — `naive_domain_undercovers_witness`

- **Tactic**: `refine ⟨by simp [denominatorNonzero], by simp [denominatorNonzero], ?_⟩`
  for the two trivial domain obligations, then two `Real.sq_sqrt`-based
  `have` steps to resolve `sensorRadius a ^ 2 = 5` and
  `sensorRadius b ^ 2 = 10`, then `simp only [undistortPoint, undistortX,
  radialTerm, TangentialCoefficients.zero]`, `rw [hra, hrb]`, `norm_num`.
- **Result**: SUCCESS on the first attempt — the planned `Real.sq_sqrt`
  approach worked exactly as anticipated in `proof-plan.md`; no fallback
  `rw [show ... from ...]` step was needed.

## Build verification

```
$ lake build OverscanAsymmetry
✔ [3292/3293] Built OverscanAsymmetry (13s)
Build completed successfully (3293 jobs).
```

```
$ lake build        # whole project, no target filter
Build completed successfully (8413 jobs).
```
(Up from 8411 before this capsule — the +2 is `OverscanAsymmetry`'s own two
theorems; no other target count changed, confirming no regression.)

## Axiom check

```
#print axioms fov_overscan_literal_matches_self_consistent
'fov_overscan_literal_matches_self_consistent' depends on axioms: [propext, Classical.choice, Quot.sound]

#print axioms naive_domain_undercovers_witness
'naive_domain_undercovers_witness' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Standard Mathlib axiom set only for both theorems — no `sorryAx`, no
`Lean.ofReduceBool` (would indicate `native_decide`). Matches the success
criteria in `docs/overscan-asymmetry-investigation.md`.

## Lean command confirmed after final code change (original 2 theorems)

`lake build OverscanAsymmetry` — confirmed after the file reached its final
state; no edits made after this run.

## Theorem 3 — `naive_domain_undercovers_entire_rectangle` (follow-up, after laps-audit Finding 2)

- **Attempt 1**: `refine ⟨..., fun q hx hy hq => ?_⟩`, `hrq`/`hrb` via
  `Real.sq_sqrt`, then `rw [hrq] at hbound; rw [hrb]; norm_num; linarith [hbound]`.
  FAILED — `rw [hrq] at hbound` could not find the pattern
  `sensorRadius q ^ 2` inside `hbound` (which was stated directly in terms
  of `q.x, q.y`, never mentioning `sensorRadius` at all — the rewrite
  target was backwards; `hrq` needed to rewrite the *goal*, not `hbound`).
- **Attempt 2**: moved `hrq, hrb` into the `simp only [...]` set applied to
  the goal directly (dropping the separate `hbound` have and the
  mis-directed `rw ... at hbound`), followed by `norm_num`, `rw [abs_lt]`,
  `constructor <;> nlinarith [...]`. FAILED — after `norm_num`, the goal
  had already been simplified by `norm_num`'s own `abs_mul`-style
  normalization into `|1+(q.x^2+q.y^2)| * |q.x| < 33` (a product of two
  separate `abs` terms), not the `|expr| < |expr|` shape `abs_lt` expects
  — `rw [abs_mul, ...]` then failed similarly since there was no `|a*b|`
  left to split (norm_num had already split it).
- **Attempt 3**: `rw [abs_of_nonneg (by positivity : (0:ℝ) ≤ 1+(q.x^2+q.y^2))]`
  directly (dropping the now-unneeded `abs_mul`), then `rcases abs_cases q.x`
  to case-split on the sign of `q.x`, closing each branch with `nlinarith`
  given the box-constraint product hints. SUCCESS —
  `lake build OverscanAsymmetry` → `Built OverscanAsymmetry (6.2s)`,
  `Build completed successfully (3293 jobs)`.

Three attempts total, each a direct, explainable fix for a concrete tactic
error (wrong rewrite direction; then not accounting for `norm_num`'s own
`abs` normalization) — not blind tactic search; each failure's cause is
recorded above per LAPS discipline.

## Build verification (Theorem 3)

```
$ lake build OverscanAsymmetry
✔ [3292/3293] Built OverscanAsymmetry (6.2s)
Build completed successfully (3293 jobs).
```

```
$ lake build        # whole project, no target filter
Build completed successfully (8413 jobs).
```
(Same job count as before Theorem 3 was added — adding a theorem to an
already-registered file does not change the file/target count; no
regression.)

```
$ git diff --stat investigations/overscan_asymmetry/OverscanAsymmetry.lean
 .../overscan_asymmetry/OverscanAsymmetry.lean | 48 ++++++++++++++++++++++
 1 file changed, 48 insertions(+)
```

Confirms the two existing theorems (`fov_overscan_literal_matches_self_consistent`,
`naive_domain_undercovers_witness`) are **byte-for-byte unchanged** — pure
addition, 0 deletions.

## Axiom check (Theorem 3)

```
#print axioms naive_domain_undercovers_entire_rectangle
'naive_domain_undercovers_entire_rectangle' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Standard Mathlib axiom set, same as the other two theorems. No `sorryAx`,
no `Lean.ofReduceBool`.

## Lean command confirmed after final code change (Theorem 3)

`lake build OverscanAsymmetry` — confirmed after the file reached its final
state (Attempt 3); no edits made after this run.
