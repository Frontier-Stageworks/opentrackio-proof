"""
Join groundtruth.csv (real cv2.projectPoints, scaled to mm) with
lens_cpp_results.csv (real, unmodified lens.cpp, both conversion variants)
and report errors. No distortion-formula logic here -- just subtraction,
max/mean aggregation, and printing.
"""
import csv
from collections import defaultdict

gt = {}
with open("groundtruth.csv") as f:
    for row in csv.DictReader(f):
        gt[int(row["id"])] = row

results = defaultdict(dict)
with open("lens_cpp_results.csv") as f:
    for row in csv.DictReader(f):
        results[int(row["id"])][row["variant"]] = row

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

errors = {"naive": [], "corrected": []}
rows_detail = []

for c in cases:
    cid = c["id"]
    g = gt[cid]
    xD_gt, yD_gt = float(g["xD_gt_mm"]), float(g["yD_gt_mm"])
    row_detail = {**c, "xD_gt": xD_gt, "yD_gt": yD_gt}
    for variant in ("naive", "corrected"):
        r = results[cid][variant]
        xD, yD = float(r["xD"]), float(r["yD"])
        err = ((xD - xD_gt) ** 2 + (yD - yD_gt) ** 2) ** 0.5
        errors[variant].append(err)
        row_detail[f"xD_{variant}"] = xD
        row_detail[f"yD_{variant}"] = yD
        row_detail[f"err_{variant}"] = err
    rows_detail.append(row_detail)

print(f"{len(cases)} cases "
      f"({len(set(c['F'] for c in cases))} focal lengths, "
      f"{len(set((c['p1'], c['p2']) for c in cases))} tangential pairs, "
      f"{len(set((c['k1'], c['k2'], c['k3']) for c in cases))} radial sets, "
      f"{len(set((c['xprime'], c['yprime']) for c in cases))} points)\n")

for variant in ("naive", "corrected"):
    es = errors[variant]
    print(f"{variant:10s}  max |error| = {max(es):.8f} mm   "
          f"mean |error| = {sum(es)/len(es):.8f} mm   "
          f"min |error| = {min(es):.10f} mm")

print()
print("Worst 5 cases for the 'naive' (published, /F^2) conversion:")
worst = sorted(rows_detail, key=lambda r: -r["err_naive"])[:5]
print(f"{'id':>3} {'F':>6} {'p1':>8} {'p2':>8} {'k1':>7} {'k2':>7} {'k3':>8} "
      f"{'x\'':>6} {'y\'':>6} | {'err_naive':>10} {'err_corrected':>13}")
for r in worst:
    print(f"{r['id']:>3} {r['F']:>6.2f} {r['p1']:>8.4f} {r['p2']:>8.4f} "
          f"{r['k1']:>7.4f} {r['k2']:>7.4f} {r['k3']:>8.5f} "
          f"{r['xprime']:>6.2f} {r['yprime']:>6.2f} | "
          f"{r['err_naive']:>10.6f} {r['err_corrected']:>13.9f}")

print()
print("Ratio check: for the naive variant, is err proportional to F "
      "(as SQ-CV-06 predicts for the missing factor of F)?")
by_F = defaultdict(list)
for r in rows_detail:
    by_F[r["F"]].append(r["err_naive"])
for F in sorted(by_F):
    es = by_F[F]
    print(f"  F={F:>6.2f} mm   mean err_naive = {sum(es)/len(es):.8f} mm   "
          f"mean/F = {(sum(es)/len(es))/F:.8f}")

print()
print("Refined ratio check: tangential-units-cross-check.md Sec 4 derives the "
      "naive-conversion x-error as proportional to (1-F), not F itself "
      "(Delta_tau_x = 2*p1*x'*y'*(1-F)). Checking err_naive/(F-1) instead:")
for F in sorted(by_F):
    es = by_F[F]
    mean_e = sum(es) / len(es)
    print(f"  F={F:>6.2f} mm   mean err_naive = {mean_e:.8f} mm   "
          f"mean/(F-1) = {mean_e / (F - 1):.8f}")
