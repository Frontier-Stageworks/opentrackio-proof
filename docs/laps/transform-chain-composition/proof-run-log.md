# Proof Run Log — Transform-Chain Composition

Slug: `transform-chain-composition`. Date: 2026-12-22.

## Setup

- New file: `camera_pose/TransformChain.lean`, `import RigidTransform`.
- New `lakefile.toml` target: `TransformChain`, `srcDir = "camera_pose"`.
- `camera_pose/RigidTransform.lean` (the reviewed OBJ-001/002 milestone,
  commit `6dc0a70`) was **not** modified — confirmed via `git status
  --short` after the final edit.

## Failed-tactic log

1. **`chainApply`'s `nil` case**: `simp [RigidTransform.apply_id]` left
   `RigidTransform.apply 1 v = v` unsolved — classification: syntactic
   mismatch, not a missing fact. `apply_id` is stated as `RigidTransform.
   id.apply v = v`; the goal has `(1:RigidTransform).apply v = v` where `1`
   is the `One` instance's value, definitionally equal to
   `RigidTransform.id` but not syntactically identical, so `simp` wouldn't
   fire the lemma. Fix: `exact RigidTransform.apply_id v` directly —
   `exact` checks up to defeq, so the instance-unfolding gap that blocked
   `simp`'s syntactic matching is not a problem for `exact`.
2. **`chainApply`'s `cons` case**: `rw [RigidTransform.compose_apply, ih]`
   failed, pattern `(RigidTransform.compose ?p2 ?p1).apply ?v` not found —
   classification: same syntactic-vs-definitional gap as #1, for `*`
   instead of `1`. The goal had `(p * l.prod).apply v`, and `*` unfolds to
   `compose` only via the `Mul` instance, not syntactically. Fix: added
   three small bridging lemmas (`mul_def`, `one_def`, `inv_def`, all `:=
   rfl`) right after the `Group` instance, and used `simp only [...,
   RigidTransform.mul_def]` before the `rw` to replace `*` with `compose`
   syntactically first.
3. **`compose_not_comm_witness`**: `congrArg (↑·.rot) h` — malformed term
   syntax (dot-notation combined with a coercion prefix inside an anonymous
   function). Classification: syntax error, not a proof-content issue.
   Fix: replaced with the simpler `by rw [h]` for the coerced-equality
   `have`, which closes the same goal without needing `congrArg` at all.
4. **`rotated_translation_witness`**: a manually-typed `have h0 : ... := by
   rw [htrans]` produced a confusing "Function expected" parse error —
   classification: the manually-restated goal type for `h0` didn't exactly
   match `htrans`'s actual elaborated shape, and re-typing it by hand
   introduced a mismatch. Fix: replaced with `have h0 := congrFun htrans 0`
   (let Lean derive `h0`'s type from `htrans` itself rather than retyping
   it), then `simp [rotZ90] at h0` closed it directly — the extra named
   lemmas (`Matrix.mulVec`, `dotProduct`, `Fin.sum_univ_three`) originally
   listed turned out to be unnecessary (flagged by the unused-simp-argument
   linter) and were removed.

No algebra tripwire triggered; no proof-strategy reversal; each failure was
classified and fixed within one retry.

## Final state

- `lake env lean camera_pose/TransformChain.lean` → exit 0, no warnings.
- `lake build` (whole repo) → `Build completed successfully (8417 jobs)`
  (up from 8415 after the OBJ-001/002 milestone, consistent with this
  slice's one new target).
- `#print axioms` on all 9 new declarations (`compose_id`, `id_compose`,
  `apply_id`, `chainApply`, `chain_split`, `rotX90_mem`,
  `compose_not_comm_witness`, `rotated_translation_witness`,
  `chain_reversal_witness`): `[propext, Classical.choice, Quot.sound]`
  only — standard Mathlib axiom set, checked via the same
  append-then-remove temporary-lines technique as the prior slice.
- `grep -REn --include="*.lean" --exclude-dir=".lake" "sorry|admit|
  set_option warn\.sorry|^unsafe|^partial" camera_pose/` → no matches.
- `git status --short` confirms `camera_pose/RigidTransform.lean` was not
  touched; only `lakefile.toml` (new target), the new
  `camera_pose/TransformChain.lean`, and this slug's new `docs/laps/`
  directory changed.
