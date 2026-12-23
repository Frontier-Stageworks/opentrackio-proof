# Proof Run Log — Rigid-Transform Group Laws

Slug: `rigid-transform-group-laws`. Date: 2026-12-22.

## Setup

- New file: `camera_pose/RigidTransform.lean`.
- New `lakefile.toml` target: `RigidTransform`, `srcDir = "camera_pose"`,
  added to `defaultTargets`.
- Imports: `Mathlib.LinearAlgebra.UnitaryGroup`, `Mathlib.Data.Matrix.Mul`,
  `Mathlib.Data.Real.Basic`, `Mathlib.LinearAlgebra.Matrix.Notation`,
  `Mathlib.LinearAlgebra.Matrix.Determinant.Basic`.

## Failed-tactic log (per Lean-Proof Micro Discipline — record before next attempt)

1. **First full draft** (`ProperRotation3`, `RigidTransform`, all
   definitions/theorems in one pass): failed with "unknown identifier `ℝ`"
   — classification: missing import (`Mathlib.Data.Real.Basic` not yet
   imported; `UnitaryGroup`/`Matrix.Mul` don't transitively expose the `ℝ`
   notation on their own in this build). Fix: added the import. This single
   missing import cascaded into every downstream error in that run (anonymous
   constructor notation failing, field projections failing) because
   `ProperRotation3` itself failed to elaborate — not independent bugs.
2. After fixing imports: `Mathlib.Data.Matrix.Notation` module object file
   did not exist in this build — classification: wrong module path guessed
   for the `!![...]` notation. Fix: corrected to `Mathlib.LinearAlgebra.
   Matrix.Notation` (confirmed present via `find`).
3. `inverted` failed to compile: "depends on `inv`, which is noncomputable"
   — classification: expected (subtype `Group.inv` is classically defined,
   same boundary this repo already draws elsewhere for `noncomputable`
   exact-real functions). Fix: marked `inverted` `noncomputable`.
4. `compose_apply`/`compose_assoc`'s first `rw [Matrix.mulVec_add, ←
   Matrix.mulVec_mulVec]` failed: pattern `(?M*?N)*ᵥ?v` not found —
   classification: goal-shape mismatch, not a missing lemma. The `simp only
   [apply, compose]` unfold left the composed rotation as `↑(p2.rot*p1.rot)`
   — a `Subtype`/`Submonoid` coercion of a product — not yet a literal
   `Matrix * Matrix` term, so `mulVec_mulVec`'s pattern (which is about
   literal matrix multiplication) couldn't match until the coercion was
   pushed through the product first. Fix: inserted `push_cast` before the
   `rw` to normalize `↑(a*b)` to `↑a*↑b`, and (after that) used
   `Matrix.mulVec_mulVec` in its *forward* direction (confirmed its actual
   statement is `M *ᵥ N *ᵥ v = (M*N)*ᵥv`, i.e. left-to-right, not the
   direction this plan's prose initially wrote) rather than `←`.
5. `compose_assoc`/`inverted_compose_self`'s structure-equality closing via
   `cases ...; simp_all` left an unsolved `rot = rot ∧ trans = trans`
   conjunction goal — classification: wrong closing tactic, not an algebra
   gap (`hrot`/`htrans` were already proved, just not connected to the
   goal correctly by `cases`+`simp_all`). Fix: added `@[ext]` to the
   `RigidTransform` structure and closed with `exact RigidTransform.ext
   hrot htrans` directly.
6. `inverted`'s original definition `(p.rot⁻¹ : Matrix (Fin 3) (Fin 3) ℝ)`
   (inline, no `let`) produced, downstream, a goal with `(↑p.rot)⁻¹`
   (Matrix's own ring/nonsingular inverse) instead of `↑(p.rot⁻¹)` (the
   subtype's group inverse, coerced) — classification: elaboration
   ambiguity, not a false mathematical claim (the two are equal for
   orthogonal matrices, but are different Lean `Inv` instances, and the
   type ascription let Lean's elaborator resolve `⁻¹` against the wrong
   one). Fix: pinned `r : ProperRotation3 := p.rot⁻¹` via `let` before
   coercing, forcing `⁻¹` to resolve against the subtype's `Inv` instance
   unambiguously.
7. `compose_inverted_self`'s `hrotval` proof: `exact_mod_cast mul_inv_cancel
   p.rot` failed with a residual `↑(p.rot*p.rot⁻¹) = 1` mismatch —
   classification: `norm_cast`'s automatic normalization didn't fully align
   with the goal's exact shape. Fix: replaced with `exact congrArg
   (Subtype.val) (mul_inv_cancel p.rot)`, which works because `Subtype.val`
   of a `Submonoid` product/one is definitionally the product/one of the
   `.val`s — no cast-lemma search needed, just definitional unfolding.
8. `compose_inverted_self`'s `htrans` goal: `rw [← Matrix.mulVec_neg, ←
   Matrix.mulVec_mulVec, hrotval, ...]` failed to find the `(?M*?N)*ᵥ?v`
   pattern — classification: same direction confusion as #4 above, in the
   other direction this time (the goal already had the "uncomposed" form
   `M *ᵥ (N *ᵥ v)` present, needing the *forward* rewrite to reach
   `(M*N)*ᵥv`, not `←`). Fix: removed the stray `←` before
   `Matrix.mulVec_mulVec` in this specific rewrite.

No algebra tripwire (two-failure / two-rewrite) was triggered in the
LAPS-tracked sense: every failure above was a goal-shape/elaboration
mismatch resolved by inspecting the exact error and adjusting the specific
rewrite direction or coercion path, not repeated blind retries of the same
tactic. No `algebra-plan.md` was needed.

## Final state

- `lake env lean camera_pose/RigidTransform.lean` → exit 0, no warnings.
- `lake build` (whole repo) → `Build completed successfully (8415 jobs)`.
  Jobs count increased from the previously-documented ~8400 by exactly the
  new target's additions; all pre-existing warnings in the tail output are
  in files this slice never touched (`opencv_opentrackio_proofs/Pipeline/
  TightBoundsWithDenominator.lean` etc.), confirmed unaffected.
- `#print axioms` on all 6 declarations (`compose_apply`, `compose_assoc`,
  `inverted_compose_self`, `compose_inverted_self`, `compose_rot_coe`,
  `rotZ90_mem`): `[propext, Classical.choice, Quot.sound]` only — standard
  Mathlib axiom set, no `sorryAx`, no project-declared `axiom`. Checked by
  temporarily appending `#print axioms` lines to the file, running the
  narrow Lean check, recording the output, then removing them before this
  log was written (not left in the final file).
- `grep -REn --include="*.lean" --exclude-dir=".lake" "sorry|admit|set_option
  warn\.sorry|^unsafe|^partial" camera_pose/` → no matches.
- No existing file under the four protected proof projects was modified
  (`git status --short` confirms only `lakefile.toml`,
  `docs/laps/camera-pose-orientation/ambiguity-register.md`, and new files
  under `camera_pose/` and `docs/laps/rigid-transform-group-laws/`).
