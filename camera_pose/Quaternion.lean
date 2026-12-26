/-
  Quaternion.lean

  Quaternion <-> rotation-matrix correspondence (OBJ-003, Slice A:
  single-axis / z-rotation instance only). See
  docs/laps/quaternion-rotation-equivalence/ for the full LAPS capsule,
  work queue, and first-slice contract.

  Scope (statement-audit.md): targets a rotation-preserving homomorphism
  plus general sign-equivalence -- not the literal double-cover quotient
  isomorphism, not injectivity-up-to-sign, not surjectivity. This file
  proves the correspondence/homomorphism claims concretely for the
  single-parameter family of z-axis rotations (Algorithm Validation Ladder
  Stage 1), plus the fully general sign-equivalence lemma (cheap, not
  axis-restricted).

  Does not modify camera_pose/RigidTransform.lean or
  camera_pose/TransformChain.lean (both reused, not edited).
-/

import RigidTransform
import Mathlib.Algebra.Quaternion
import Mathlib.Analysis.Quaternion

open Quaternion Matrix

/-─────────────────────────────────────────────────────────────────────────
  UnitQuaternion: the double-cover representation of a proper rotation.
  Closure under *, ⁻¹, and - via NormedDivisionRing's norm lemmas -- not
  a Mathlib-provided group type (confirmed absent during orientation).
─────────────────────────────────────────────────────────────────────────-/

abbrev UnitQuaternion := {q : Quaternion ℝ // ‖q‖ = 1}

theorem unitQuaternion_mul_mem {q1 q2 : Quaternion ℝ} (h1 : ‖q1‖ = 1) (h2 : ‖q2‖ = 1) :
    ‖q1 * q2‖ = 1 := by
  rw [norm_mul, h1, h2, one_mul]

theorem unitQuaternion_inv_mem {q : Quaternion ℝ} (h : ‖q‖ = 1) : ‖q⁻¹‖ = 1 := by
  rw [norm_inv, h, inv_one]

theorem unitQuaternion_neg_mem {q : Quaternion ℝ} (h : ‖q‖ = 1) : ‖-q‖ = 1 := by
  rw [norm_neg, h]

noncomputable instance : Mul UnitQuaternion :=
  ⟨fun q1 q2 => ⟨q1.1 * q2.1, unitQuaternion_mul_mem q1.2 q2.2⟩⟩

instance : One UnitQuaternion := ⟨⟨1, norm_one⟩⟩

noncomputable instance : Inv UnitQuaternion :=
  ⟨fun q => ⟨q.1⁻¹, unitQuaternion_inv_mem q.2⟩⟩

noncomputable instance : Neg UnitQuaternion :=
  ⟨fun q => ⟨-q.1, unitQuaternion_neg_mem q.2⟩⟩

/-─────────────────────────────────────────────────────────────────────────
  conjAction: the manuscript's rotation-action formula, v ↦ Im(q·ṽ·q̄)
  (L234). Pure math only -- no claim about SO(3) membership or
  composition is baked into this definition; those are theorems below.
─────────────────────────────────────────────────────────────────────────-/

/-- Embed a 3-vector as a pure-imaginary quaternion, `ṽ` in the
manuscript's notation. -/
def pureImag (v : Fin 3 → ℝ) : Quaternion ℝ := ⟨0, v 0, v 1, v 2⟩

noncomputable def conjAction (q : UnitQuaternion) (v : Fin 3 → ℝ) : Fin 3 → ℝ :=
  let p : Quaternion ℝ := q.1 * pureImag v * star q.1
  ![p.imI, p.imJ, p.imK]

/-─────────────────────────────────────────────────────────────────────────
  Sign equivalence (§3) -- GENERAL, not restricted to any axis or family.
  The double-cover fact: q and -q act identically.
─────────────────────────────────────────────────────────────────────────-/

theorem conjAction_sign_invariant (q : UnitQuaternion) (v : Fin 3 → ℝ) :
    conjAction (-q) v = conjAction q v := by
  have hneg : (-q).1 = -q.1 := rfl
  have heq : (-q.1) * pureImag v * star (-q.1) = q.1 * pureImag v * star q.1 := by
    rw [star_neg]
    noncomm_ring
  simp only [conjAction, hneg, heq]

/-─────────────────────────────────────────────────────────────────────────
  Single-axis (z-rotation) instance: Stage 1 of the Algorithm Validation
  Ladder. c = cos(θ/2), s = sin(θ/2).
─────────────────────────────────────────────────────────────────────────-/

noncomputable def zRotMatrix (θ : ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  !![Real.cos θ, -Real.sin θ, 0; Real.sin θ, Real.cos θ, 0; 0, 0, 1]

theorem zRotMatrix_mem (θ : ℝ) :
    zRotMatrix θ ∈ Matrix.specialOrthogonalGroup (Fin 3) ℝ := by
  rw [Matrix.mem_specialOrthogonalGroup_iff, Matrix.mem_orthogonalGroup_iff]
  refine ⟨?_, ?_⟩
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [zRotMatrix, Matrix.mul_apply, Fin.sum_univ_three] <;>
      nlinarith [Real.sin_sq_add_cos_sq θ]
  · simp [zRotMatrix, Matrix.det_fin_three]
    nlinarith [Real.sin_sq_add_cos_sq θ]

noncomputable def zRotQuat (θ : ℝ) : UnitQuaternion :=
  ⟨⟨Real.cos (θ / 2), 0, 0, Real.sin (θ / 2)⟩, by
    have hns : Quaternion.normSq (⟨Real.cos (θ / 2), 0, 0, Real.sin (θ / 2)⟩ : Quaternion ℝ) = 1 := by
      rw [Quaternion.normSq_def']
      simp [Real.cos_sq_add_sin_sq]
    rw [norm_eq_sqrt_real_inner, Quaternion.inner_self, hns, Real.sqrt_one]⟩

/-- §1: the z-rotation quaternion's conjugation action matches the
z-rotation matrix. -/
theorem zRotQuat_conjAction_eq (θ : ℝ) (v : Fin 3 → ℝ) :
    conjAction (zRotQuat θ) v = (zRotMatrix θ).mulVec v := by
  have hθ : θ = 2 * (θ / 2) := by ring
  have hpyth : Real.sin (θ / 2) ^ 2 + Real.cos (θ / 2) ^ 2 = 1 := Real.sin_sq_add_cos_sq _
  funext i
  simp only [conjAction, zRotQuat, zRotMatrix, pureImag, Matrix.mulVec, dotProduct,
    Fin.sum_univ_three]
  fin_cases i
  · simp; rw [hθ, Real.cos_two_mul', Real.sin_two_mul]; ring_nf
  · simp; rw [hθ, Real.cos_two_mul', Real.sin_two_mul]; ring_nf
  · simp; linear_combination v 2 * hpyth

/-- §2 instance: composing two z-rotation quaternions corresponds to
composing their matrices (angle addition on both sides). -/
theorem zRotQuat_mul (θ1 θ2 : ℝ) :
    (zRotQuat θ1 : UnitQuaternion) * zRotQuat θ2 = zRotQuat (θ1 + θ2) := by
  apply Subtype.ext
  show (zRotQuat θ1).1 * (zRotQuat θ2).1 = (zRotQuat (θ1 + θ2)).1
  simp only [zRotQuat]
  have hadd : (θ1 + θ2) / 2 = θ1 / 2 + θ2 / 2 := by ring
  refine QuaternionAlgebra.ext ?_ ?_ ?_ ?_ <;> simp [hadd, Real.cos_add, Real.sin_add]
  ring

theorem zRotMatrix_mul (θ1 θ2 : ℝ) :
    zRotMatrix θ1 * zRotMatrix θ2 = zRotMatrix (θ1 + θ2) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [zRotMatrix, Matrix.mul_apply, Fin.sum_univ_three, Real.cos_add, Real.sin_add] <;>
    ring

/-- The composition-preservation instance for this family: composing the
quaternions' actions matches composing the quaternions. -/
theorem zRotQuat_conjAction_hom (θ1 θ2 : ℝ) (v : Fin 3 → ℝ) :
    conjAction (zRotQuat θ1 * zRotQuat θ2) v
      = conjAction (zRotQuat θ1) (conjAction (zRotQuat θ2) v) := by
  rw [zRotQuat_mul, zRotQuat_conjAction_eq, zRotQuat_conjAction_eq, zRotQuat_conjAction_eq,
    ← zRotMatrix_mul, Matrix.mulVec_mulVec]

/-─────────────────────────────────────────────────────────────────────────
  Anti-vacuity witnesses: nonzero angle, nonzero vector, and a genuine
  sign-flip instance (q vs -q with q ≠ -q).
─────────────────────────────────────────────────────────────────────────-/

example : conjAction (zRotQuat (Real.pi / 2)) ![1, 0, 0] ≠ (![1, 0, 0] : Fin 3 → ℝ) := by
  rw [zRotQuat_conjAction_eq]
  intro h
  have h1 := congrFun h 1
  simp [zRotMatrix, Matrix.mulVec, dotProduct, Fin.sum_univ_three, Real.cos_pi_div_two,
    Real.sin_pi_div_two] at h1

example : zRotQuat Real.pi ≠ (-(zRotQuat Real.pi) : UnitQuaternion) := by
  -- Re(zRotQuat π) = cos(π/2) = 0, so checking the real part alone would be
  -- uninformative here -- imK = sin(π/2) = 1 vs -1 is the component that
  -- actually distinguishes q from -q for this particular angle.
  intro h
  have h1 : (zRotQuat Real.pi).1 = -(zRotQuat Real.pi).1 := congrArg Subtype.val h
  have h2 : (zRotQuat Real.pi).1.imK = -(zRotQuat Real.pi).1.imK :=
    congrArg (fun x : Quaternion ℝ => x.imK) h1
  norm_num [zRotQuat, Real.sin_pi_div_two] at h2
