# SQ-CV-06 Extension: `cv2.projectPoints` vs. Upstream `lens.cpp`

Follow-up to [`tangential-units-cross-check.md`](tangential-units-cross-check.md).
That investigation found the published tangential conversion (`q1=p1/F²`)
dimensionally inconsistent and derived `q1=p1/F` independently, then
confirmed it with one hand-picked numeric example run against the
unmodified `reference/opentrackio/lens.cpp`. This extends that single
example into a systematic comparison against the **actual, compiled OpenCV
C++ implementation** (`cv::projectPoints`, called through its Python
bindings — not a reimplementation of OpenCV's formula), across multiple
focal lengths, independently-nonzero `p1`/`p2`, and asymmetric off-axis
points, and with both the published and corrected conversions evaluated
side by side.

As instructed: **no proof file, specification, or upstream code was
modified**, and `docs/specification-questions.md`'s SQ-CV-06 status is
unchanged. This is evidence-gathering only; §4 gives an assessment, not a
decision.

## 1. Why `projectPoints`, not `undistortPoints`

`battery-tester/opencv_cross_check/README.md` already explains why it
deliberately avoids real `cv2`: `cv2.undistortPoints` solves the *inverse*
problem by numerical iteration, which would compare our closed-form forward
model against an unrelated iterative solver. `cv2.projectPoints` is the
*forward* direction — the actual closed-form Brown-Conrady distortion
formula OpenCV applies when projecting a calibrated 3D point to a distorted
pixel — i.e. exactly the computation the SMPTE conversion paper and
`lens.cpp`'s `Brown_Conrady_UD` model both describe. Using it sidesteps that
objection entirely: this is now a genuine third-party, industry-standard,
independently-maintained reference implementation, not a hand-rolled port.

## 2. Setup

Real OpenCV (`opencv-python-headless==5.1.0.95`, i.e. the actual compiled
`cv::projectPoints` under Python bindings) was installed into an isolated
venv, pinned in
`battery-tester/otrk_math_cross_check/projectpoints_sweep/requirements.txt`.

**Isolating pure distortion math.** `cv2.projectPoints` is called with an
**identity camera matrix** (`fx=fy=1, cx=cy=0`) and a 3D point `(x', y', 1)`
in the camera frame (`rvec=tvec=0`), so the returned "pixel" coordinates are
exactly OpenCV's normalised distorted coordinates `(x'', y'')` — no
resolution/sensor-size bookkeeping is mixed in, and the result is
independent of `F` by construction (letting a single ground-truth call be
reused at every focal length by simple rescaling, `x_D = F·x''`, with zero
risk of silently baking in the formula under test).

**`lens.cpp` side.** A small C++ driver
(`battery-tester/otrk_math_cross_check/projectpoints_sweep/lens_cpp_driver.cpp`)
`#include`s `lens.h` and links directly against the unmodified
`reference/opentrackio/lens.cpp` / `image.cpp`. For each case it calls
`lens::distort()` twice: once with the **published** conversion
(`h1=p1/F², h2=p2/F²`, `l1=k1/F², l3=k2/F⁴, l5=k3/F⁶`) and once with the
**corrected** one (`h1=p1/F, h2=p2/F`, same radial — SQ-CV-06 is only about
the additive tangential term, not the multiplicative radial one, see
`tangential-units-cross-check.md` §4).

**Test matrix** (`gen_cases.py`, 80 cases total):

| Axis | Values |
|---|---|
| Focal length `F` (mm) | 4.8 (the `otrk_math` CLI default), 10, 25, 50, 85 |
| `(p1, p2)` pairs | `(0.0040, -0.0020)`, `(-0.0025, 0.0060)` — opposite signs and different magnitudes from each other, so a `p1↔p2` mixup would show up as a wrong-sign/wrong-magnitude error, not cancel out |
| Radial `(k1,k2,k3)` | `(0,0,0)` (isolates tangential) and `(0.015,-0.004,0.0008)` (checks the tangential conversion still holds with radial active, since `lens.cpp` sums both in one return statement) |
| Normalised points `(x',y')` | `(0.30,-0.15)`, `(-0.20,0.35)`, `(0.45,0.10)`, `(-0.38,-0.22)` — all off-axis, asymmetric (`x'≠y'`, neither zero), mixed signs |

A third script (`compare.py`) joins the two CSVs and computes errors — pure
arithmetic, no distortion formula of its own.

## 3. Results

```
80 cases (5 focal lengths, 2 tangential pairs, 2 radial sets, 4 points)

naive       max |error| = 0.29232710 mm   mean |error| = 0.06875314 mm   min |error| = 0.0033255467 mm
corrected   max |error| = 0.00006226 mm   mean |error| = 0.00001646 mm   min |error| = 0.0000000000 mm
```

Every single one of the 80 cases: the **corrected** (`/F`) conversion
reproduces real OpenCV's forward-distortion output to within 6×10⁻⁵ mm —
consistent with `lens.cpp` storing coefficients and coordinates in 32-bit
`float` (`lens.h:69-75`), not a residual modeling error. The **published**
(`/F²`) conversion is wrong in *every* case, by as much as 0.29 mm at the
longest focal length tested — large relative to typical screen/sensor
scales (`otrk_math`'s default sensor is 9.6×5.4 mm).

Worst five cases for the published conversion (all at `F=85mm`, the longest
focal length tested — consistent with the error growing with `F`, see §3.1):

```
 id      F       p1       p2      k1      k2       k3     x'     y' |  err_naive err_corrected
 78  85.00  -0.0025   0.0060  0.0150 -0.0040  0.00080   0.45   0.10 |   0.292327   0.000007077
 74  85.00  -0.0025   0.0060  0.0000  0.0000  0.00000   0.45   0.10 |   0.292321   0.000003750
 77  85.00  -0.0025   0.0060  0.0150 -0.0040  0.00080  -0.20   0.35 |   0.217630   0.000030820
 73  85.00  -0.0025   0.0060  0.0000  0.0000  0.00000  -0.20   0.35 |   0.217613   0.000025769
 79  85.00  -0.0025   0.0060  0.0150 -0.0040  0.00080  -0.38  -0.22 |   0.208909   0.000026154
```

The nearly-identical error with and without radial distortion active (rows
73 vs. 77, 74 vs. 78) confirms radial and tangential errors don't couple —
exactly as expected, since only the tangential coefficients differ between
the two variants.

### 3.1 The error matches the predicted mechanism exactly, not just in sign

`tangential-units-cross-check.md` §4 identified the missing term precisely:
the published conversion omits one factor of `F` from the OpenCV-side
displacement before equating it to the OpenTrackIO-side one. Carrying that
through algebraically for the x-component (with `p2=0` for clarity):

```
Δτ_x = 2·(h1_naive − h1_corrected)·x_U·y_U
      = 2·(p1/F² − p1/F)·(F·x')·(F·y')
      = 2·p1·x'·y'·(1 − F)
```

i.e. the published-conversion error should scale with `(1−F)`, not simply
`F` — an easy prediction to get subtly wrong by one additive constant, and
exactly the kind of detail a real numeric sweep (rather than a single
example) can catch. Checked directly:

```
err_naive / F               err_naive / (F-1)
F= 4.80   0.00160295         0.00202479
F=10.00   0.00182222         0.00202469
F=25.00   0.00194345         0.00202442
F=50.00   0.00198403         0.00202452
F=85.00   0.00200072         0.00202454
```

`err_naive/(F−1)` is constant to 5 significant figures across a focal-length
range spanning more than 17× (4.8mm to 85mm) — not merely "the same order of
magnitude," but the *exact* algebraic form derived independently in the
companion document, reproduced by the real compiled OpenCV engine and the
real, unmodified `lens.cpp`. This rules out coincidence as an explanation for
the agreement.

## 4. Assessment: is this sufficient to resolve SQ-CV-06?

**On the mathematics, yes, unambiguously.** SQ-CV-06's own text names two
paths to resolution: "an erratum/clarification from the paper's authors, or
independent confirmation against a reference implementation (e.g. rendering
a lens with tangential distortion ... and checking which pixel model ...
matches ground truth)." This is exactly that second path, now carried out:
a genuine, independently-maintained, industry-standard implementation
(`cv::projectPoints`, not written by this repository or by the SMPTE RIS
working group) agrees with the corrected (`/F`) conversion to floating-point
precision, across 80 cases spanning a realistic range of focal lengths,
independently-signed/scaled tangential coefficients, simultaneous radial
distortion, and asymmetric off-axis points — with the residual error on the
published conversion matching the predicted `(1−F)` scaling to 5 significant
figures. There is no remaining room for "maybe the physics works out
differently in some regime this hasn't tested" within the domain exercised
here.

**On the standards question, not by itself.** Two caveats this evidence
cannot remove:

1. `lens.cpp` itself has no opinion — it never implements the OpenCV
   conversion at all (confirmed in `reference-index-otrk-math.md` §3: "Not
   implemented in code at all"). This test shows that *parameters produced
   by the corrected formula*, fed into `lens.cpp`'s distortion function,
   agree with real OpenCV. It is not testimony from TrackMen/Pixotope that
   they endorse `/F` over `/F²` — they never had to choose, because their
   tool doesn't do the conversion.
2. The published OpenLensIO spec and the OpenCV conversion paper are still
   the documents implementers will read and follow. If the SMPTE RIS working
   group's position is "the spec says `/F²` and that's what's load-bearing
   for interop, physics notwithstanding" (unlikely, but not something this
   evidence can rule out), then downstream implementations following the
   spec-as-written would still need `/F²` to interoperate with each other,
   even though it disagrees with OpenCV. Only an erratum or clarification
   from the SMPTE RIS working group (SQ-CV-06) can settle that.

Recommendation (not acted on, per instructions): this is strong enough
evidence to attach to the outstanding erratum request as independent
confirmation, and to consider upgrading SQ-CV-06's internal confidence
language even before a clarification arrives — but the formal status change
and any proof merge are left for the user to decide, as instructed.

## 5. Reproducing this

All driver files, the exact test vectors (`cases.txt`), and the raw captured
outputs (`groundtruth.csv`, `lens_cpp_results.csv`, `results.txt`) are
preserved at `battery-tester/otrk_math_cross_check/projectpoints_sweep/` —
see that directory's README for the full file list and both the one-command
(`./run.sh`) and manual reproduction steps. Re-verified to reproduce
`results.txt` exactly from a fresh venv built only from that directory's
`requirements.txt` immediately before being committed.
