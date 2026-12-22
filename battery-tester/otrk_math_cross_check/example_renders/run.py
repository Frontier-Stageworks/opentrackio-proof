#!/usr/bin/env python3
"""
battery-tester/otrk_math_cross_check/example_renders/run.py

Registered differential-test runner for the nine `otrk_math` README
examples (plus two of this repository's own tangential/combined
extensions), following the same convention as the sibling runners
battery-tester/opencv_cross_check/run.py and
battery-tester/semantic_oracle/run.py: load fixtures.json, run each
fixture, report PASS/FAIL per check with an explicit, documented tolerance,
and a nonzero exit code only on an UNEXPECTED result.

Two separate kinds of check are run per fixture, and are reported
separately -- they are not the same kind of evidence:

  1. COORDINATE check (distortion fixtures only): calls the real,
     unmodified lens::distort() (distort_point.cpp, linked directly
     against reference/opentrackio/lens.cpp) at a few sample points, and
     compares against lean_formula_port.py's transliteration of the
     already machine-checked openlensio_semantics/DistortionModel.lean +
     RadialPolynomial.lean theorems. This is the only layer here that
     touches formally verified mathematics; tolerance is tight (1e-6) and
     a failure here would be a real, unexpected finding.

  2. IMAGE check (upstream fixtures with a historical PNG only): renders
     the full otrk_math CLI output and compares pixel-for-pixel against
     the historical committed image. This additionally exercises
     rasterization, anti-aliasing, and (for case 06) bilinear
     interpolation -- none of which any proof in this repository covers.
     Pass/fail here is against a per-fixture tolerance set FROM the
     measured result of the original investigation
     (docs/otrk-math-example-renders-cross-check.md), not guessed in
     advance -- including case 08's wide, explicitly-documented tolerance
     for its known, explained, non-regression discrepancy. Agreement
     here is reproducibility/differential evidence only, never treated
     as proof of correctness.

Extension fixtures (10, 11; not from upstream) have no historical image,
so their image_check is a smoke check only (the render must succeed) --
their real pass/fail signal is the coordinate check.

Exit codes: 0 if every coordinate check is within tolerance and every
image check is within its documented tolerance; 1 otherwise.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compare_examples import parse_pgm, png_to_pgm
from lean_formula_port import undistort_point

HERE = Path(__file__).resolve().parent
REF = HERE.parents[2] / "reference" / "opentrackio"
BUILD = HERE / ".build"
OUT = HERE / "out"
FIXTURES_PATH = HERE / "fixtures.json"


def build():
    if not (REF / "algebra.h").exists():
        sys.exit(f"error: {REF} not found -- re-clone per ../../../reference/README.md")
    BUILD.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    subprocess.run(
        ["g++", "-std=c++11", "-O2", "-I", str(REF),
         str(REF / "image.cpp"), str(REF / "lens.cpp"),
         str(REF / "arg_parser.cpp"), str(REF / "main.cpp"),
         "-o", str(BUILD / "otrk_math")],
        check=True,
    )
    subprocess.run(
        ["g++", "-std=c++11", "-O2", "-I", str(REF),
         str(HERE / "distort_point.cpp"), str(REF / "lens.cpp"), str(REF / "image.cpp"),
         "-o", str(BUILD / "distort_point")],
        check=True,
    )
    subprocess.run(
        ["magick", str(REF / "examples" / "input.png"),
         "-colorspace", "Gray", "-depth", "8", str(BUILD / "input.pgm")],
        check=True, capture_output=True,
    )


def run_coordinate_check(case, tolerance, points):
    radial = case["radial"]
    tangential = case["tangential"]
    rows = []
    ok = True
    for (x, y) in points:
        cmd = [str(BUILD / "distort_point")] + [str(v) for v in radial] + \
              [str(v) for v in tangential] + [str(x), str(y)]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        cx, cy = (float(v) for v in result.stdout.split())
        ex, ey = undistort_point(radial, tangential, x, y)
        err = math.hypot(cx - ex, cy - ey)
        passed = err <= tolerance
        ok = ok and passed
        rows.append({
            "point": [x, y], "otrk_math": [cx, cy], "lean_formula": [ex, ey],
            "error": err, "pass": passed,
        })
    return ok, rows


def run_render(case):
    out_path = OUT / f"{case['id']}.pgm"
    args = [str(a) for a in case["args"]]
    args = [a.replace("{out}", str(out_path)).replace("{input_pgm}", str(BUILD / "input.pgm"))
            for a in args]
    subprocess.run([str(BUILD / "otrk_math")] + args, check=True)
    return out_path


def run_image_check(out_path, check):
    historical_png = REF / "examples" / check["historical"]
    tmp_pgm = BUILD / f"historical_{out_path.stem}.pgm"
    png_to_pgm(str(historical_png), str(tmp_pgm))
    w1, h1, fresh = parse_pgm(str(out_path))
    w2, h2, hist = parse_pgm(str(tmp_pgm))
    assert (w1, h1) == (w2, h2)
    n = w1 * h1
    nonzero = 0
    max_diff = 0
    sum_sq = 0
    for i in range(n):
        d = fresh[i] - hist[i]
        if d:
            ad = abs(d)
            nonzero += 1
            sum_sq += ad * ad
            max_diff = max(max_diff, ad)
    rmse = (sum_sq / n) ** 0.5
    within = nonzero <= check["max_nonzero_px"] and max_diff <= check["max_abs_diff"]
    return {
        "nonzero_px": nonzero, "pct": 100.0 * nonzero / n,
        "max_abs_diff": max_diff, "rmse": rmse, "within_tolerance": within,
    }


def main():
    fixtures = json.loads(FIXTURES_PATH.read_text())
    tolerance = fixtures["coordinate_tolerance"]
    points = [tuple(p) for p in fixtures["coordinate_check_points"]]

    print("=== building otrk_math + distort_point (pinned reference/opentrackio) ===")
    build()

    # Tallied separately by source: upstream (the nine README examples,
    # each with a historical image to compare against) vs. extension (this
    # repository's own cases 10-11, which have no historical image). Never
    # merged into one undifferentiated count -- that's the whole point of
    # keeping "what upstream published" and "what we added" distinguishable.
    tallies = {
        "upstream": {"coord_total": 0, "coord_failed": 0, "image_total": 0, "image_failed": 0},
        "extension": {"coord_total": 0, "coord_failed": 0, "image_total": 0, "image_failed": 0},
    }
    any_unexpected = False

    print()
    print(f"{'case':<5}{'source':<11}{'category':<22}{'coord':<8}{'image':<10}{'notes'}")
    print("-" * 90)

    for case in fixtures["cases"]:
        src = case["source"]
        coord_str = "-"
        image_str = "-"
        notes = ""

        if case.get("radial") is not None:
            ok, rows = run_coordinate_check(case, tolerance, points)
            tallies[src]["coord_total"] += len(rows)
            tallies[src]["coord_failed"] += sum(1 for r in rows if not r["pass"])
            coord_str = "PASS" if ok else "FAIL"
            if not ok:
                any_unexpected = True
                worst = max(r["error"] for r in rows)
                notes = f"coord err up to {worst:.3g} (tol {tolerance:.0e})"

        out_path = run_render(case)

        check = case.get("image_check")
        if check is None:
            image_str = "rendered"
            if src == "extension":
                notes = (notes + "; " if notes else "") + "no historical image (extension fixture)"
        else:
            tallies[src]["image_total"] += 1
            result = run_image_check(out_path, check)
            if result["within_tolerance"]:
                image_str = "MATCH" if result["nonzero_px"] == 0 else "OK*"
            else:
                image_str = "FAIL"
                tallies[src]["image_failed"] += 1
                any_unexpected = True
            notes = (notes + "; " if notes else "") + (
                f"{result['nonzero_px']}px ({result['pct']:.4f}%) "
                f"max|d|={result['max_abs_diff']} rmse={result['rmse']:.4f}"
            )
            if check.get("expected") and "EXPECTED DISCREPANCY" in check["expected"]:
                notes += " [documented expected discrepancy, see fixtures.json]"

        print(f"{case['id']:<5}{src:<11}{case['category']:<22}{coord_str:<8}{image_str:<10}{notes}")

    print("-" * 90)
    print()
    print("Results by source (never merged):")
    for src in ("upstream", "extension"):
        t = tallies[src]
        n_cases = sum(1 for c in fixtures["cases"] if c["source"] == src)
        print(f"  {src} ({n_cases} fixtures):")
        if t["coord_total"]:
            print(f"    coordinate checks (formally verified formula, tol={tolerance:.0e}): "
                  f"{t['coord_total'] - t['coord_failed']}/{t['coord_total']} passed")
        else:
            print("    coordinate checks: n/a (no distortion fixtures of this source)")
        if t["image_total"]:
            print(f"    image checks (rendering/rasterization, informational tolerance per fixture): "
                  f"{t['image_total'] - t['image_failed']}/{t['image_total']} within documented tolerance")
        else:
            print("    image checks: n/a (no historical image to compare against -- rendered only)")
    print()
    print("* 'OK*' = within documented tolerance but nonzero_px > 0 (sub-pixel rounding noise "
          "or, for case 08, the documented expected discrepancy) -- see "
          "docs/otrk-math-example-renders-cross-check.md.")

    if any_unexpected:
        print("\nUNEXPECTED result(s) above -- see 'FAIL' rows.")
        sys.exit(1)
    print("\nAll coordinate checks passed; all image checks within documented tolerance.")


if __name__ == "__main__":
    main()
