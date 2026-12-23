/-
  RigidTransform.lean

  Core, OpenTrackIO-independent rigid-body transformation algebra.
  See docs/laps/rigid-transform-group-laws/ for the full LAPS capsule.

  Models the affine map A(R,t) : v ↦ R·v + t (OpenTrackIO_Mathematics.tex,
  "Camera Pose" section, L100-121) over ℝ³, with R restricted to proper
  (orientation-preserving) rotations.

  Modeling decision (docs/laps/rigid-transform-group-laws/statement-audit.md):
  the rotation component is typed as `Matrix.specialOrthogonalGroup (Fin 3) ℝ`
  -- Mathlib's existing SO(3) subtype (orthogonal matrices with det = 1) --
  rather than a project-local predicate. This makes illegal (non-rotation)
  values unrepresentable and gives group structure (closure, inverse =
  transpose, associativity, identity) for free from Mathlib's `Group`
  instance, instead of reproving it locally.

  This file deliberately does not use Mathlib's general `Matrix.orthogonalGroup`
  (O(3), which also contains improper, reflection-including orientation-
  reversing matrices with det = -1). A physical rigid body's orientation
  cannot flip handedness through continuous motion, so a camera pose's
  rotation component must be a *proper* rotation. `orthogonalGroup` is
  reserved for a later, separate "coordinate-basis conversion" concept (e.g.
  reconciling a different handedness/up-axis convention from another
  tracking system) and is not introduced in this slice -- see
  docs/laps/camera-pose-orientation/module-topology.md.
-/

import Mathlib.LinearAlgebra.UnitaryGroup
import Mathlib.Data.Matrix.Mul
import Mathlib.Data.Real.Basic
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic

open Matrix

/-- Proper (orientation-preserving) rotations of ℝ³: orthogonal 3×3 real
matrices with determinant 1. Mathlib's `Matrix.specialOrthogonalGroup`. -/
abbrev ProperRotation3 := Matrix.specialOrthogonalGroup (Fin 3) ℝ

/-─────────────────────────────────────────────────────────────────────────
  RigidTransform

  A(R, t) : v ↦ R·v + t  (manuscript L100-103).
─────────────────────────────────────────────────────────────────────────-/

/-- A rigid-body affine transform: rotation (proper, type-carried) plus
translation. Frame-agnostic by design -- see semantic-contract.md. -/
@[ext]
structure RigidTransform where
  rot   : ProperRotation3
  trans : Fin 3 → ℝ

namespace RigidTransform

/-- Apply the transform to a point / vector: `v ↦ R·v + t`. -/
def apply (p : RigidTransform) (v : Fin 3 → ℝ) : Fin 3 → ℝ :=
  (p.rot : Matrix (Fin 3) (Fin 3) ℝ).mulVec v + p.trans

/-- The identity rigid transform. -/
def id : RigidTransform := ⟨1, 0⟩

/-- Composition: `A(R₂,t₂) ∘ A(R₁,t₁) = A(R₂·R₁, R₂·t₁+t₂)` (manuscript
L130-133). `p2.compose p1` means "apply `p1` first, then `p2`" (matches
`algebra.h`'s `pose::compose` convention: `p3 = p2.compose(p1)` applies
`p1` then `p2`). -/
def compose (p2 p1 : RigidTransform) : RigidTransform :=
  ⟨p2.rot * p1.rot,
   (p2.rot : Matrix (Fin 3) (Fin 3) ℝ).mulVec p1.trans + p2.trans⟩

/-- Inversion: `A⁻¹(R,t) = A(Rᵀ, -Rᵀ·t)` (manuscript L121), realized as the
group inverse of `rot` (equal to its transpose on `specialOrthogonalGroup`).
`r` is pinned to type `ProperRotation3` via `let` so that `⁻¹` unambiguously
resolves to the subtype's group inverse, not `Matrix`'s nonsingular-inverse
instance (the two agree mathematically for orthogonal matrices, but are
different Lean `Inv` instances and must not be conflated). -/
noncomputable def inverted (p : RigidTransform) : RigidTransform :=
  let r : ProperRotation3 := p.rot⁻¹
  ⟨r, -((r : Matrix (Fin 3) (Fin 3) ℝ).mulVec p.trans)⟩

/-─────────────────────────────────────────────────────────────────────────
  OBJ-002: closure / handedness preservation.

  Recorded as a coercion identity, not a hypothesis-laden theorem: the
  composed rotation's *type* (ProperRotation3) already proves it is a
  proper rotation. See statement-audit.md for why this is the correct,
  non-degenerate form of this claim.
─────────────────────────────────────────────────────────────────────────-/

theorem compose_rot_coe (p2 p1 : RigidTransform) :
    ((p2.compose p1).rot : Matrix (Fin 3) (Fin 3) ℝ)
      = (p2.rot : Matrix (Fin 3) (Fin 3) ℝ) * (p1.rot : Matrix (Fin 3) (Fin 3) ℝ) :=
  rfl

/-─────────────────────────────────────────────────────────────────────────
  OBJ-001: group laws.
─────────────────────────────────────────────────────────────────────────-/

/-- Composing then applying matches applying in sequence: the defining
correctness property of `compose` (cf. `algebra.h`'s `pose::compose`
doc-comment derivation). -/
theorem compose_apply (p2 p1 : RigidTransform) (v : Fin 3 → ℝ) :
    (p2.compose p1).apply v = p2.apply (p1.apply v) := by
  simp only [apply, compose]
  push_cast
  rw [Matrix.mulVec_add, Matrix.mulVec_mulVec]
  abel

theorem compose_assoc (p3 p2 p1 : RigidTransform) :
    (p3.compose p2).compose p1 = p3.compose (p2.compose p1) := by
  have hrot : ((p3.compose p2).compose p1).rot = (p3.compose (p2.compose p1)).rot := by
    simp only [compose]
    exact mul_assoc p3.rot p2.rot p1.rot
  have htrans :
      ((p3.compose p2).compose p1).trans = (p3.compose (p2.compose p1)).trans := by
    simp only [compose]
    push_cast
    rw [Matrix.mulVec_add, Matrix.mulVec_mulVec]
    abel
  exact RigidTransform.ext hrot htrans

theorem inverted_compose_self (p : RigidTransform) :
    p.inverted.compose p = RigidTransform.id := by
  have hrot : (p.inverted.compose p).rot = (RigidTransform.id).rot := by
    simp only [compose, inverted, id]
    exact inv_mul_cancel p.rot
  have htrans : (p.inverted.compose p).trans = (RigidTransform.id).trans := by
    simp only [compose, inverted, id]
    abel
  exact RigidTransform.ext hrot htrans

theorem compose_inverted_self (p : RigidTransform) :
    p.compose p.inverted = RigidTransform.id := by
  have hrot : (p.compose p.inverted).rot = (RigidTransform.id).rot := by
    simp only [compose, inverted, id]
    exact mul_inv_cancel p.rot
  have hrotval : (p.rot : Matrix (Fin 3) (Fin 3) ℝ) * ((p.rot⁻¹ : ProperRotation3) : Matrix (Fin 3) (Fin 3) ℝ) = 1 := by
    exact congrArg (Subtype.val) (mul_inv_cancel p.rot)
  have htrans : (p.compose p.inverted).trans = (RigidTransform.id).trans := by
    simp only [compose, inverted, id]
    rw [← Matrix.mulVec_neg, Matrix.mulVec_mulVec, hrotval, Matrix.one_mulVec]
    abel
  exact RigidTransform.ext hrot htrans

/-─────────────────────────────────────────────────────────────────────────
  Anti-vacuity witness: a genuine, nonzero-angle rotation together with a
  nonzero translation -- confirms RigidTransform/ProperRotation3 is not an
  accidental singleton forced to the identity.
─────────────────────────────────────────────────────────────────────────-/

noncomputable def rotZ90 : Matrix (Fin 3) (Fin 3) ℝ := !![0, -1, 0; 1, 0, 0; 0, 0, 1]

theorem rotZ90_mem : rotZ90 ∈ Matrix.specialOrthogonalGroup (Fin 3) ℝ := by
  rw [Matrix.mem_specialOrthogonalGroup_iff, Matrix.mem_orthogonalGroup_iff]
  constructor
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [rotZ90, Matrix.mul_apply, Fin.sum_univ_three]
  · simp [rotZ90, Matrix.det_fin_three]

noncomputable def witnessTransform : RigidTransform :=
  ⟨⟨rotZ90, rotZ90_mem⟩, ![1, 2, 3]⟩

example : witnessTransform.rot ≠ (1 : ProperRotation3) := by
  intro h
  have : rotZ90 = (1 : Matrix (Fin 3) (Fin 3) ℝ) := congrArg Subtype.val h
  have h01 : rotZ90 0 1 = (1 : Matrix (Fin 3) (Fin 3) ℝ) 0 1 := by rw [this]
  simp [rotZ90] at h01

example : witnessTransform.trans ≠ (0 : Fin 3 → ℝ) := by
  intro h
  have h0 : witnessTransform.trans 0 = (0 : Fin 3 → ℝ) 0 := by rw [h]
  simp [witnessTransform] at h0

end RigidTransform
