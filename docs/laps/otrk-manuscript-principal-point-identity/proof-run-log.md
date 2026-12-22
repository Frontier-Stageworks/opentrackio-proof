# Proof Run Log: `otrk-manuscript-principal-point-identity`

## Attempt 1

- **Tactic**: `field_simp` then `ring`
- **Result**: FAILED — `ring` reported "No goals to be solved" at the line
  following `field_simp`. `field_simp` already closed the goal on its own
  in this Mathlib version (its internal normalization was sufficient for
  this particular identity, with no residual non-ring-normal-form gap).
- **Fix**: removed the trailing `ring` call.

## Attempt 2

- **Tactic**: `field_simp` alone
- **Result**: SUCCESS. `lake build PrincipalPointIdentity` →
  `Built PrincipalPointIdentity (6.2s)` / `(1.9s)` on a clean rebuild,
  `Build completed successfully (3286 jobs)`.

## Axiom check

```
#print axioms manuscript_principal_point_formula_matches_corrected
'manuscript_principal_point_formula_matches_corrected' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Standard Mathlib axiom set only — no `sorryAx`, no `Lean.ofReduceBool`
(would indicate `native_decide`). Matches the success criteria in
`docs/otrk-math-remaining-findings-plan.md`.

## Full project build

`lake build` (whole project, no target filter) also run after this change:
`Build completed successfully (8411 jobs)` — one pre-existing unused-variable
warning in `opencv_opentrackio_proofs/Pipeline/PixelIffHelpersY.lean` (not
touched by this capsule, present before this change). No regressions.

## Lean command confirmed after final code change

`lake build PrincipalPointIdentity` — confirmed after the Attempt 2 edit,
no further edits made after this run.
