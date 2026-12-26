# Proof Run Log — Slice A (Quaternion ↔ Rotation-Matrix, z-axis)

Slug: `quaternion-rotation-equivalence`. Date: 2026-12-23.

## Setup

- New file: `camera_pose/Quaternion.lean`, `import RigidTransform`.
- New `lakefile.toml` target: `Quaternion`, `srcDir = "camera_pose"`.
- New differential-evidence directory:
  `battery-tester/otrk_math_cross_check/zrotation_quaternion_check/`
  (`check_zrotation.cpp`, `run.sh`, `README.md`,
  `zrotation_expected_output.txt`).
- `camera_pose/RigidTransform.lean`/`TransformChain.lean` (reviewed
  milestones) were **not** modified — confirmed via `git status --short`.

## Failed-tactic log

1. Anonymous quaternion constructor `⟨0, v 0, v 1, v 2⟩` used inline
   inside a larger expression elaborated against the wrong `QuaternionAlgebra`
   instantiation (`ℍ[ℝ,-1,-1]` instead of the standard `ℍ[ℝ]=ℍ[ℝ,-1,0,-1]`),
   producing `HMul` synthesis failures throughout — classification:
   elaboration-order ambiguity, not a mathematical error. Fix: factored out
   a standalone `pureImag (v : Fin 3 → ℝ) : Quaternion ℝ` definition with
   an explicit return type, so the constructor's target type is pinned
   before it's used inside any larger multiplication expression.
2. `Matrix.dotProduct` — wrong name; classification: guessed a namespaced
   form without checking. Fix: `dotProduct` (no `Matrix.` prefix; it's a
   top-level declaration).
3. `Quaternion.mk_mul_mk` — wrong namespace; the lemma is declared as
   `QuaternionAlgebra.mk_mul_mk` and is `@[simp]`-tagged, so it fires
   automatically under plain `simp` without needing to be named at all —
   classification: unnecessary explicit naming of an already-default simp
   lemma. Fix: dropped the explicit name, used bare `simp`/`simp [...]`.
4. `zRotQuat_conjAction_eq`'s x/y-component cases: `ring` failed after the
   double-angle rewrite, but `ring_nf` closed the same goal fully —
   classification: a `ring`-vs-`ring_nf` completeness quirk, not a
   mathematical error (confirmed by checking the residual goal was
   genuinely closed, not merely simplified, when `ring_nf` was tried as a
   diagnostic substitution). Fix: used `ring_nf` as the closing tactic for
   these two cases.
5. `zRotQuat_conjAction_eq`'s z-component case: naive `ring`/`nlinarith`
   attempts were not tried blindly — the exact algebraic shape (`v2·(s²+c²)
   = v2`) was derived by hand first (see `first-slice-contract.md`'s
   anticipated hard-step note), then closed directly with
   `linear_combination v 2 * hpyth` on the first attempt — no failure
   logged here because the right tactic was identified before attempting,
   consistent with Right Tool Before Manual Proof.
6. `zRotQuat_mul`'s `ext <;> simp [...] <;> ring` failed with the same
   `ring`-vs-`ring_nf` quirk as item 4, on the `imK`-component goal
   (needed `Real.sin_add`'s commuted form). Fix: same substitution,
   `ring_nf`.
7. The `q ≠ -q` witness (`π` angle): the first attempt checked the real
   part (`.re`), which is `cos(π/2) = 0` for this specific angle — making
   `q.re = (-q).re` read as `0 = -0`, uninformative, not a contradiction.
   Classification: a genuine anti-vacuity-check modeling mistake (choosing
   an uninformative witness component for this specific angle), caught
   before trusting the proof, not a Lean syntax error. Fix: switched to
   checking `.imK` (`sin(π/2) = 1` vs. `-1`), which does distinguish `q`
   from `-q` at this angle; documented the reasoning inline in the
   example's comment so a future reader doesn't repeat the mistake.
8. Same witness's final `simp [...] at h2` left `1 = -1` unresolved (simp
   normalized but didn't derive `False` from it). Fix: `norm_num` instead
   of `simp` for that final step.
9. A stylistic linter warning (`Used tac1 <;> tac2 where (tac1; tac2)
   would suffice`, `zRotQuat_mul`'s `ext <;> ...` line) persisted across
   several rewordings (`<;> ring_nf`, `<;> try ring_nf`, explicit `;`
   grouping — the last of which produced a real "no goals to be solved"
   error, since bare `ext` doesn't leave a uniform number of open goals
   across the 4 component branches). **Resolved** (2026-12-26, before
   committing Slice A): replaced bare `ext` with `refine
   QuaternionAlgebra.ext ?_ ?_ ?_ ?_` to name all 4 goals explicitly, then
   `<;> simp [...]` closes 3 of the 4 directly and the remaining `ring`
   call (now outside the `<;>` chain, applying to exactly the one leftover
   goal) closes the last — zero warnings, zero errors. Confirms the root
   cause was exactly the uneven goal count under `<;>`, not a deeper issue.

No algebra tripwire (two-failure/two-rewrite) was triggered in the
LAPS-tracked sense for the *hard* step (item 5, the z-component case, was
solved on the first attempt by planning ahead); items 1-3, 6-8 were
syntax/naming/elaboration issues resolved within one retry each, not
repeated blind algebra attempts.

## Numeric cross-check (differential evidence, not a proof — see README.md)

`battery-tester/otrk_math_cross_check/zrotation_quaternion_check/run.sh`,
compiled against the real `reference/opentrackio/algebra.h`: 6 angle/vector
cases (positive right angle, negative right angle, positive nontrivial,
negative nontrivial, positive near-straight, negative near-straight) plus
1 sign-equivalence case (`q` vs. `-q` at a 7th, independent angle) — **all
7 MATCH** to float precision. Full output recorded in
`zrotation_expected_output.txt`. No discrepancy found.

## Final state

- `lake env lean camera_pose/Quaternion.lean` → exit 0, **zero warnings**
  (item 9's warning resolved before commit), no `sorry`/`admit`/errors.
- `lake build` (whole repo) → `Build completed successfully (8419 jobs)`
  (up from 8417 after `transform-chain-composition`).
- `#print axioms` on all 6 named theorems (`conjAction_sign_invariant`,
  `zRotMatrix_mem`, `zRotQuat_conjAction_eq`, `zRotQuat_mul`,
  `zRotMatrix_mul`, `zRotQuat_conjAction_hom`): `[propext, Classical.choice,
  Quot.sound]` only — standard Mathlib axiom set, checked via the same
  append-then-remove technique as the prior two slices.
- `grep -REn --include="*.lean" --exclude-dir=".lake" "sorry|admit|
  set_option warn\.sorry|^unsafe|^partial" camera_pose/` → no matches.
- `git status --short` confirms `camera_pose/RigidTransform.lean` and
  `camera_pose/TransformChain.lean` were not touched.
