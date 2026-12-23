# Proof Plan — Rigid-Transform Group Laws

Slug: `rigid-transform-group-laws`. Date: 2026-12-22.

## File and Build Setup (precedes all tactic work)

1. Create `camera_pose/RigidTransform.lean` with the definitions from
   `proof-capsule.md`'s Formal Statement section.
2. Add to `lakefile.toml`: `[[lean_lib]] name = "RigidTransform" srcDir =
   "camera_pose"`, and add `"RigidTransform"` to `defaultTargets` in the
   same edit (per the file's own header warning about silently-excluded
   targets).
3. Narrowest check: `lake env lean camera_pose/RigidTransform.lean`.

## Theorem 1 — `compose_rot_coe` (OBJ-002 witness)

- Goal shape: equality of coerced matrices.
- Opening move: `rfl` or `simp [RigidTransform.compose]` — the definition
  of `compose`'s rotation field literally is `p2.rot * p1.rot` coerced; this
  should be definitional or a one-line `simp`/`Submonoid.coe_mul`-style
  unfold.
- Why it fits: this is the recorded, honest form of OBJ-002 — closure is a
  fact about the type, exposed as a coercion identity, not re-derived.
- Expected hard step: none — flagged explicitly as near-trivial, consistent
  with `statement-audit.md`'s note not to oversell it.
- Automation budget: `rfl`, or `simp` with at most the `Submonoid`
  coercion lemma if `rfl` doesn't close it directly.

## Theorem 2 — `compose_apply`

- Goal shape: equality of two `Fin 3 → ℝ` values (function application).
- Opening move: unfold `apply` and `compose` on both sides via `simp only
  [RigidTransform.apply, RigidTransform.compose]`, then close the resulting
  matrix/vector identity.
- Why it fits: this is literally restating `algebra.h`'s own doc-commented
  derivation of `pose::compose` (`w = rotate(r2, rotate(r1,v)+t1) + t2 =
  rotate(r2*r1, v) + rotate(r2,t1) + t2`) in the matrix representation — the
  manuscript and the code agree this is the defining correctness property,
  not an afterthought.
- Expected hard step: `(R₂·R₁).mulVec v = R₂.mulVec (R₁.mulVec v)` —
  `Matrix.mulVec_mulVec` (confirmed present, `Mathlib/Data/Matrix/Mul.lean:861`)
  gives this directly (checking argument order against the file once writing
  the proof — `mulVec_mulVec` takes `(v) (M) (N)` per the grep; may need
  `.symm` or an argument reorder), plus `Matrix.mulVec_add` for distributing
  over the translation sum.
- Helper lemmas: `Matrix.mulVec_mulVec`, `Matrix.mulVec_add`,
  `add_assoc`/`add_comm` if needed for final rearrangement.
- Automation budget: `simp only [...]` with the definitions above, then one
  `ring`/`abel`-style closing step for vector-addition rearrangement if
  `simp` doesn't fully close it; if a second rewrite is needed beyond the
  two listed lemmas, treat as the two-rewrite tripwire and stop to recheck
  rather than guessing a third.

## Theorem 3 — `compose_assoc`

- Goal shape: equality of two `RigidTransform` values — split via the
  structure's `ext`-style equality into a rotation-component equality
  (free: `mul_assoc` in the `Group (specialOrthogonalGroup ...)` instance)
  and a translation-component equality.
- Opening move: `ext` (or direct `RigidTransform.mk.injEq` unfold) to split
  into the two component goals; rotation component closed by `mul_assoc`;
  translation component unfolds `compose` on both sides and reduces to the
  same `mulVec_mulVec`/`mulVec_add` toolkit as Theorem 2, applied twice.
- Why it fits: associativity of the affine-group composition decomposes
  exactly along the rotation/translation split the manuscript itself uses
  (L130-133 states the composed rotation and composed translation as
  separate formulas).
- Expected hard step: the translation-component identity is the most
  algebraically dense goal in this slice — budget for an `algebra-plan.md`
  only if the two-rewrite/two-failure tripwires actually trigger; not
  pre-emptively created, per LAPS's "do not create artifacts speculatively"
  discipline.
- Theorem-discovery approach: `exact?`/`simp?` on the translation-component
  subgoal once it is stated explicitly, rather than guessing further lemma
  names beyond the two identified above.

## Theorem 4 & 5 — `inverted_compose_self`, `compose_inverted_self`

- Goal shape: equality to `RigidTransform.id`.
- Opening move: same `ext`-style split. Rotation component:
  `inv_mul_cancel`/`mul_inv_cancel` (standard `Group` lemmas, free from the
  `specialOrthogonalGroup` instance). Translation component: for
  `inverted_compose_self`, reduces to `x + (-x) = 0` — free
  (`add_neg_cancel`); for `compose_inverted_self`, reduces to needing
  `R.mulVec (R⁻¹.mulVec t) = t`, which needs `R * R⁻¹ = 1` (group lemma)
  composed with `Matrix.mulVec_mulVec` and `Matrix.one_mulVec`.
- Why it fits: directly restates the manuscript's own two-sided-inverse
  claim (L121's inversion formula is asserted to be *the* inverse, not
  merely *an* inverse candidate).
- Expected hard step: `compose_inverted_self`'s translation component is the
  second-most algebraically dense goal in this slice, same toolkit as
  Theorem 3.
- Helper lemmas: `inv_mul_cancel`/`mul_inv_cancel`, `Matrix.one_mulVec`,
  `Matrix.mulVec_mulVec`, `neg_add_cancel`/`add_neg_cancel`.

## Anti-Vacuity Witness (concrete, part of the Lean file, not just prose)

A separate `example`/named `theorem` showing a nonzero-angle rotation is a
genuine member of `ProperRotation3` — e.g. the 90°-about-z matrix
`!![0,-1,0; 1,0,0; 0,0,1]` — via `Matrix.mem_specialOrthogonalGroup_iff`
unfolding to `orthogonal ∧ det = 1`, checked by `simp [Matrix.mul_apply,
Fin.sum_univ_three, Matrix.det_fin_three]` plus `norm_num` (exact tactic
combination to be found by trial during Stop 3, not guessed in advance
beyond this starting point) — paired with a nonzero translation to witness
`RigidTransform` is not a degenerate singleton.

## Reusable Technique (recorded per LAPS's Reusable Technique Documentation)

**Name**: "Lift group laws through a Mathlib `Submonoid`/`Group` subtype."
**Applicability**: whenever a project-local structure wraps a Mathlib
subtype that already carries a `Group` (or `Monoid`) instance (e.g.
`specialOrthogonalGroup`, `unitaryGroup`, `specialUnitaryGroup`,
`unitsGroup`-style wrappers) — the wrapping structure's own group-like
theorems (associativity, inverse laws) on the wrapped component should be
proved by invoking the subtype's existing instance (`mul_assoc`,
`inv_mul_cancel`, etc.) rather than re-deriving them from the subtype's
defining predicate. **Lean approach**: unfold the project-local operation
just far enough to expose the wrapped-type operation (`*`, `⁻¹`, `1`)
syntactically, then close with the standard `Group`/`Monoid` lemma. Likely
to recur at OBJ-003 (quaternion norm-1 subtype, if a similar wrapping is
chosen) and OBJ-005 (chain composition, which composes `RigidTransform`
values and will want this slice's own theorems as its base case).

## Automation Budget (overall)

`simp only` with explicitly-named definitions and lemmas throughout; no
bare `simp`, no `aesop` as a first resort (per Right Tool Before Manual
Proof — this is a deliberately small, well-understood algebra domain, not
one that needs saturation search). `ring`/`abel`/`module` permitted for pure
vector-addition rearrangement steps only, not for anything involving
`mulVec` (which is not a commutative-ring operation in the relevant sense —
`ring` will not know how to handle it; that part is handled by the named
`Matrix.mulVec_*` lemmas instead).

## Lean Check Requirements

`lake env lean camera_pose/RigidTransform.lean` after each meaningful
change; `lake build` only once this file is believed complete, to confirm
the new `defaultTargets` entry doesn't break anything else (read-only check
— no existing file is touched).
