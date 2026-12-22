"""Direct, line-for-line port of the two machine-checked Lean definitions
that cover the Brown-Conrady radial+tangential distortion formula:

  - openlensio_semantics/RadialPolynomial.lean: radialTerm (Eq 17)
      R = (1 + k1*r^2 + k3*r^4 + k5*r^6) / (1 + k2*r^2 + k4*r^4 + k6*r^6)
  - openlensio_semantics/DistortionModel.lean: undistortX / undistortY (Eq 16)
      U_x = R*x + 2*p1*x*y + p2*(r^2 + 2*x^2)
      U_y = R*y + p1*(r^2 + 2*y^2) + 2*p2*x*y
    (both at distort_offset/DeltaC = 0, matching this directory's
    distort_point.cpp convention)

This is a port for cross-checking a specific numeric point against the
proven theorems' own formula -- it is not a new derivation and does not
replace DistortionModel.lean/RadialPolynomial.lean, which remain the
correctness evidence (machine-checked over all reals, not just the sample
points used here). Denominator-nonzero (RadialPolynomial.lean's
`denominatorNonzero`) is assumed, not checked, at the small coefficient
magnitudes used by every fixture in fixtures.json.
"""


def radial_term(k, r):
    k1, k2, k3, k4, k5, k6 = k
    r2 = r * r
    r4 = r2 * r2
    r6 = r4 * r2
    num = 1 + k1 * r2 + k3 * r4 + k5 * r6
    den = 1 + k2 * r2 + k4 * r4 + k6 * r6
    return num / den


def undistort_point(k, p, x, y):
    """k: (k1..k6) radial coefficients, p: (p1, p2) tangential coefficients."""
    r = (x * x + y * y) ** 0.5
    R = radial_term(k, r)
    p1, p2 = p
    ux = R * x + 2 * p1 * x * y + p2 * (r * r + 2 * x * x)
    uy = R * y + p1 * (r * r + 2 * y * y) + 2 * p2 * x * y
    return ux, uy
