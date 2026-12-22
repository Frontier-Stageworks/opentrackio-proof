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

## Lean command confirmed after final code change

`lake build OverscanAsymmetry` — confirmed after the file reached its final
state; no edits made after this run.
