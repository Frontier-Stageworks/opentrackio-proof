/-
  TransformChain.lean

  Arbitrary-length rigid-transform chain composition (OBJ-005), absorbing
  "tracker-to-camera mounting offset" (AMB-CP-06). See
  docs/laps/transform-chain-composition/ for the full LAPS capsule.

  Design (statement-audit.md): `RigidTransform` (from RigidTransform.lean,
  reviewed and left unmodified -- commit 6dc0a70) already satisfies every
  `Group` axiom under `compose`/`id`/`inverted`. Packaging this as a genuine
  Mathlib `Group` instance makes "arbitrary-length chain" literally
  `List.prod`: well-definedness/regrouping at any length (`chain_split`)
  then comes directly from `List.prod_append`, not a hand-rolled induction.
  This is deliberately `List.prod` (order-preserving), never `Multiset.prod`
  (which would silently assume commutativity -- wrong for this domain:
  rotations in general do not commute, and chain order is physically
  meaningful).

  Ordering convention (verified against the manuscript and main.cpp in
  statement-audit.md, not assumed): `List.prod [p1,...,pn]` has `p1` as the
  outermost/world-anchored transform (applied last) and `pn` as the
  innermost/camera-local transform (applied first) -- a tracker-to-camera
  mounting offset is simply the last element of the list.
-/

import RigidTransform

open Matrix

namespace RigidTransform

/-─────────────────────────────────────────────────────────────────────────
  Step 1: the two identity laws OBJ-001 left out as "free if needed" --
  needed now as Group instance fields.
─────────────────────────────────────────────────────────────────────────-/

theorem compose_id (p : RigidTransform) : p.compose RigidTransform.id = p := by
  have hrot : (p.compose RigidTransform.id).rot = p.rot := by
    simp only [compose, id]
    exact mul_one p.rot
  have htrans : (p.compose RigidTransform.id).trans = p.trans := by
    simp only [compose, id]
    simp
  exact RigidTransform.ext hrot htrans

theorem id_compose (p : RigidTransform) : RigidTransform.id.compose p = p := by
  have hrot : (RigidTransform.id.compose p).rot = p.rot := by
    simp only [compose, id]
    exact one_mul p.rot
  have htrans : (RigidTransform.id.compose p).trans = p.trans := by
    simp only [compose, id]
    simp
  exact RigidTransform.ext hrot htrans

/-- `apply` under the identity transform is the identity function. -/
theorem apply_id (v : Fin 3 → ℝ) : RigidTransform.id.apply v = v := by
  simp [apply, id]

end RigidTransform

/-─────────────────────────────────────────────────────────────────────────
  Step 2: Group instance.
─────────────────────────────────────────────────────────────────────────-/

noncomputable instance : Mul RigidTransform := ⟨RigidTransform.compose⟩
instance : One RigidTransform := ⟨RigidTransform.id⟩
noncomputable instance : Inv RigidTransform := ⟨RigidTransform.inverted⟩

noncomputable instance : Group RigidTransform where
  mul_assoc := RigidTransform.compose_assoc
  one_mul := RigidTransform.id_compose
  mul_one := RigidTransform.compose_id
  inv_mul_cancel := RigidTransform.inverted_compose_self

/-- Bridges from `Group` notation back to the concrete definitions, for use
wherever a proof needs to unfold `*`/`1`/`⁻¹` past the typeclass layer. -/
theorem RigidTransform.mul_def (p q : RigidTransform) : p * q = p.compose q := rfl
theorem RigidTransform.one_def : (1 : RigidTransform) = RigidTransform.id := rfl
theorem RigidTransform.inv_def (p : RigidTransform) : p⁻¹ = p.inverted := rfl

/-─────────────────────────────────────────────────────────────────────────
  Step 3: arbitrary-length chains.
─────────────────────────────────────────────────────────────────────────-/

/-- An ordered chain of rigid transforms (manuscript L188-203). First
element = outermost/world-anchored, applied last; last element =
innermost/camera-local (e.g. a tracker-to-camera mounting offset), applied
first -- see statement-audit.md. -/
abbrev TransformChain := List RigidTransform

/-- The composed chain, applied to a point, equals sequentially applying
each individual transform in the manuscript's stated order: the last list
element first, the first list element last. This is the semantic bridge
from the abstract group product to the actual geometric point mapping. -/
theorem chainApply (l : TransformChain) (v : Fin 3 → ℝ) :
    l.prod.apply v = l.foldr (fun p w => p.apply w) v := by
  induction l with
  | nil => exact RigidTransform.apply_id v
  | cons p l ih =>
    simp only [List.prod_cons, List.foldr_cons, RigidTransform.mul_def]
    rw [RigidTransform.compose_apply, ih]

/-- Splitting or regrouping a chain anywhere does not change the composed
result, for chains of any length -- cited directly from Mathlib's
`List.prod_append`, not reproved. This is the "well-definedness at
arbitrary length" claim: it also directly justifies prepending or
appending a tracker-to-camera mounting offset (AMB-CP-06) without any
separate theorem. -/
theorem chain_split (l1 l2 : TransformChain) :
    (l1 ++ l2).prod = l1.prod * l2.prod :=
  List.prod_append

/-─────────────────────────────────────────────────────────────────────────
  Step 4: order-sensitivity witnesses (anti-vacuity + mutation tests).

  rotX90 mirrors RigidTransform.rotZ90's construction (90°-about-x instead
  of 90°-about-z), giving a second, independent proper-rotation witness
  for the noncommutativity/order-sensitivity claims below.
─────────────────────────────────────────────────────────────────────────-/

namespace RigidTransform

noncomputable def rotX90 : Matrix (Fin 3) (Fin 3) ℝ := !![1, 0, 0; 0, 0, -1; 0, 1, 0]

theorem rotX90_mem : rotX90 ∈ Matrix.specialOrthogonalGroup (Fin 3) ℝ := by
  rw [Matrix.mem_specialOrthogonalGroup_iff, Matrix.mem_orthogonalGroup_iff]
  constructor
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [rotX90, Matrix.mul_apply, Fin.sum_univ_three]
  · simp [rotX90, Matrix.det_fin_three]

noncomputable def pZ : RigidTransform := ⟨⟨rotZ90, rotZ90_mem⟩, 0⟩
noncomputable def pX : RigidTransform := ⟨⟨rotX90, rotX90_mem⟩, 0⟩

/-- Rotations do not commute in general: composing a 90°-about-z rotation
with a 90°-about-x rotation depends on order. Mutation test: distinguishes
correct composition order from a swapped-order alternative. -/
theorem compose_not_comm_witness : pZ.compose pX ≠ pX.compose pZ := by
  intro h
  have hrot : ((pZ.compose pX).rot : Matrix (Fin 3) (Fin 3) ℝ)
      = ((pX.compose pZ).rot : Matrix (Fin 3) (Fin 3) ℝ) := by rw [h]
  simp only [compose_rot_coe, pZ, pX] at hrot
  have h02 : ((rotZ90 * rotX90) : Matrix (Fin 3) (Fin 3) ℝ) 0 2
      = ((rotX90 * rotZ90) : Matrix (Fin 3) (Fin 3) ℝ) 0 2 := by rw [hrot]
  simp [rotZ90, rotX90, Matrix.mul_apply, Fin.sum_univ_three] at h02

/-- Composing a rotation with a translation rotates the translation through
the rotation's frame (`R·t2 + t1`) -- it does not merely sum the raw
translations. Mutation test: distinguishes the correct `compose` from a
plausible-but-wrong "unrotated sum" variant. -/
theorem rotated_translation_witness :
    pZ.compose ⟨1, ![1, 0, 0]⟩ ≠
      (⟨(pZ.compose ⟨1, ![1, 0, 0]⟩).rot, pZ.trans + (![1, 0, 0] : Fin 3 → ℝ)⟩ :
        RigidTransform) := by
  intro h
  have htrans : (pZ.compose (⟨1, ![1, 0, 0]⟩ : RigidTransform)).trans
      = pZ.trans + (![1, 0, 0] : Fin 3 → ℝ) := congrArg trans h
  simp only [compose, pZ] at htrans
  have h0 := congrFun htrans 0
  simp [rotZ90] at h0

/-- Reversing a chain's element order changes the composed result whenever
the elements don't commute. Mutation test: distinguishes correct
accumulation order from a reversed-chain alternative. Reuses
`compose_not_comm_witness`'s witnesses directly. -/
theorem chain_reversal_witness :
    ([pZ, pX] : TransformChain).prod ≠ ([pZ, pX] : TransformChain).reverse.prod := by
  simp only [List.reverse_cons, List.reverse_nil, List.nil_append, List.singleton_append,
    List.prod_cons, List.prod_nil, mul_one]
  exact compose_not_comm_witness

end RigidTransform
