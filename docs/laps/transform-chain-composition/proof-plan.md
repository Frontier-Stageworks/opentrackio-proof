# Proof Plan — Transform-Chain Composition

Slug: `transform-chain-composition`. Date: 2026-12-22.

## Setup

1. Create `camera_pose/TransformChain.lean`, `import RigidTransform`
   (bare module name — confirmed the repo's convention for same-`srcDir`
   cross-file imports, e.g. `openlensio_semantics/DeltaSemantics.lean`'s
   `import LensSemantics`).
2. `lakefile.toml`: `[[lean_lib]] name = "TransformChain" srcDir =
   "camera_pose"`, added to `defaultTargets` in the same edit.
3. Narrowest check: `lake env lean camera_pose/TransformChain.lean`.

## Step 1 — Prerequisite identity lemmas

```lean
theorem compose_id (p : RigidTransform) : p.compose RigidTransform.id = p
theorem id_compose (p : RigidTransform) : RigidTransform.id.compose p = p
```
- Opening move: unfold `compose`, `id`; rotation component is
  `mul_one`/`one_mul` on `ProperRotation3`'s `Group` instance; translation
  component reduces to `R.mulVec 0 + p.trans = p.trans` /
  `I.mulVec p.trans + 0 = p.trans` via `Matrix.mulVec_zero`/`Matrix.
  one_mulVec`/`add_zero`/`zero_add`. Close via `RigidTransform.ext`, same
  pattern as OBJ-001's theorems.
- Expected hard step: none — this is exactly why OBJ-001 left them out as
  "optional, skip if not free," and they are indeed free given the existing
  toolkit.

## Step 2 — `Group RigidTransform` instance

```lean
instance : Mul RigidTransform := ⟨RigidTransform.compose⟩
instance : One RigidTransform := ⟨RigidTransform.id⟩
instance : Inv RigidTransform := ⟨RigidTransform.inverted⟩

instance : Group RigidTransform where
  mul_assoc := RigidTransform.compose_assoc
  one_mul := id_compose
  mul_one := compose_id
  inv_mul_cancel := RigidTransform.inverted_compose_self
```
- Exact field names to be confirmed against `Mathlib.Algebra.Group.Defs`'s
  `Group`/`DivInvMonoid`/`Monoid` class at compile time (confirmed present
  pre-gate: `Group.inv_mul_cancel : ∀ a, a⁻¹ * a = 1`,
  `Monoid.one_mul`/`mul_one`, `Semigroup.mul_assoc`) — if Lean reports a
  different required field name or an additional default-needing field
  (e.g. `npow`, `zpow`, `div`), supply Mathlib's stated defaults rather than
  reproving them, per ordinary instance-construction practice.
- Theorem-discovery approach: let Lean's own "missing field" error list
  drive which fields still need definitions, rather than guessing the full
  `Group` structure signature in advance.

## Step 3 — `TransformChain` alias and `chainApply`

```lean
abbrev TransformChain := List RigidTransform

theorem chainApply (l : TransformChain) (v : Fin 3 → ℝ) :
    l.prod.apply v = l.foldr (fun p w => p.apply w) v := by
  induction l with
  | nil => simp [RigidTransform.id, RigidTransform.apply]
  | cons p l ih =>
    simp only [List.prod_cons, List.foldr_cons]
    rw [RigidTransform.compose_apply, ih]
```
- Opening move: structural induction on the list — the natural proof shape
  for any `List.foldr`-shaped claim (per Lean Proof Discipline's guidance
  to use `induction` for recursive-function properties).
- Why it fits: directly bridges the abstract `Group` product to the actual
  geometric point-mapping, the genuine semantic content beyond what
  `List.prod`'s own API supplies for free.
- Expected hard step: the `nil` case needs `RigidTransform.id.apply v = v`
  — likely a one-line unfold (`apply`, `id`, `Matrix.one_mulVec`,
  `add_zero`), not yet proved as a named lemma; add it as a small
  `apply_id` lemma if it recurs, per the Reusable Technique convention,
  rather than inlining the same three-step unfold twice.
- Helper lemmas: `List.prod_cons`, `List.foldr_cons` (both standard),
  `RigidTransform.compose_apply` (OBJ-001, cited not reproved).

## Step 4 — `chain_split`

```lean
theorem chain_split (l1 l2 : TransformChain) :
    (l1 ++ l2).prod = l1.prod * l2.prod :=
  List.prod_append
```
- This is a direct citation, not a new proof — recorded explicitly as such
  so the proof review doesn't mistake a one-line `:=` for a hidden
  automation shortcut; it is genuinely just the Mathlib lemma, renamed for
  this domain's readability.

## Step 5 — Witness theorems (anti-vacuity + mutation tests)

### `compose_not_comm_witness`

- Candidate witnesses: 90°-about-z (`RigidTransform.rotZ90`, already
  defined in `RigidTransform.lean`) composed with a 90°-about-x rotation
  (new, this slice — analogous construction, membership proof following
  the same `fin_cases`/`Fin.sum_univ_three`/`Matrix.det_fin_three` pattern
  already used for `rotZ90_mem`).
- Proof approach: construct both `RigidTransform`s with zero translation
  (isolating the rotation-noncommutativity claim cleanly), compute both
  `compose` results' rotation components concretely, and show they differ
  by exhibiting one matrix entry where they disagree (`ne_of_apply_ne` on a
  specific `(i,j)` index, computed via `simp`/`norm_num` on the explicit
  3×3 products — same toolkit as `rotZ90_mem`'s proof).

### `rotated_translation_witness`

- Candidate witness: `p1 = (rotZ90, 0)`, `p2 = (I, (1,0,0))` (or similar) —
  `p1.compose p2`'s translation component is `rotZ90.mulVec (1,0,0) + 0 =
  (0,1,0)`, whereas the naive unrotated-sum alternative gives `(1,0,0) +
  (0,0,0) = (1,0,0)` (using `p1.trans = 0` here) — these visibly differ.
  Exact numeric values to be finalized once `rotZ90`'s action on `(1,0,0)`
  is computed in Lean (expected `(0,1,0)` given the matrix's explicit
  entries, but confirmed by the proof itself, not asserted here).
- Proof approach: `simp`/`norm_num` evaluation of both sides' explicit
  vector components, then `ne_of_apply_ne` at one differing coordinate.

### `chain_reversal_witness`

- Candidate witness: the 2-element list `[p1, p2]` from
  `compose_not_comm_witness`'s construction — `[p1,p2].prod = p1.compose p2
  ≠ p2.compose p1 = [p2,p1].prod = [p1,p2].reverse.prod`. This reuses
  `compose_not_comm_witness`'s result directly (via `List.prod_cons`/
  `List.prod_singleton` unfolding both 2-element products to the same
  `compose` expressions already shown unequal), not a separate
  from-scratch computation.

## Automation Budget

`simp only` with named lemmas throughout for the structural theorems
(`chainApply`); `simp`/`norm_num` permitted for the witness theorems'
concrete numeric matrix/vector evaluations (bounded, finite computations —
appropriate use per Right Tool Before Manual Proof, not a algebra-explosion
risk given the fixed 3×3/3-vector size). No bare `simp` on the structural
theorems; no `aesop`.

## Reusable Technique (recorded)

**Name**: "Promote a proved compose/id/inverted theorem set to a Mathlib
`Group` instance to get arbitrary-length fold semantics for free."
**Applicability**: any time OBJ-001's pattern (prove compose/inverted/
identity laws for a concrete transform type) is followed by a need for
"arbitrary-length composition" — the second step should default to a
`Group` instance + `List.prod`, not a hand-rolled fold-well-definedness
proof. Directly reusable for OBJ-003's quaternion representation, which
will want the same `Group` instance pattern.

## Lean Check Requirements

`lake env lean camera_pose/TransformChain.lean` after each meaningful
change; `lake build` once believed complete.
