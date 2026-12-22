# README-Example Renders

## What this checks

Reproduces the nine worked examples in `reference/opentrackio/README.md`
(each with a committed PNG in `reference/opentrackio/examples/`, generated
by upstream's own `examples/create_examples.sh`), plus two of this
repository's own extension fixtures (10, 11 — see "Coverage correction"
below), from the real, unmodified, pinned `otrk_math` binary, and runs two
separate kinds of check against each:

1. A **coordinate-level check** (distortion fixtures only): calls the
   real `lens::distort()` directly (`distort_point.cpp`, linked against
   the unmodified `reference/opentrackio/lens.cpp`) at a few sample
   points, compared against `lean_formula_port.py`'s transliteration of
   the already machine-checked `openlensio_semantics/DistortionModel.lean`
   + `RadialPolynomial.lean` theorems, at tight (`1e-6`) tolerance. **This
   is the only formally verified layer in this directory.**
2. A **full-image render comparison** against the historical committed
   PNG (upstream fixtures only — the two extension fixtures have no
   historical image, so their image step is a smoke check: the render
   must succeed). This additionally exercises rasterization,
   anti-aliasing, and (case 06) bilinear interpolation — none of which
   any proof in this repository covers. Pass/fail here is against a
   per-fixture tolerance drawn from the measured result of the original
   investigation (`docs/otrk-math-example-renders-cross-check.md`), not
   a correctness check.

This is the first check in `otrk_math_cross_check/` that exercises the
*whole* CLI/rendering pipeline (`main.cpp`'s argument parsing, image I/O,
and `image.cpp`'s rasterization) end to end, rather than linking a small
driver directly against one or two math functions — and, as of this
pass, the first in this subdirectory registered as a proper runner
(`run.py`, following the same convention as
`../../opencv_cross_check/run.py` and `../../semantic_oracle/run.py`)
rather than an ad hoc comparison script.

- **Findings doc**: `docs/otrk-math-example-renders-cross-check.md` (full
  provenance, per-case parameters, comparison metrics, case-by-case
  mapping to existing Lean proofs, and the integration/coverage
  corrections below).
- **Specification questions**: none newly opened. Touches the already-open
  `SQ-OL-02` (overscan, case 04) and the already-investigated quaternion
  convention (case 09) — see the findings doc.
- **Important caveat**: pixel agreement between a fresh render and the
  historical image is **reproducibility/differential evidence only** — it
  is not a proof of mathematical correctness of anything, and is not
  treated as one anywhere in this directory, `run.py`, or the findings
  doc. The coordinate-level check against the proven Lean formula is the
  only thing here that is correctness evidence, and even that is a
  point-sample cross-check, not a substitute for the theorems themselves.

## Coverage correction: upstream's examples don't exercise tangential distortion

Every upstream `radial ...` example (cases 02–06) leaves the tangential
coefficients at their CLI default, `(0, 0)` — none of the nine README
examples passes a nonzero `tangential` argument. An earlier pass of this
investigation described cases 02–06 as validated by the "same formula"
`openlensio_semantics/DistortionModel.lean` covers without being precise
about *which half* of that formula they actually exercise: only the
radial term (`radialTerm`/`R(r)`); the tangential term
(`2·p1·x·y + p2·(r²+2·x²)` etc.) is multiplied by zero in every upstream
case and is therefore never exercised by them at all. That claim has been
corrected throughout this directory and the findings doc.

To actually exercise the tangential term (and the general
radial-and-tangential case), this directory adds two fixtures **not
present upstream**, clearly labeled `"source": "extension"` in
`fixtures.json`:

- **Case 10** — `tangential 0.02 -0.01` (all radial coefficients zero):
  isolates the tangential term.
- **Case 11** — `radial 0.01 0 0 0 0 0 tangential 0.02 -0.01`: the general
  case, both terms nonzero together.

Both are covered by the same coordinate-level check as the radial cases
(same formula, nonzero `p1`/`p2` this time), and both pass at the same
`1e-6` tolerance (verified: see `expected_output.txt`). Neither has a
historical upstream image to compare against (they don't exist upstream),
so their image step renders for inspection only — see `run.py`'s report
for exactly what is and isn't checked for them.

## Why historical, not live, reference images

The nine images in `reference/opentrackio/examples/` were committed at
upstream commit `3b092ad` (2025-06-26 08:22:42 +0200), **three commits
before** the pinned commit `cb7900ee47fa2af1b381a18018a9b8faeadfa017`
(2025-08-26, "Parentheses and minf/maxf fix") that
`../../reference/README.md` pins. Two of those three intervening commits
touch rendering math:

- `3f8d11f` (2025-06-26 10:47, same day, *after* the images) adds
  frustum-culling early-returns to `image::draw_line`/`draw_triangle`.
- `cb7900e` itself fixes a genuine, non-compiling parenthesization bug in
  `camera::unrasterize` *and* separately refactors `camera::rasterize`'s
  arithmetic into an algebraically-equivalent but differently-rounded
  form (`v*(res/sens)+0.5*res` → `(v/sens+0.5)*res`).

None of this is a mathematical change to what `otrk_math` computes — see
the findings doc for why — but it does mean the historical images are not
expected to be bit-identical to a fresh render from the pinned commit, and
the comparison is designed to show *how* they differ, not just *whether*.

## Files

| File | Contents |
|---|---|
| `run.py` | **Registered runner.** Builds `otrk_math` + `distort_point`, runs every fixture's coordinate check and image check, reports PASS/FAIL/tolerance per fixture and aggregate totals, exits nonzero on any unexpected result |
| `run.sh` | Thin wrapper (`exec python3 run.py`), kept for the uniform `./run.sh` entry point every sibling check uses |
| `fixtures.json` | All eleven fixtures (nine upstream + two extensions), their CLI args, radial/tangential coefficients, and documented per-fixture image-check tolerances |
| `distort_point.cpp` | Generic coordinate-level driver: links against the unmodified `lens.cpp`, prints `lens::distort()`'s output for one point given on argv |
| `lean_formula_port.py` | Direct transliteration of `RadialPolynomial.lean`'s `radialTerm` and `DistortionModel.lean`'s `undistortX`/`undistortY` — ported for cross-checking, not a new derivation; does not replace those theorems |
| `compare_examples.py` | Pixel-exact PGM comparison helpers (`parse_pgm`, `png_to_pgm`), reused by `run.py`; also runnable standalone for ad hoc comparisons |
| `expected_output.txt` | Captured `run.py` output, re-verified from this committed location |

## Running

```sh
./run.sh
# or: python3 run.py
```

Needs `reference/opentrackio/` present — re-clone per
`../../../reference/README.md` if missing (pinned commit
`cb7900ee47fa2af1b381a18018a9b8faeadfa017`).

**Dependencies**: a C++11 compiler, Python 3 (stdlib only), and
[ImageMagick](https://imagemagick.org/) (`magick`) for PNG↔PGM conversion
— substituting for netpbm (`pngtopnm`/`ppmtopgm`/`pnmtopng`), which
upstream's own `create_examples.sh` uses and which was not installed on
the machine this was developed on. If netpbm is available,
`reference/opentrackio/examples/create_examples.sh ./otrk_math` can be run
directly instead for the nine upstream cases; it produces the same images
(verified: both tools losslessly decode/encode 8-bit and 1-bit grayscale
PNG/PGM, confirmed by case 01's exact match).

## Expected result

See `expected_output.txt` for the full `run.py` output. Summary:

| Case | Source | Category | Coordinate check | Image check |
|---|---|---|---|---|
| 01 | upstream | checkerboard | n/a | **MATCH** (exact, 0 px) |
| 02 | upstream | radial | **PASS** (3 pts, tol 1e-6) | OK* (136 px, max\|Δ\|=1) |
| 03 | upstream | radial | **PASS** | OK* (140 px, max\|Δ\|=1) |
| 04 | upstream | radial + overscan | **PASS** | OK* (234 px, max\|Δ\|=1) |
| 05 | upstream | radial, `model u-d` | **PASS** | OK* (130 px, max\|Δ\|=1) |
| 06 | upstream | radial, photographic input | **PASS** | OK* (19276 px, max\|Δ\|=1) |
| 07 | upstream | pose/projection | n/a | OK* (23 px, max\|Δ\|=1) |
| 08 | upstream | pose/projection + cuboid | n/a | **OK\* — documented expected discrepancy** (110 px, max\|Δ\|=**64**) |
| 09 | upstream | pose/projection + rotation | n/a | OK* (791 px, max\|Δ\|=1) |
| 10 | **extension** | tangential-only | **PASS** | rendered (no historical image) |
| 11 | **extension** | radial+tangential | **PASS** | rendered (no historical image) |

**Totals, by source (reported separately, never merged — see `run.py`'s
"Results by source" section)**:

| Source | Fixtures | Coordinate checks | Image checks |
|---|---|---|---|
| **Upstream** (01–09) | 9 | 15/15 passed (5 distortion fixtures × 3 points, tol `1e-6`) | 9/9 within documented per-fixture tolerance |
| **Extension** (10–11) | 2 | 6/6 passed (2 fixtures × 3 points, tol `1e-6`) | n/a — no historical image exists to compare against; rendered for inspection only |

Exit code 0.

Eight of nine upstream image checks differ from the historical image by
**at most one gray level**, on well under 1% of pixels — consistent with
harmless sub-pixel floating-point rounding noise from the
`rasterize`/`unrasterize` refactor described above, not a behavioral
change. Case 08 is the exception: a small (110-pixel, 0.005%) but locally
substantial (up to 64 of 255 levels) cluster at a single anti-aliased
cuboid-face edge — its fixture's tolerance (`max_nonzero_px: 150,
max_abs_diff: 70`) was set *from* this measured result, so `run.py`
reports it as within its documented, explained tolerance, not a surprise
failure. See the findings doc §3.2 for the full causal account (the
`rasterize` refactor, not the frustum-culling commit, is the one change
that explains it).

## Lean coverage (summary — see findings doc §4 for the full argument)

| Case | What it exercises | Formally verified (coordinate check) | Image render (unverified rasterization layer) |
|---|---|---|---|
| 01 | `M7`/`M8` only (sensor↔pixel rasterization, no distortion, no pose) | No coordinate check applies (no distortion coefficients) | Not covered by any proof — `M7`/`M8` has no Lean model |
| 02, 03 | **Radial-only** Brown-Conrady (`k1=∓0.01`, tangential `(0,0)`) | **Yes** — `undistortX`/`undistortY`, radial term only (tangential multiplied by zero) | Not covered |
| 04 | Same radial-only distortion + `overscan 1.5` | **Yes** (radial term only, as above) | Overscan itself not covered — `SQ-OL-02`, deferred |
| 05 | Same radial-only coefficients, `model u-d` | **Yes** — same formula/coefficients; `model` only selects which image-sampling loop direction `distort_image` runs, not a different formula (verified directly in `main.cpp`/`lens.cpp`) | Not covered |
| 06 | Same radial-only distortion, photographic `in_file` via bilinear interpolation | **Yes** (radial term only) | Bilinear sampling itself not part of the OpenLensIO lens model, not covered |
| 07 | 3D pose (`transform`) + projection + floor-grid rasterization, no distortion | n/a | Not covered — `M1`/`M2` pipeline has no Lean model |
| 08 | As 07, plus a cuboid (triangle rasterization) | n/a | Not covered; plus the floating-point-sensitivity case above |
| 09 | As 08, plus nonzero pan/tilt/roll (quaternion composition) | n/a | Not covered; connects to the already-investigated quaternion `sin`/`cos` convention typo (`docs/otrk-math-remaining-findings.md` §1) |
| **10** | **Tangential-only** (`p1=0.02, p2=-0.01`), radial `(0,...,0)` — **this repository's extension** | **Yes** — `undistortX`/`undistortY`, tangential term exercised for the first time in this directory | Not covered (and no historical image exists to compare against) |
| **11** | **Radial and tangential together** — **this repository's extension** | **Yes** — full formula, both terms nonzero | Not covered (and no historical image exists to compare against) |
