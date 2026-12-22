/-
  OverscanAsymmetry.lean

  Standalone investigation artifact -- NOT part of the audited proof suite
  under openlensio_semantics/. See docs/laps/overscan-asymmetry/ for the
  full capsule, and docs/overscan-asymmetry-investigation.md for why this
  exists: a focused investigation of docs/specification-questions.md's
  SQ-OL-02 ("Overscan asymmetry", status deferred -- unchanged by this file).

  Context: the OpenLensIO spec (docs/OpenLensIO_v1-0-1.pdf, section 3.1)
  writes the FOV-characterisation overscan equation, Eq (15), as:

    eps'_{Omega'} = (1/Omega') * U(eps_d - DC - DP)

  using the UNPRIMED eps_d and an explicit DP subtraction -- the same
  argument shape as Eq (8) (the projection-matrix overscan equation), even
  though the rest of section 3 (Eq 9, 10, 11) consistently uses the PRIMED
  eps'_d and never subtracts DP directly (DP is absorbed via Eq 13's
  eps_d = eps'_d + DP). This file proves that Eq (15) as literally printed
  is NOT actually inconsistent with Eq (10)'s own convention -- it computes
  the identical bracketed quantity, given Eq (13)'s relation (Theorem 1) --
  and separately exhibits a concrete witness showing that a plausible
  misreading of Appendix A.1's overscan-computation recipe (reusing the
  real sensor rectangle's bounds directly as bounds on eps'_d, instead of
  shifting by DP) can genuinely fail to bound the required region
  (Theorem 2).
-/

import FovModel

/-─────────────────────────────────────────────────────────────────────────────
  scaleSensorPoint

  Scalar multiplication of a SensorPoint by a real. Used to model the
  "divide by the overscan factor" step common to Eq (7), (8), (14), (15).
─────────────────────────────────────────────────────────────────────────────-/

def scaleSensorPoint (s : ℝ) (q : SensorPoint) : SensorPoint :=
  ⟨s * q.x, s * q.y⟩

/-─────────────────────────────────────────────────────────────────────────────
  fovOverscanCoord_literal -- Eq (15), AS LITERALLY PRINTED

  eps'_{Omega'} = (1/Omega') * U(eps_d - DC - DP)

  Uses the unprimed eps_d and subtracts both DC and DP explicitly, exactly
  as the spec prints it -- the same argument-construction pattern as Eq (8).
─────────────────────────────────────────────────────────────────────────────-/

noncomputable def fovOverscanCoord_literal
    (k : RadialCoefficients) (p : TangentialCoefficients)
    (Ω' : ℝ) (ε_d ΔC ΔP : SensorPoint)
    (h : denominatorNonzero k (sensorRadius (subSensorPoints (subSensorPoints ε_d ΔC) ΔP))) :
    SensorPoint :=
  scaleSensorPoint (1 / Ω') (undistortPoint k p (subSensorPoints (subSensorPoints ε_d ΔC) ΔP) h)

/-─────────────────────────────────────────────────────────────────────────────
  fovOverscanCoord_selfConsistent -- Eq (15) in Eq (10)'s OWN convention

  eps'_{Omega'} = (1/Omega') * U(eps'_d - DC)

  What Eq (15) would look like if it used the FOV section's own
  established primed-coordinate, no-DP convention (matching Eq 10)
  instead of reusing Eq (8)'s unprimed form.
─────────────────────────────────────────────────────────────────────────────-/

noncomputable def fovOverscanCoord_selfConsistent
    (k : RadialCoefficients) (p : TangentialCoefficients)
    (Ω' : ℝ) (ε'_d ΔC : SensorPoint)
    (h : denominatorNonzero k (sensorRadius (subSensorPoints ε'_d ΔC))) :
    SensorPoint :=
  scaleSensorPoint (1 / Ω') (undistortPoint k p (subSensorPoints ε'_d ΔC) h)

/-─────────────────────────────────────────────────────────────────────────────
  undistortPoint_congr'

  Local restatement of FovModel.lean's private undistortPoint_congr --
  that helper is `private` to its own file and cannot be imported, so this
  trivial 3-line congruence fact is reproduced here rather than modifying
  FovModel.lean. Not independent mathematical content: SensorPoint equality
  plus Lean 4 proof irrelevance for the Prop-valued domain argument.
─────────────────────────────────────────────────────────────────────────────-/

private lemma undistortPoint_congr'
    (k : RadialCoefficients) (p : TangentialCoefficients)
    {ε₁ ε₂ : SensorPoint} (hε : ε₁ = ε₂)
    (h₁ : denominatorNonzero k (sensorRadius ε₁))
    (h₂ : denominatorNonzero k (sensorRadius ε₂)) :
    undistortPoint k p ε₁ h₁ = undistortPoint k p ε₂ h₂ := by
  subst hε; rfl

/-─────────────────────────────────────────────────────────────────────────────
  fov_overscan_literal_matches_self_consistent

  The apparent Eq(15)/Eq(10) notational asymmetry is NOT a mathematical
  inconsistency: Eq (15) evaluated at the unprimed eps_d = eps'_d + DP
  (Eq 13) equals Eq (15) written in Eq (10)'s own primed convention at
  eps'_d, for the SAME overscan scalar Omega' on both sides.

  Proof mirrors FovModel.lean's fov_undistort_eq exactly, minus the final
  "+DC+DP" / "+DC" add-back step (neither overscan equation has one) and
  with an outer scaleSensorPoint wrapper that is identical on both sides
  (same Omega'), so it transports through the congruence step for free.
─────────────────────────────────────────────────────────────────────────────-/

theorem fov_overscan_literal_matches_self_consistent
    (k : RadialCoefficients) (p : TangentialCoefficients)
    (Ω' : ℝ) (ε'_d ΔC ΔP : SensorPoint)
    (h  : denominatorNonzero k (sensorRadius (subSensorPoints ε'_d ΔC)))
    (h' : denominatorNonzero k (sensorRadius (subSensorPoints (subSensorPoints (addSensorPoints ε'_d ΔP) ΔC) ΔP))) :
    fovOverscanCoord_literal k p Ω' (addSensorPoints ε'_d ΔP) ΔC ΔP h' =
    fovOverscanCoord_selfConsistent k p Ω' ε'_d ΔC h := by
  simp only [fovOverscanCoord_literal, fovOverscanCoord_selfConsistent]
  congr 1
  exact undistortPoint_congr' k p (distortion_center_translation_commutes ε'_d ΔP ΔC) h' h

/-─────────────────────────────────────────────────────────────────────────────
  naive_domain_undercovers_witness

  Concrete, fully rational counterexample (see docs/overscan-asymmetry-
  investigation.md finding (c)): a genuine point in the CORRECTLY
  DP-shifted overscan-sampling domain (b, a corner of [-3,1]x[-1,1] = the
  real sensor rectangle [-2,2]x[-1,1] shifted by -DP, DP=(1,0)) produces a
  LARGER-magnitude undistorted x-coordinate than every corner of the
  NAIVELY unshifted domain (a, a corner of [-2,2]x[-1,1] itself) -- i.e.
  reusing the real sensor rectangle's bounds directly as bounds on eps'_d
  (instead of shifting by DP) understates the true required extent.

  k = (1,0,0,0,0,0): pure radial, denominator identically 1 (k2=k4=k6=0),
  so ha/hb are trivial regardless of the radius value. p = zero: tangential
  terms vanish, so only radialTerm * x survives in undistortX.

  At a=(2,1): r^2 = 5, radialTerm = 1 + 1*5 = 6, undistortX = 6*2 = 12.
  At b=(-3,1): r^2 = 10, radialTerm = 1 + 1*10 = 11, undistortX = 11*(-3) = -33.
  |12| < |-33|, i.e. 12 < 33.

  Scope note: this is a concrete existence witness, not a universal "the
  naive procedure always undercovers" theorem -- see
  docs/laps/overscan-asymmetry/ambiguity-register.md item 1 for why the
  universal form (needing real-analysis sup/compactness machinery) was
  deliberately excluded. The richer numerical demonstration (nonzero
  tangential distortion, asymmetric w != h, realistic magnitudes) is
  preserved separately at
  battery-tester/overscan_asymmetry_check/overscan_check.py.
─────────────────────────────────────────────────────────────────────────────-/

theorem naive_domain_undercovers_witness :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    let a : SensorPoint := ⟨2, 1⟩
    let b : SensorPoint := ⟨-3, 1⟩
    ∃ (ha : denominatorNonzero k (sensorRadius a)) (hb : denominatorNonzero k (sensorRadius b)),
      |(undistortPoint k p a ha).x| < |(undistortPoint k p b hb).x| := by
  refine ⟨by simp [denominatorNonzero], by simp [denominatorNonzero], ?_⟩
  have hra : sensorRadius (⟨2, 1⟩ : SensorPoint) ^ 2 = 5 := by
    simp only [sensorRadius]
    rw [Real.sq_sqrt (by positivity)]
    norm_num
  have hrb : sensorRadius (⟨-3, 1⟩ : SensorPoint) ^ 2 = 10 := by
    simp only [sensorRadius]
    rw [Real.sq_sqrt (by positivity)]
    norm_num
  simp only [undistortPoint, undistortX, radialTerm, TangentialCoefficients.zero]
  rw [hra, hrb]
  norm_num

/-─────────────────────────────────────────────────────────────────────────────
  naive_domain_undercovers_entire_rectangle

  Strengthens naive_domain_undercovers_witness (NOT modified -- preserved
  exactly as proved above): that witness compared `b` against only one
  corner (`a=(2,1)`) of the naive domain. This theorem shows `b` exceeds
  the undistorted x-coordinate magnitude of EVERY point in the entire
  naive rectangle [-2,2]x[-1,1] (universally quantified `q`, not sampled
  corners), i.e. the naive domain's resampled bound -- however it is
  computed from the domain, corners or otherwise -- cannot reach `b`'s
  value.

  Added following a laps-audit (docs/laps/overscan-asymmetry/audit-
  report.md, Finding 2) which independently re-derived, by hand, that `a`
  is in fact the global maximum of |undistortX| over the whole rectangle:
  f(x,y) = (1+x^2+y^2)*x has df/dx = 1+3x^2+y^2 > 0 everywhere, so f is
  strictly increasing in x for any fixed y (hence maximized, for x in
  [-2,2], at x=2 -- over the WHOLE rectangle, not just at the corner);
  f(2,y) = (5+y^2)*2 is then increasing in y^2, maximized at |y|=1. This
  theorem makes that hand-derivation itself machine-checked.
─────────────────────────────────────────────────────────────────────────────-/

theorem naive_domain_undercovers_entire_rectangle :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    let b : SensorPoint := ⟨-3, 1⟩
    ∃ (hb : denominatorNonzero k (sensorRadius b)),
      ∀ (q : SensorPoint), |q.x| ≤ 2 → |q.y| ≤ 1 →
        ∀ (hq : denominatorNonzero k (sensorRadius q)),
          |(undistortPoint k p q hq).x| < |(undistortPoint k p b hb).x| := by
  refine ⟨by simp [denominatorNonzero], fun q hx hy hq => ?_⟩
  have hrq : sensorRadius q ^ 2 = q.x ^ 2 + q.y ^ 2 := by
    simp only [sensorRadius]
    rw [Real.sq_sqrt (by positivity)]
  have hrb : sensorRadius (⟨-3, 1⟩ : SensorPoint) ^ 2 = 10 := by
    simp only [sensorRadius]
    rw [Real.sq_sqrt (by positivity)]
    norm_num
  simp only [undistortPoint, undistortX, radialTerm, TangentialCoefficients.zero, hrq, hrb]
  norm_num
  rw [abs_of_nonneg (by positivity : (0:ℝ) ≤ 1 + (q.x ^ 2 + q.y ^ 2))]
  have hx' := abs_le.mp hx
  have hy' := abs_le.mp hy
  rcases abs_cases q.x with ⟨hqx, _⟩ | ⟨hqx, _⟩ <;> rw [hqx] <;>
    nlinarith [sq_nonneg (q.x - 2), sq_nonneg (q.x + 2), sq_nonneg (q.y - 1), sq_nonneg (q.y + 1),
      mul_nonneg (by linarith [hx'.1] : (0:ℝ) ≤ 2 + q.x) (by linarith [hx'.2] : (0:ℝ) ≤ 2 - q.x),
      mul_nonneg (by linarith [hy'.1] : (0:ℝ) ≤ 1 + q.y) (by linarith [hy'.2] : (0:ℝ) ≤ 1 - q.y)]

/-─────────────────────────────────────────────────────────────────────────────
  aspectPreservingOverscan -- Eq (23)/(24)

  w_Omega = 2 * max(maxX, (w/h) * maxY), Omega = w_Omega / w -- the
  aspect-ratio-preserving minimal overscan factor given known per-axis
  maxima. Everything proved above (naive_domain_undercovers_witness,
  naive_domain_undercovers_entire_rectangle) is x-component only; this and
  the following three declarations account for the y-axis too, so the
  actual Eq(23)/(24) factor can be computed exactly.
─────────────────────────────────────────────────────────────────────────────-/

noncomputable def aspectPreservingOverscan (w h maxX maxY : ℝ) : ℝ :=
  (2 * max maxX ((w / h) * maxY)) / w

/-─────────────────────────────────────────────────────────────────────────────
  naive_rectangle_axis_bounds

  Both axes, over the ENTIRE naive rectangle [-2,2]x[-1,1] (same rectangle
  as naive_domain_undercovers_entire_rectangle): |undistortX| <= 12 and
  |undistortY| <= 6 for every point in the rectangle, not merely its
  corners. The x-half re-derives naive_domain_undercovers_entire_rectangle's
  internal bound (never exposed there as a standalone fact); the y-half is
  new, by the symmetric argument: f_Y(x,y)=(1+x^2+y^2)*y is increasing in
  x^2 for fixed y (bigger x^2 -> bigger multiplier), maximized over
  x in [-2,2] at |x|=2; then f_Y(2,y)=(5+y^2)*y has df_Y/dy=5+3y^2>0,
  maximized at y=1: f_Y(2,1)=6 -- the SAME corner (2,1) that maximizes the
  x-component.
─────────────────────────────────────────────────────────────────────────────-/

theorem naive_rectangle_axis_bounds :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    ∀ (q : SensorPoint), |q.x| ≤ 2 → |q.y| ≤ 1 →
      ∀ (hq : denominatorNonzero k (sensorRadius q)),
        |(undistortPoint k p q hq).x| ≤ 12 ∧ |(undistortPoint k p q hq).y| ≤ 6 := by
  intro k p q hx hy hq
  have hrq : sensorRadius q ^ 2 = q.x ^ 2 + q.y ^ 2 := by
    simp only [sensorRadius]
    rw [Real.sq_sqrt (by positivity)]
  have hx' := abs_le.mp hx
  have hy' := abs_le.mp hy
  simp only [k, p, undistortPoint, undistortX, undistortY, radialTerm, TangentialCoefficients.zero, hrq]
  norm_num
  constructor
  · rw [abs_of_nonneg (by positivity : (0:ℝ) ≤ 1 + (q.x ^ 2 + q.y ^ 2))]
    rcases abs_cases q.x with ⟨hqx, _⟩ | ⟨hqx, _⟩ <;> rw [hqx] <;>
      nlinarith [sq_nonneg (q.x - 2), sq_nonneg (q.x + 2), sq_nonneg (q.y - 1), sq_nonneg (q.y + 1),
        mul_nonneg (by linarith [hx'.1] : (0:ℝ) ≤ 2 + q.x) (by linarith [hx'.2] : (0:ℝ) ≤ 2 - q.x),
        mul_nonneg (by linarith [hy'.1] : (0:ℝ) ≤ 1 + q.y) (by linarith [hy'.2] : (0:ℝ) ≤ 1 - q.y)]
  · rw [abs_of_nonneg (by positivity : (0:ℝ) ≤ 1 + (q.x ^ 2 + q.y ^ 2))]
    rcases abs_cases q.y with ⟨hqy, _⟩ | ⟨hqy, _⟩ <;> rw [hqy] <;>
      nlinarith [sq_nonneg (q.x - 2), sq_nonneg (q.x + 2), sq_nonneg (q.y - 1), sq_nonneg (q.y + 1),
        mul_nonneg (by linarith [hx'.1] : (0:ℝ) ≤ 2 + q.x) (by linarith [hx'.2] : (0:ℝ) ≤ 2 - q.x),
        mul_nonneg (by linarith [hy'.1] : (0:ℝ) ≤ 1 + q.y) (by linarith [hy'.2] : (0:ℝ) ≤ 1 - q.y)]

/-─────────────────────────────────────────────────────────────────────────────
  correct_rectangle_axis_bounds

  Both axes, over the ENTIRE correctly-shifted rectangle [-3,1]x[-1,1]
  (same rectangle as naive_domain_undercovers_entire_rectangle's witness
  `b`): |undistortX| <= 33 and |undistortY| <= 11 for every point. The
  x-half's bound (33) matches naive_domain_undercovers_witness's already-
  proven value at b exactly; the y-half (11) is new, by the symmetric
  argument at the same corner (-3,1): f_Y(-3,y)=(10+y^2)*y has
  df_Y/dy=10+3y^2>0, maximized at y=1: f_Y(-3,1)=11.
─────────────────────────────────────────────────────────────────────────────-/

theorem correct_rectangle_axis_bounds :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    ∀ (q : SensorPoint), -3 ≤ q.x → q.x ≤ 1 → |q.y| ≤ 1 →
      ∀ (hq : denominatorNonzero k (sensorRadius q)),
        |(undistortPoint k p q hq).x| ≤ 33 ∧ |(undistortPoint k p q hq).y| ≤ 11 := by
  intro k p q hx1 hx2 hy hq
  have hrq : sensorRadius q ^ 2 = q.x ^ 2 + q.y ^ 2 := by
    simp only [sensorRadius]
    rw [Real.sq_sqrt (by positivity)]
  have hy' := abs_le.mp hy
  simp only [k, p, undistortPoint, undistortX, undistortY, radialTerm, TangentialCoefficients.zero, hrq]
  norm_num
  constructor
  · rw [abs_of_nonneg (by positivity : (0:ℝ) ≤ 1 + (q.x ^ 2 + q.y ^ 2))]
    rcases abs_cases q.x with ⟨hqx, _⟩ | ⟨hqx, _⟩ <;> rw [hqx] <;>
      nlinarith [sq_nonneg (q.x - 1), sq_nonneg (q.x + 3), sq_nonneg (q.y - 1), sq_nonneg (q.y + 1),
        mul_nonneg (by linarith : (0:ℝ) ≤ q.x + 3) (by linarith : (0:ℝ) ≤ 1 - q.x),
        mul_nonneg (by linarith [hy'.1] : (0:ℝ) ≤ 1 + q.y) (by linarith [hy'.2] : (0:ℝ) ≤ 1 - q.y)]
  · rw [abs_of_nonneg (by positivity : (0:ℝ) ≤ 1 + (q.x ^ 2 + q.y ^ 2))]
    rcases abs_cases q.y with ⟨hqy, _⟩ | ⟨hqy, _⟩ <;> rw [hqy] <;>
      nlinarith [sq_nonneg (q.x - 1), sq_nonneg (q.x + 3), sq_nonneg (q.y - 1), sq_nonneg (q.y + 1),
        mul_nonneg (by linarith : (0:ℝ) ≤ q.x + 3) (by linarith : (0:ℝ) ≤ 1 - q.x),
        mul_nonneg (by linarith [hy'.1] : (0:ℝ) ≤ 1 + q.y) (by linarith [hy'.2] : (0:ℝ) ≤ 1 - q.y)]

/-─────────────────────────────────────────────────────────────────────────────
  aspect_preserving_overscan_factors_exact

  Combines the attainment of the above bounds at the two concrete points
  already in this file (a=(2,1), the corner naive_domain_undercovers_witness
  and naive_domain_undercovers_entire_rectangle already use; b=(-3,1),
  likewise) with the Eq(23)/(24) formula to get the EXACT
  aspect-ratio-preserving overscan factors for this worked example:
  Omega_naive = 6, Omega_correct = 16.5. w=4, h=2 throughout (the sensor
  dimensions implied by both rectangles, which are the same size, just
  translated).
─────────────────────────────────────────────────────────────────────────────-/

theorem aspect_preserving_overscan_factors_exact :
    let k : RadialCoefficients := ⟨1, 0, 0, 0, 0, 0⟩
    let p : TangentialCoefficients := TangentialCoefficients.zero
    let a : SensorPoint := ⟨2, 1⟩
    let b : SensorPoint := ⟨-3, 1⟩
    ∃ (ha : denominatorNonzero k (sensorRadius a)) (hb : denominatorNonzero k (sensorRadius b)),
      |(undistortPoint k p a ha).x| = 12 ∧ |(undistortPoint k p a ha).y| = 6 ∧
      |(undistortPoint k p b hb).x| = 33 ∧ |(undistortPoint k p b hb).y| = 11 ∧
      aspectPreservingOverscan 4 2 12 6 = 6 ∧
      aspectPreservingOverscan 4 2 33 11 = 16.5 := by
  have ha : denominatorNonzero (⟨1, 0, 0, 0, 0, 0⟩ : RadialCoefficients)
      (sensorRadius (⟨2, 1⟩ : SensorPoint)) := by simp [denominatorNonzero]
  have hb : denominatorNonzero (⟨1, 0, 0, 0, 0, 0⟩ : RadialCoefficients)
      (sensorRadius (⟨-3, 1⟩ : SensorPoint)) := by simp [denominatorNonzero]
  refine ⟨ha, hb, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · have h5 : sensorRadius (⟨2, 1⟩ : SensorPoint) ^ 2 = 5 := by
      simp only [sensorRadius]; rw [Real.sq_sqrt (by positivity)]; norm_num
    simp only [undistortPoint, undistortX, radialTerm, TangentialCoefficients.zero]
    rw [h5]; norm_num
  · have h5 : sensorRadius (⟨2, 1⟩ : SensorPoint) ^ 2 = 5 := by
      simp only [sensorRadius]; rw [Real.sq_sqrt (by positivity)]; norm_num
    simp only [undistortPoint, undistortY, radialTerm, TangentialCoefficients.zero]
    rw [h5]; norm_num
  · have h10 : sensorRadius (⟨-3, 1⟩ : SensorPoint) ^ 2 = 10 := by
      simp only [sensorRadius]; rw [Real.sq_sqrt (by positivity)]; norm_num
    simp only [undistortPoint, undistortX, radialTerm, TangentialCoefficients.zero]
    rw [h10]; norm_num
  · have h10 : sensorRadius (⟨-3, 1⟩ : SensorPoint) ^ 2 = 10 := by
      simp only [sensorRadius]; rw [Real.sq_sqrt (by positivity)]; norm_num
    simp only [undistortPoint, undistortY, radialTerm, TangentialCoefficients.zero]
    rw [h10]; norm_num
  · simp only [aspectPreservingOverscan]; norm_num
  · simp only [aspectPreservingOverscan]; norm_num
