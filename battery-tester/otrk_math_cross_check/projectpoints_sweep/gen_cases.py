"""
Generate the shared test-case matrix for the OpenCV projectPoints vs.
upstream lens.cpp comparison. Writes cases.txt (plain whitespace-delimited,
consumed by the C++ driver) so both sides of the comparison read the exact
same inputs. No distortion math here -- just enumerating the grid.

Columns: id F p1 p2 k1 k2 k3 xprime yprime
"""

focal_lengths_mm = [4.8, 10.0, 25.0, 50.0, 85.0]

# Independently nonzero p1, p2 -- different magnitude and sign from each
# other so a p1<->p2 mixup would be caught. Two distinct pairs swept across
# every focal length and point.
tangential_pairs = [
    (0.0040, -0.0020),
    (-0.0025, 0.0060),
]

# Radial coefficients: zero (isolates tangential) and one small nonzero set
# (checks the tangential conversion still holds when radial is also active,
# since both terms are summed in lens.cpp's distort()).
radial_sets = [
    (0.0, 0.0, 0.0),
    (0.015, -0.004, 0.0008),
]

# Asymmetric, off-axis normalised points: x' != y', mixed signs, mixed
# magnitudes, none on the x=y diagonal or on an axis.
points = [
    (0.30, -0.15),
    (-0.20, 0.35),
    (0.45, 0.10),
    (-0.38, -0.22),
]

rows = []
case_id = 0
for F in focal_lengths_mm:
    for (p1, p2) in tangential_pairs:
        for (k1, k2, k3) in radial_sets:
            for (xp, yp) in points:
                rows.append((case_id, F, p1, p2, k1, k2, k3, xp, yp))
                case_id += 1

with open("cases.txt", "w") as f:
    for row in rows:
        f.write(" ".join(str(v) for v in row) + "\n")

print(f"wrote {len(rows)} cases to cases.txt")
