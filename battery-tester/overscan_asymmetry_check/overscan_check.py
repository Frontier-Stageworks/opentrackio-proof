"""
Numerical investigation of the OpenLensIO overscan asymmetry (SQ-OL-02),
comparing:
  - Eq (8)  (projection-matrix overscan): e_Omega = (1/Omega) * U(e_d - DC - DP)
  - Eq (15) (FOV overscan, literal):      e'_Omega' = (1/Omega') * U(e_d - DC - DP)
  - Eq (10) (FOV, no overscan):           e'_u = U(e'_d - DC) + DC
  - Appendix A.1 (Eq 21-24): the recipe for computing Omega from real sensor
    geometry, applied to the projection-matrix form literally, and to the
    FOV form under two readings:
      "correct"  -- the sampled rectangle is shifted by DP (e'_d ranges over
                     Rect_d - DP, since e'_d = e_d - DP for e_d in Rect_d)
      "naive"    -- the sampled rectangle is reused unshifted (e'_d ranges
                     over the same numeric bounds as Rect_d), which is what
                     a literal reading of "modifying the definition of e_u^i
                     in Equation (22)" could easily produce if DP is not
                     explicitly tracked through the substitution.

All distortion math (U, Eq 16/17) is a direct transcription of
openlensio_semantics/DistortionModel.lean + RadialPolynomial.lean (D->U
direction) -- not a reimplementation with different semantics, the same
formula this repository's own Lean model proves properties about.
"""
import math

def radial_term(k, r):
    k1, k2, k3, k4, k5, k6 = k
    num = 1 + k1 * r**2 + k3 * r**4 + k5 * r**6
    den = 1 + k2 * r**2 + k4 * r**4 + k6 * r**6
    return num / den

def undistort(eps, k, p, dc):
    # U(eps - dc), Eq (16)/(17), dc already subtracted by caller via arg.
    ex, ey = eps
    r = math.hypot(ex, ey)
    R = radial_term(k, r)
    p1, p2 = p
    ux = R * ex + 2 * p1 * ex * ey + p2 * (r**2 + 2 * ex**2)
    uy = R * ey + 2 * p2 * ex * ey + p1 * (r**2 + 2 * ey**2)
    return (ux, uy)

def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])

def add(a, b):
    return (a[0] + b[0], a[1] + b[1])

def grid(w, h, cx=0.0, cy=0.0, n=200):
    """n x n grid of points over the rectangle [cx-w/2,cx+w/2]x[cy-h/2,cy+h/2]."""
    pts = []
    for i in range(n + 1):
        x = cx - w / 2 + (w * i) / n
        for j in range(n + 1):
            y = cy - h / 2 + (h * j) / n
            pts.append((x, y))
    return pts

def bounding_overscan(w, h, points):
    """Eq (23)/(24): w_Omega = 2*max(max|x|, (w/h)*max|y|); Omega = w_Omega/w."""
    max_x = max(abs(px) for px, py in points)
    max_y = max(abs(py) for px, py in points)
    w_omega = 2 * max(max_x, (w / h) * max_y)
    return w_omega / w, w_omega, max_x, max_y

# --- Parameters ---------------------------------------------------------
w, h = 36.0, 24.0          # asymmetric sensor dimensions (mm), 3:2
dC = (0.0, 0.0)            # distortion centre offset -- zero, isolates DP's effect
dP = (4.0, -2.5)           # nonzero, asymmetric perspective/projection offset (mm)
k = (1.5e-4, 0.0, 0.0, 0.0, 0.0, 0.0)   # mild radial (pincushion) distortion
p = (3.0e-4, -2.0e-4)                     # nonzero tangential distortion (mm^-1)

Rect_d = grid(w, h, 0.0, 0.0, n=200)                 # the real distorted screen

# --- Projection-matrix form (Eq 4 / Eq 22, literal, full add-back) ------
def eps_u_projmatrix(eps_d):
    return add(undistort(sub(sub(eps_d, dC), dP), k, p, dC), add(dC, dP))

proj_points = [eps_u_projmatrix(e) for e in Rect_d]
Omega, w_Omega, maxx_proj, maxy_proj = bounding_overscan(w, h, proj_points)

# --- FOV form, CORRECT: e'_d ranges over Rect_d - DP (shifted) ----------
Rect_d_shifted = grid(w, h, -dP[0], -dP[1], n=200)   # e'_d such that e'_d+DP in Rect_d

def eps_u_fov(eps_d_prime):
    return add(undistort(sub(eps_d_prime, dC), k, p, dC), dC)

fov_correct_points = [eps_u_fov(e) for e in Rect_d_shifted]
Omega_fov_correct, w_Omega_fov_correct, maxx_c, maxy_c = bounding_overscan(w, h, fov_correct_points)

# --- FOV form, NAIVE: e'_d ranges over Rect_d UNSHIFTED -----------------
fov_naive_points = [eps_u_fov(e) for e in Rect_d]      # reuses Rect_d directly
Omega_fov_naive, w_Omega_fov_naive, maxx_n, maxy_n = bounding_overscan(w, h, fov_naive_points)

print("=== Eq(8)/(22) projection-matrix overscan (literal spec recipe) ===")
print(f"  max|eps_u.x|={maxx_proj:.6f}  max|eps_u.y|={maxy_proj:.6f}")
print(f"  w_Omega={w_Omega:.6f}  Omega={Omega:.6f}")
print()
print("=== Eq(15) FOV overscan, CORRECT (sampled rectangle shifted by DP) ===")
print(f"  max|eps'_u.x|={maxx_c:.6f}  max|eps'_u.y|={maxy_c:.6f}")
print(f"  w_Omega'={w_Omega_fov_correct:.6f}  Omega'_correct={Omega_fov_correct:.6f}")
print()
print("=== Eq(15) FOV overscan, NAIVE (sampled rectangle NOT shifted by DP) ===")
print(f"  max|eps'_u.x|={maxx_n:.6f}  max|eps'_u.y|={maxy_n:.6f}")
print(f"  w_Omega'={w_Omega_fov_naive:.6f}  Omega'_naive={Omega_fov_naive:.6f}")
print()

print(f"Omega (projection-matrix)      = {Omega:.6f}")
print(f"Omega'_correct (FOV, shifted)  = {Omega_fov_correct:.6f}")
print(f"Omega'_naive (FOV, unshifted)  = {Omega_fov_naive:.6f}")
print(f"Omega vs Omega'_correct differ by {abs(Omega - Omega_fov_correct):.6f} "
      f"({'as the spec itself warns can happen -- not a bug' if abs(Omega-Omega_fov_correct) > 1e-9 else 'equal'})")
print(f"Omega'_naive vs Omega'_correct differ by {abs(Omega_fov_naive - Omega_fov_correct):.6f}")
print()

# --- The real bug check: does rendering at Omega'_naive actually cover  --
# --- the CORRECT target region, or does it leave gaps? ------------------
overscanned_rect_naive = (Omega_fov_naive * w, Omega_fov_naive * h)
uncovered = 0
max_overshoot = 0.0
for (px, py) in fov_correct_points:
    half_w = overscanned_rect_naive[0] / 2
    half_h = overscanned_rect_naive[1] / 2
    if abs(px) > half_w or abs(py) > half_h:
        uncovered += 1
        max_overshoot = max(max_overshoot, abs(px) - half_w, abs(py) - half_h)

print("=== Coverage check: does Omega'_naive's render actually cover the ===")
print("=== CORRECT (DP-shifted) target region, or does it leave holes?   ===")
print(f"  Overscanned-at-Omega'_naive half-extents: "
      f"({overscanned_rect_naive[0]/2:.6f}, {overscanned_rect_naive[1]/2:.6f})")
print(f"  Points in the CORRECT target set falling OUTSIDE that render: "
      f"{uncovered} / {len(fov_correct_points)}")
if uncovered > 0:
    print(f"  Maximum overshoot beyond the naive render's edge: {max_overshoot:.6f} mm")
    print("  => Using Omega'_naive leaves genuine unfilled (black) pixels at the"
          " edge of the real sensor image -- a real coverage failure, not a"
          " benign Omega != Omega' difference.")
else:
    print("  => No coverage failure at these parameters (Omega'_naive happened to"
          " be large enough here); see the margin numbers above for how close it is.")
