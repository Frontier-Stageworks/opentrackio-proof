"""
Follow-up check (from the laps-audit / strengthening pass, see
docs/overscan-asymmetry-investigation.md section 10.3): does the
undercoverage finding in overscan_check.py depend on the DeltaC=0
simplification used there, or is it robust to nonzero DeltaC?

Reuses the same w,h,DP,k,p as overscan_check.py; sweeps DeltaC over four
values (including 0, to reproduce that script's own result as a sanity
check) and reports Omega_naive vs Omega_correct at each.
"""
import math

def radial_term(k, r):
    k1, k2, k3, k4, k5, k6 = k
    num = 1 + k1 * r**2 + k3 * r**4 + k5 * r**6
    den = 1 + k2 * r**2 + k4 * r**4 + k6 * r**6
    return num / den

def undistort(eps, k, p):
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

def grid(w, h, cx=0.0, cy=0.0, n=120):
    pts = []
    for i in range(n + 1):
        x = cx - w / 2 + (w * i) / n
        for j in range(n + 1):
            y = cy - h / 2 + (h * j) / n
            pts.append((x, y))
    return pts

w, h = 36.0, 24.0
dP = (4.0, -2.5)
k = (1.5e-4, 0.0, 0.0, 0.0, 0.0, 0.0)
p = (3.0e-4, -2.0e-4)

for dC in [(0.0, 0.0), (3.0, -1.5), (10.0, 5.0), (-8.0, 4.0)]:
    def eps_u_fov(eps_d_prime, dC=dC):
        return add(undistort(sub(eps_d_prime, dC), k, p), dC)

    Rect_naive = grid(w, h, 0.0, 0.0, n=120)
    Rect_correct = grid(w, h, -dP[0], -dP[1], n=120)

    naive_pts = [eps_u_fov(e) for e in Rect_naive]
    correct_pts = [eps_u_fov(e) for e in Rect_correct]

    max_x_naive = max(abs(px) for px, py in naive_pts)
    max_y_naive = max(abs(py) for px, py in naive_pts)
    w_omega_naive = 2 * max(max_x_naive, (w / h) * max_y_naive)
    Omega_naive = w_omega_naive / w

    max_x_correct = max(abs(px) for px, py in correct_pts)
    max_y_correct = max(abs(py) for px, py in correct_pts)
    w_omega_correct = 2 * max(max_x_correct, (w / h) * max_y_correct)
    Omega_correct = w_omega_correct / w

    half_w = Omega_naive * w / 2
    half_h = Omega_naive * h / 2
    uncovered = sum(1 for px, py in correct_pts if abs(px) > half_w or abs(py) > half_h)

    verdict = "UNDERCOVERS" if Omega_naive < Omega_correct else "does NOT undercover (naive >= correct)"
    print(f"DC={dC}: Omega_naive={Omega_naive:.4f} Omega_correct={Omega_correct:.4f} "
          f"uncovered={uncovered}/{len(correct_pts)} ({verdict})")
