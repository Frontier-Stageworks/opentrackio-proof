/-
  PrincipalPointIdentity.lean

  Standalone investigation artifact -- NOT part of the audited proof suite
  under opencv_opentrackio_proofs/ or openlensio_semantics/. See
  docs/laps/otrk-manuscript-principal-point-identity/ for the full capsule,
  and docs/otrk-math-remaining-findings-plan.md ("Finding 2") for why this
  exists.

  Context: the otrk_math reference manuscript (a vendored, gitignored clone
  at reference/opentrackio/, see reference/README.md) writes the OpenCV to
  OpenTrackIO principal-point/projection-offset conversion, for the x-axis,
  as (doc/OpenTrackIO_Mathematics.tex:917-928):

    s_x = a_x * (c̄_x / b_x - 1/2)

  Our existing, already machine-checked theorem
  opencv_opentrackio_proofs/PrincipalPointConversion.lean's
  `principal_point_conversion_necessary` concludes, among other things
  (not imported or modified here -- restated below as a target shape only):

    ΔPx = (w / w_shader) * (cx - w_shader / 2)

  under the correspondence a_x↔w, b_x↔w_shader, c̄_x↔cx, s_x↔ΔPx.

  This file proves those two written expressions are exactly, algebraically
  equal for b ≠ 0 -- a transcription-fidelity check that the manuscript's
  literal formula is the already-proven CORRECTED form, not the known-buggy
  one (`buggy_principal_point_conversion_inconsistent`,
  ΔPx = (w/w_shader)*cx, missing the -w_shader/2 term) that
  PrincipalPointConversion.lean already refutes. A numeric instance of this
  same check (a=24, b=4096, c=2100) was already done in Phase 1 of this
  investigation and matched to floating-point precision -- preserved,
  reproducible, at
  battery-tester/otrk_math_cross_check/principal_point_numeric/check_principal_point.py.
  This file is the exact, all-real-numbers version of that check.
-/

import Mathlib.Tactic

/-─────────────────────────────────────────────────────────────────────────────
  manuscript_principal_point_formula_matches_corrected

  LHS: the manuscript's literal written formula, s_x = a*(c/b - 1/2).
  RHS: PrincipalPointConversion.lean's proven conclusion shape,
       ΔPx = (a/b)*(c - b/2).
─────────────────────────────────────────────────────────────────────────────-/

theorem manuscript_principal_point_formula_matches_corrected
    (a b c : ℝ) (hb : b ≠ 0) :
    a * (c / b - 1 / 2) = (a / b) * (c - b / 2) := by
  field_simp
