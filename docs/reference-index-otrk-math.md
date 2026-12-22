# Reference Index: `otrk_math` (futureuniverse/opentrackio)

Discovery index for the vendored reference clone at [`reference/opentrackio/`](../reference/opentrackio)
(gitignored; see [`reference/README.md`](../reference/README.md) for the pinned commit and
re-clone command). This is **indexing only** — no changes were made to our existing
proofs, no tests were added, and nothing in the clone was modified.

- Upstream: https://bitbucket.org/futureuniverse/opentrackio.git
- Pinned commit: `cb7900ee47fa2af1b381a18018a9b8faeadfa017` ("Parentheses and minf/maxf
  fix", 2025-08-26)
- Author (manuscript + code): Hendrik Fehlis, TrackMen GmbH / Pixotope
  (`hendrik.fehlis@pixotope.com`)
- License: BSD-style, Copyright SMPTE (`reference/opentrackio/LICENSE.txt`)
- Indexed: 2026-12-22

This is a **different project** from the SMPTE "Conversion of OpenCV to OpenTrackIO"
paper our `opencv_opentrackio_proofs/` formalizes (`docs/OpenCV_to_OpenTrackIO.pdf`).
It covers substantially more ground: the full 3D world→pixel pipeline (camera pose,
projection, rasterization), not just the 2D distortion-coefficient conversion — see
"Overlap" below for exactly where the two intersect.

---

## 1. Repository structure

Small, dependency-free C++11 project (no external libraries besides the standard
library) plus one LaTeX/LyX manuscript.

| Path | Purpose |
|---|---|
| [`doc/OpenTrackIO_Mathematics.tex`](../reference/opentrackio/doc/OpenTrackIO_Mathematics.tex) (980 lines), `.lyx`, `.pdf` | The mathematical manuscript — see §2 |
| [`algebra.h`](../reference/opentrackio/algebra.h) (513 lines) | `vec2`/`vec3`/`vec4`/`ivec2`, `quaternion`, `pose` (rotation+translation) and composition/inversion |
| [`lens.h`](../reference/opentrackio/lens.h) / [`lens.cpp`](../reference/opentrackio/lens.cpp) (105 + 96 lines) | `camera` (rasterize/unrasterize), `lens` (project, distort, distort_image) — the Brown-Conrady model and the M1–M8 pipeline glue |
| [`image.h`](../reference/opentrackio/image.h) / [`image.cpp`](../reference/opentrackio/image.cpp) (119 + 367 lines) | PGM-format grayscale image buffer, rasterized drawing primitives (lines, triangles, tetragons, interpolated pixel get/add) — rendering support, no OpenTrackIO-specific math |
| [`arg_parser.h`](../reference/opentrackio/arg_parser.h) / `.cpp` (44 + 86 lines) | Minimal CLI keyword/parameter parser with abbreviation matching |
| [`main.cpp`](../reference/opentrackio/main.cpp) (493 lines) | CLI entry point: builds a `lens`/`camera`/`pose` from arguments, renders a checkerboard, image file, or 3D grid+cuboid scene, and runs `lens::distort_image` |
| [`examples/`](../reference/opentrackio/examples) | 9 input/output PNGs referenced by the README's worked examples, plus `create_examples.sh` |
| [`CMakeLists.txt`](../reference/opentrackio/CMakeLists.txt), `otrk_math.pro` | CMake and qmake (no Qt dependency) build files |

Total source: ~2,800 lines (C++) + 980 lines (manuscript).

---

## 2. Manuscript structure, equations, conventions

`doc/OpenTrackIO_Mathematics.tex` ("OpenTrackIO Mathematics", 2025-08-20). Defines the
world→pixel mapping as a composition of 8 named frame-to-frame maps:

| Map | Frames | Section (line) | Meaning |
|---|---|---|---|
| `M1` | W→C | Camera Pose (L67) | world → camera frame (pose inverse) |
| `M2` | C→P | Perspective Projection (L255) | pinhole projection by focal length `f` |
| `M3` | P→U | Distortion Offset (L340) | subtract distortion-center `c` |
| `M4` | U→D | Lens Distortion (L368) | Brown-Conrady distort; `M4⁻¹`: D→U, undistort |
| `M5` | D→Q | Reverse Distortion Offset (L443) | add `c` back |
| `M6` | Q→S | Perspective Offset (L499) | add perspective/projection offset `s` |
| `M7` | S→N | Normalization (L560) | mm → unit square `[0,1]²` |
| `M8` | N→R | Rasterization (L599) | unit square → pixel coordinates |

`M = M8∘M7∘M6∘M5∘M4∘M3∘M2∘M1` (L52-57).

Key equations:
- Euler-angle pose composition, pan(z)/tilt(x)/roll(y), −90° axis realignment,
  entrance-pupil translation: L139-203 (matrix form), L227-252 (quaternion form).
- Perspective projection `x_P = f·x_C/z_C`: L268-282 (Cartesian), L287-317 (homogeneous
  3×4 matrix form).
- Brown-Conrady radial `ϱ` and tangential `τ`, and the `M4`/`M4⁻¹` coefficient-swap
  convention (odd λ = numerator, even λ = denominator): L370-441.
- Folded vs. unfolded perspective-offset pipeline (`ĉ = c+s`): L499-558, L591-598.
- Overscan, defined rigorously as a set-containment minimization over `M3`–`M6`:
  L622-761.
- JSON encoding excerpt mapping manuscript symbols to OpenTrackIO field names
  (`pinholeFocalLength`, `distortionOffset`, `distortion[].model/radial/tangential`,
  `projectionOffset`, `distortionOverscanMax`/`undistortionOverscanMax`): L763-882.
- OpenCV → OpenTrackIO parameter conversion (focal length, principal point →
  projection offset, radial/tangential coefficient scaling by powers of `f`):
  L885-980.

**Notation**: `(x_F, y_F)` = coordinates in frame `F`; OpenCV-side quantities get a bar
(`f̄_x` vs. `f`) throughout §"Conversion From OpenCV Parameters" to disambiguate from
same-named OpenTrackIO quantities.

**Likely manuscript typo** (see §5): L230-232 states the rotation quaternion has
`Re(q) = sin(α/2)`, `Im(q) = cos(α/2)·a` — sin/cos are swapped relative to the standard
convention and relative to the code (`algebra.h:444-449` uses `cos` for the real part).

---

## 3. Manuscript ↔ C++ correspondence

| Equation | Code |
|---|---|
| `M1`, pose composition/inversion (L130-138, L188-203) | `pose::compose`, `pose::inverted`, `rotation_quaternion` — [`algebra.h:444-512`](../reference/opentrackio/algebra.h#L444-L512); assembled per-`transform` arg and the flange→entrance-pupil / axis-realignment steps in [`main.cpp:370-382`](../reference/opentrackio/main.cpp#L370-L382) and [`main.cpp:456-468`](../reference/opentrackio/main.cpp#L456-L468) |
| `M2`, `x_P = f·x_C/z_C` (L268-282) | `lens::project` — [`lens.h:85-96`](../reference/opentrackio/lens.h#L85-L96) |
| `M7∘M8` combined (sensor mm ↔ pixel, L560-621) | `camera::rasterize` / `camera::unrasterize` — [`lens.h:33-44`](../reference/opentrackio/lens.h#L33-L44) (these fold normalization and rasterization into one step; no separate `[0,1]²` stage exists in code) |
| `M3∘M4∘M5` combined, radial `ϱ` + tangential `τ` (L368-441) | `lens::distort` — [`lens.cpp:9-32`](../reference/opentrackio/lens.cpp#L9-L32); `f` (L25-26) = `ϱ`, `t` (L28-29) = `τ`-pair, `u * f + t + distort_offset` = `M5∘M4∘M3` (L30) |
| `M6`, unfolded perspective offset (L499-523) | Applied separately in `lens::distort_image`, not folded into `lens::distort`'s offset — DU branch subtracts it *before* calling `distort` ([`lens.cpp:49-52`](../reference/opentrackio/lens.cpp#L49-L52)), UD branch adds it back *after* ([`lens.cpp:71-74`](../reference/opentrackio/lens.cpp#L71-L74)) |
| `M4` vs `M4⁻¹` coefficient-set swap (L370-376) | `lens::distort_model` enum (`Brown_Conrady_DU`/`Brown_Conrady_UD`) selects which coefficient vector (`k,g` vs `l,h`) is loaded into `radial_distort`/`tangential_distort` before the *same* `lens::distort` formula runs — [`lens.h:59-74`](../reference/opentrackio/lens.h#L59-L74), dispatch in [`lens.cpp:40-94`](../reference/opentrackio/lens.cpp#L40-L94) |
| Overscan (L622-696) | `overscan` CLI parameter scales `in_sensor`/`in_res` relative to `out_sensor`/`out_res` — [`main.cpp:445-448`](../reference/opentrackio/main.cpp#L445-L448); the rigorous min-`σ` definition (L702-761) is **not** computed by the code — the user supplies `overscan` directly, it is not derived from calibration data |
| OpenCV conversion (L885-980) | Not implemented in code at all — the manuscript section has no corresponding C++; `otrk_math` only consumes already-OpenTrackIO-native parameters via its CLI |

---

## 4. Build requirements, simulator capabilities, example inputs

**Build**: CMake ≥3.5 or qmake, C++11, no external dependencies.
`cmake . && make` or `qmake otrk_math.pro && make` → `otrk_math` executable
([`CMakeLists.txt`](../reference/opentrackio/CMakeLists.txt)).

**Capabilities** (`otrk_math help` — [`main.cpp:286-324`](../reference/opentrackio/main.cpp#L286-L324)):
- Render a 2D checkerboard, read a PGM input image, or render a simple textured-floor
  3D scene (grid + cuboids, no backface culling by default, anti-aliased edges).
- Apply Brown-Conrady distortion/undistortion (`model`, `radial`, `tangential`,
  `distort_offset`, `perspective_offset`, `focal_length`, `entrance_pupil_distance`).
- `overscan` to avoid unfilled border pixels.
- Any number of composed `transform` (position + pan/tilt/roll) arguments, matching
  OpenTrackIO's transform-list semantics.
- Image I/O limited to uncompressed grayscale PGM (Netpbm); README suggests
  `pamarith -difference` for cross-implementation diffing.

**Update:** these nine examples have since been reproduced from the pinned
binary, registered as proper fixtures in a battery-tester-style runner
(`battery-tester/otrk_math_cross_check/example_renders/run.py`, following
the same convention as `opencv_cross_check/`/`semantic_oracle/`), and
checked at two separate layers: a coordinate-level check of the real
`lens::distort()` against the proven Lean distortion formula (tight
tolerance, the only formally verified layer), and a full-image comparison
against the historical committed PNGs (informational only). Eight of nine
image comparisons match to within one gray level (sub-pixel
floating-point rounding noise, not a behavioral change); one (case 08)
shows a small, localized, but real discrepancy, explained there and given
its own documented tolerance. Two further fixtures (10, 11), **not from
upstream**, were added to exercise nonzero tangential coefficients, which
none of the nine upstream examples does. See
`docs/otrk-math-example-renders-cross-check.md` for the full writeup.
That investigation also maps each case
against existing Lean proofs (§5 below already covers the lens-distortion
overlap; the new doc extends this case-by-case).

**Example invocations** (README, each with a rendered PNG in `examples/`):
```
otrk_math out_file 01.pgm                                              # checkerboard
otrk_math out_file 02.pgm radial -0.01 0 0 0 0 0                       # pincushion
otrk_math out_file 03.pgm radial 0.01 0 0 0 0 0                        # barrel
otrk_math out_file 04.pgm radial 0.01 0 0 0 0 0 overscan 1.5
otrk_math out_file 05.pgm radial 0.01 0 0 0 0 0 model u-d               # U-D variant
otrk_math out_file 06.pgm in_file input.pgm radial 0.01 0 0 0 0 0
otrk_math out_file 07.pgm transform 0.5 -2 1 0 0 0                     # 3D scene
otrk_math out_file 08.pgm transform 0.5 -2 1 0 0 0 cuboid 1.5 2.5 0.7 2.7 0 0.6
otrk_math out_file 09.pgm transform 0.5 -2 1 -10 -30 20 cuboid 1.5 2.5 0.7 2.7 0 0.6
```
Defaults: 2/3" sensor (9.6×5.4mm), 1920×1080, focal length 4.8mm (90° horizontal FOV)
— [`main.cpp:276-282`](../reference/opentrackio/main.cpp#L276-L282).

---

## 5. Overlap with our existing proofs

| Our proof | Overlap with `otrk_math` |
|---|---|
| `openlensio_semantics/DistortionModel.lean` `undistortX`/`undistortY` (D→U, `k1-k6`/`p1,p2`) | **Three-way formula agreement.** Manuscript `τ(μ1,μ2,v,w) = 2μ1vw + μ2(3v²+w²)` (tex L415) algebraically equals our `2·p1·εx·εy + p2·(r²+2εx²)` (`DistortionModel.lean:31`) since `3v²+w² = r²+2v²`; `lens.cpp:28-29` implements the identical pairing with the identical odd/even radial-coefficient split (`rad.at(0),rad.at(2),rad.at(4)` numerator / `rad.at(1),rad.at(3),rad.at(5)` denominator, matching `RadialPolynomial.lean:38-41`) |
| `openlensio_semantics` SQ-OL-06 (`docs/specification-questions.md:58-66`, resolved via `distortion_center_translation_commutes`) — radius for the tangential term must be computed from the point *after* subtracting both distortion-center (`ΔC`) and perspective/principal-point offset (`ΔP`) | **Confirms the resolution independently.** For the DU (undistortion) direction, `lens.cpp` subtracts `perspective_offset` *before* calling `distort` ([`lens.cpp:49-52`](../reference/opentrackio/lens.cpp#L49-L52)), which itself subtracts `distort_offset` before computing `r` ([`lens.cpp:19-23`](../reference/opentrackio/lens.cpp#L19-L23)) — i.e. `r` is computed from `d − ΔC − ΔP` exactly as our proof assumes. (Algebraic equivalence of this "unfolded" application order with the manuscript's "folded" `ĉ = c+s` form is shown directly in the manuscript, L540-558.) |
| `opencv_opentrackio_proofs/DistortionConversion.lean` (`radial_distortion_conversion`, `tangential_q1_conversion`/`tangential_q2_conversion`, `whole_*_iff`) | **Same conversion, different source document and variable names.** Our proof's `F` = manuscript's `f` (focal length); our `k`/`l` and `p1,p2`/`q1,q2` = manuscript's `k̄`/`l` and `p̄1,p̄2`/`h1,h2`. Manuscript derivation at tex L943-969 reaches the identical `l = k̄/f^(2n)`, `h1 = p̄1/f²`, `h2 = p̄2/f²` forms as `DistortionConversion.lean:33-82`, but is a **separate derivation from a different named source** than our proof's cited paper ("Conversion of OpenCV to OpenTrackIO (OpenLensIO) lens calibration parameters", SMPTE RIS) — worth checking whether the two documents are the same SMPTE text or independently-authored and merely convergent (§6) |
| *(none — new territory)* `M1`/`M2`/`M7`/`M8`: camera pose (quaternion composition, Euler angle convention), perspective projection, normalization, rasterization, overscan | Not covered by any existing proof in this repository. All current Lean work is scoped to the 2D lens-distortion coefficient math (`M3`–`M5`) and the parser; the 3D world→camera→pixel pipeline and overscan have no formal counterpart here yet |
| `battery-tester/` differential harness (Python/C++/Lean adapters over JSON fixtures) | Different C++ reference entirely (Mo-Sys, per `battery-tester/README.md`) — `otrk_math` is not currently wired into the battery-tester and uses PGM image diffing rather than field-by-field JSON comparison, so cross-checking it would need a new adapter, not a fixture change |

---

## 6. Potential mathematical discrepancies worth investigating later

Flagged only — **not resolved or acted on** in this pass. All four items
below were later investigated in detail — see the "Follow-up" note under
each, and `docs/otrk-math-remaining-findings.md` for the consolidated
write-up (items 2's tangential half was investigated separately and first,
in `docs/tangential-units-cross-check.md` / `docs/opencv-projectpoints-cross-check.md`).

1. **Rotation-quaternion real/imaginary parts look swapped in the manuscript text.**
   `doc/OpenTrackIO_Mathematics.tex:230-232` states `Re(q) = sin(α/2)`,
   `Im(q) = cos(α/2)·a` for a rotation by angle `α` around unit axis `a`. The standard
   convention (and `algebra.h:444-449`'s `rotation_quaternion`) is the opposite:
   `Re(q) = cos(α/2)`, `Im(q) = sin(α/2)·a`. Likely a manuscript typo, not a code bug —
   but worth a second look since it is adjacent to the pan/tilt/roll composition order
   that our proofs don't currently cover at all.

   **Follow-up:** confirmed a documentation-only typo — the code is correct,
   standard, and self-consistent (right-hand rule, norm preservation,
   composition homomorphism all verified numerically), and literally
   following the manuscript's swapped convention at `θ=60°` produces exactly
   a `120°` rotation instead, not a vague "different" one. See
   `docs/otrk-math-remaining-findings.md` §1 and
   `battery-tester/otrk_math_cross_check/quaternion_and_inverse_gap/`.

2. **Two apparently-independent derivations of the same OpenCV→OpenTrackIO distortion
   conversion.** The manuscript (§"Conversion From OpenCV Parameters", tex L885-980,
   authored by Hendrik Fehlis / TrackMen) reaches the same `l = k̄/f^(2n)`,
   `h = p̄/f²` results as our `opencv_opentrackio_proofs/DistortionConversion.lean`,
   which is formalized from a differently-titled SMPTE source
   (`docs/OpenCV_to_OpenTrackIO.pdf`, see `docs/proof-map.md`). Worth checking whether
   these are the same underlying SMPTE document (in which case this is one source, not
   independent corroboration) and, if genuinely independent, whether they agree on the
   **principal-point** conversion too — our proof's `PrincipalPointConversion.lean`
   found and fixed a sign/centering bug in an earlier draft of the SMPTE formula
   (`buggy_principal_point_conversion_inconsistent`, `docs/proof-map.md`); the
   manuscript's own principal-point conversion (tex L917-933) should be checked against
   that corrected form, not the buggy one.

   **Follow-up (principal-point half):** confirmed agreement, not a
   discrepancy — the manuscript's formula, our corrected theorem, and the
   official conversion paper's corrected-2025-09-02 formula all agree to
   float precision, and a new, standalone Lean theorem
   (`investigations/otrk_manuscript_cross_check/PrincipalPointIdentity.lean`)
   proves the exact (all-real-numbers) version of the same fact. See
   `docs/otrk-math-remaining-findings.md` §2 and
   `battery-tester/otrk_math_cross_check/principal_point_numeric/`.

   **Follow-up (tangential half, investigated first):** confirmed the
   opposite — the manuscript's tangential conversion is dimensionally wrong
   in the same way the official conversion paper is, both inheriting it from
   the published OpenLensIO spec's own units statement. See
   `docs/tangential-units-cross-check.md` and
   `docs/opencv-projectpoints-cross-check.md` (independent confirmation
   against real, compiled OpenCV), plus `SQ-CV-06`.

3. **Overscan is a user-supplied scalar here, not a derived bound.** The manuscript
   defines `σ_D`, `σ_U` rigorously as minimal set-containment factors (tex L702-761),
   but `otrk_math`'s `overscan` CLI parameter (`main.cpp:445-448`) is simply applied
   uniformly to sensor size and resolution — the program never computes the rigorous
   minimum itself. Not a discrepancy in the code (it doesn't claim to compute it), but
   a gap if this repo is ever used to validate an overscan-bound claim.

   **Follow-up:** re-reading the OpenLensIO spec's actual overscan equations
   (Eq 4, 8, 10, 15) pins down `SQ-OL-02`'s "asymmetric" description more
   precisely than before — most likely a copy/paste slip between Eq 8 and
   Eq 15, not a principled difference — but the manuscript's own `σ̄/σ̂`
   treatment answers a different, already-equivalent question and doesn't
   resolve it. No formalization attempted, consistent with `SQ-OL-02`'s
   existing deferral. See `docs/otrk-math-remaining-findings.md` §3 (status
   unchanged).

   **Second follow-up (deeper investigation):** the apparent Eq(8)/Eq(15)
   formula asymmetry is a notational artifact, not a mathematical
   inconsistency (proved — see below); separately, a genuine, numerically
   demonstrated ambiguity was found in Appendix A.1's overscan-computation
   recipe for the FOV form, which can leave real, substantial unfilled
   regions if misread. Two new standalone Lean theorems (still outside the
   audited proof suite; `SQ-OL-02`'s status still unchanged). See
   `docs/overscan-asymmetry-investigation.md`.

4. **`M4⁻¹` is explicitly only an approximation of the inverse of `M4`** (tex
   L433-434, "there is no closed-form expression of the inverse"), and the manuscript
   notes `σ_D` and `σ_U` can therefore differ (tex L753-756). This is consistent with
   — and may be useful context for — our own `docs/specification-questions.md` SQ-OL-07
   ("Invertibility and continuity of U", open) and the conditional/non-constructive
   left-inverse results in `docs/laps/nonconstructive-left-inverse/`.

   **Follow-up:** quantified numerically — the round-trip gap
   `M4⁻¹(M4(x))−x`, using the standard first-order series-inverse
   coefficients at realistic magnitudes, grows from `~7×10⁻⁸mm` near the
   optical axis to `~0.012mm` at the field edge. No new formalization (would
   duplicate `nonconstructive-left-inverse`'s existing scope); filed as
   supporting evidence for `SQ-OL-07` (status unchanged). See
   `docs/otrk-math-remaining-findings.md` §4 and
   `battery-tester/otrk_math_cross_check/quaternion_and_inverse_gap/`.
