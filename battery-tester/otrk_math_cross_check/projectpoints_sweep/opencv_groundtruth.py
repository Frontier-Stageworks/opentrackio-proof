"""
Ground truth generator -- calls the REAL cv2.projectPoints (the actual
compiled OpenCV C++ cv::projectPoints under the Python bindings, not a
reimplementation of its formula) with an identity camera matrix so the
returned "pixel" coordinates are exactly OpenCV's normalised distorted
coordinates (x'', y''). Those are then scaled to mm by each case's F,
with no distortion math of our own performed here.
"""
import cv2
import numpy as np

cases = []
with open("cases.txt") as f:
    for line in f:
        parts = line.split()
        if not parts:
            continue
        cid, F, p1, p2, k1, k2, k3, xp, yp = parts
        cases.append({
            "id": int(cid), "F": float(F), "p1": float(p1), "p2": float(p2),
            "k1": float(k1), "k2": float(k2), "k3": float(k3),
            "xprime": float(xp), "yprime": float(yp),
        })

identity_K = np.eye(3, dtype=np.float64)
rvec = np.zeros((3, 1), dtype=np.float64)
tvec = np.zeros((3, 1), dtype=np.float64)

with open("groundtruth.csv", "w") as out:
    out.write("id,F,xprime,yprime,xpp,ypp,xU_mm,yU_mm,xD_gt_mm,yD_gt_mm\n")
    for c in cases:
        # Camera-frame 3D point with Z=1 so x'=X/Z=X, y'=Y/Z=Y exactly.
        obj_pts = np.array([[c["xprime"], c["yprime"], 1.0]], dtype=np.float64)
        dist_coeffs = np.array(
            [c["k1"], c["k2"], c["p1"], c["p2"], c["k3"]], dtype=np.float64
        )
        img_pts, _ = cv2.projectPoints(obj_pts, rvec, tvec, identity_K, dist_coeffs)
        xpp, ypp = img_pts[0, 0]

        F = c["F"]
        xU_mm = F * c["xprime"]
        yU_mm = F * c["yprime"]
        xD_gt_mm = F * xpp
        yD_gt_mm = F * ypp

        out.write(
            f"{c['id']},{F},{c['xprime']},{c['yprime']},{xpp},{ypp},"
            f"{xU_mm},{yU_mm},{xD_gt_mm},{yD_gt_mm}\n"
        )

print(f"wrote groundtruth.csv for {len(cases)} cases (cv2 {cv2.__version__})")
