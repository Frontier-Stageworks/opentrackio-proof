"""
Numeric cross-check of the principal-point / projection-offset conversion
across three independently-written sources: (A) the otrk_math manuscript
(reference/opentrackio/doc/OpenTrackIO_Mathematics.tex:917-928), (B) our
PrincipalPointConversion.lean's corrected theorem
(principal_point_conversion_necessary), and (C) the official
OpenCV_to_OpenTrackIO.pdf's "corrected version as of 2025-09-02" (page 2).

Pure arithmetic -- no new derivation, just evaluating each stated formula
on the same numbers. See docs/otrk-math-remaining-findings.md Finding 2 and
docs/otrk-math-remaining-findings-plan.md ("Finding 2") for the write-up
this script's output is quoted in, and
investigations/otrk_manuscript_cross_check/PrincipalPointIdentity.lean for
the exact (all-real-numbers, not just this one data point) Lean proof of
the same algebraic fact.
"""

# A plausible real camera: 35mm-equivalent cine sensor, OpenCV calibration.
a_x = 24.0        # sensor width mm   (manuscript's a_x / our w)
b_x = 4096.0      # pixel width       (manuscript's b_x / our ws)
fx_cv = 3400.0    # OpenCV fx, pixels
cx_cv = 2100.0    # OpenCV principal point x, pixels (slightly off-center)

# (A) otrk_math manuscript, tex:917-928:
#   f = (a_x/b_x) * fx
#   s_x = a_x * (cx/b_x - 1/2)
f_manuscript = (a_x / b_x) * fx_cv
s_x_manuscript = a_x * (cx_cv / b_x - 0.5)

# (B) our corrected Lean theorem (docs/proof-map.md,
#     opencv_opentrackio_proofs/PrincipalPointConversion.lean):
#   F = (w/ws) * fx
#   DeltaPx = (w/ws) * (cx - ws/2)
F_lean = (a_x / b_x) * fx_cv
dPx_lean = (a_x / b_x) * (cx_cv - b_x / 2.0)

# (C) OpenCV_to_OpenTrackIO.pdf p.2, corrected version 2025-09-02:
#   F = (w/w_shader) * fx
#   DeltaPx = (w/w_shader) * (cx - w_shader/2)      [same shape as B]
F_paper = (a_x / b_x) * fx_cv
dPx_paper = (a_x / b_x) * (cx_cv - b_x / 2.0)

# The BUGGY formula our proof refuted (missing the -w_shader/2 term):
dPx_buggy = (a_x / b_x) * cx_cv

print(f"f/F  (A manuscript) = {f_manuscript:.6f}")
print(f"f/F  (B Lean)       = {F_lean:.6f}")
print(f"f/F  (C paper)      = {F_paper:.6f}")
print()
print(f"s_x/DeltaPx (A manuscript, as literally written a*(c/b-1/2)) = {s_x_manuscript:.6f}")
print(f"s_x/DeltaPx (B Lean corrected theorem)                       = {dPx_lean:.6f}")
print(f"s_x/DeltaPx (C paper corrected 2025-09-02)                   = {dPx_paper:.6f}")
print(f"s_x/DeltaPx (buggy formula, missing -ws/2, for contrast)     = {dPx_buggy:.6f}")
print()
print("A == B == C (to float precision)?",
      abs(s_x_manuscript - dPx_lean) < 1e-9 and abs(dPx_lean - dPx_paper) < 1e-9)
print("A matches the BUGGY formula instead?", abs(s_x_manuscript - dPx_buggy) < 1e-9)
