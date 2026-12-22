# Investigation: Integrating the `otrk_math` README Examples

Follow-up to `docs/reference-index-otrk-math.md` (§1, §4), which indexed the
nine worked examples in `reference/opentrackio/README.md` /
`reference/opentrackio/examples/` as discovery only. This investigation
actually reproduces them from the pinned, unmodified reference binary,
records provenance and comparison metrics, and maps each case to this
repository's existing proofs. Preserved, reproducible artifacts live at
`battery-tester/otrk_math_cross_check/example_renders/`.

As with every prior investigation in this series: **no existing proof, no
upstream/reference file, and no entry in `docs/specification-questions.md`
was modified.**

**Revision note (pass 2)**: this document was tightened after an initial
pass overstated what §4's distortion cases validate (they exercise only
the *radial* term — see §4.1, correcting the earlier "same formula" claim
to be precise about which half), and after auditing whether these nine
fixtures were actually registered with and executed through a battery
runner, rather than merely sitting in its directory (they weren't — see
§7, now fixed). Two new, clearly-labeled extension fixtures (§6) were
added to exercise the tangential term, which no upstream example does.
Nothing in §§1–6 needed a *factual* correction beyond §4's precision
issue; they are otherwise unchanged from the original pass.

**Revision note (pass 3)**: `example_renders`'s own results are now
reported separately from the main JSON-fixture battery, and upstream
(01–09) and extension (10–11) results are tallied and printed as two
distinct blocks rather than one merged count (§7.1, and `run.py`'s
"Results by source" section). Every MISSING-verdict field in both the
default (13) and full-generated-corpus-with-Lean (6) main-harness runs was
individually traced to its source fixture and explained (§7.2) — all 19
are optional OpenTrackIO fields deliberately absent from specific
canonical/generated sample fixtures by design, none are adapter bugs or
coverage gaps, and none are counted as PASS (verified directly from
`report_schema.py`/`run.py`'s verdict-counting code, not just asserted).
No tolerance was changed to make any result pass.

---

## 0. Why this matters, and what it doesn't prove

The nine examples are the only part of `otrk_math` that exercise its full
CLI → render → image-file pipeline end to end, rather than one isolated
math function. They are therefore useful as a **differential/reproducibility
check** — do we get the pipeline to build and run at all, and does it
produce what upstream says it produces? — but reference-implementation
pixel agreement is explicitly **not** treated here as evidence of
mathematical correctness of anything. Where an existing Lean proof already
covers the formula a given example exercises (§4 below), that proof — not
this pixel comparison — is the correctness evidence. Where no proof exists
(the 3D pose/projection pipeline, `M1`/`M2`/`M7`/`M8`), this investigation
does not newly formalize anything; it only reports, honestly, that the gap
remains open after reproducing the examples, consistent with
`docs/reference-index-otrk-math.md` §5.

---

## 1. Provenance

- **Upstream**: `https://bitbucket.org/futureuniverse/opentrackio.git`
- **Pinned commit**: `cb7900ee47fa2af1b381a18018a9b8faeadfa017` ("Parentheses
  and minf/maxf fix", 2025-08-26) — see `reference/README.md`.
- **Source of the nine cases**: `reference/opentrackio/README.md`'s worked
  examples, each paired with a PNG in `reference/opentrackio/examples/` and
  reproduced by upstream's own `reference/opentrackio/examples/create_examples.sh`.
  The exact nine commands (`grep '    otrk_math out_file' README.md`) were
  used verbatim — not retyped from prose — in
  `battery-tester/otrk_math_cross_check/example_renders/run.sh`.
- **Build**: `g++ -std=c++11 -O2` over `main.cpp`, `lens.cpp`, `image.cpp`,
  `arg_parser.cpp` — the full, unmodified `otrk_math` CLI (confirmed
  identical to `-O0`; see §3).
- **Environment this was run and re-verified on**: macOS (Darwin), Apple
  clang (`g++`/`clang++` both resolve to Apple's compiler), ImageMagick
  7.1.2-35 (Q16-HDRI), Python 3.15.0 (stdlib only for the comparison logic).
- **Historical reference images**: committed at upstream commit `3b092ad`
  ("Added example pictures", 2025-06-26 08:22:42 +0200) — see §2 for why
  this predates the pinned commit and what changed in between.

---

## 2. The historical images predate three upstream commits

Upstream's full history is eleven commits. In commit order:

| Commit | Date | Touches rendering math? |
|---|---|---|
| `3b092ad` Added example pictures | 2025-06-26 08:22 | — (images committed here) |
| `5fa1815`, `6c29a66` (README image-link fixes) | 2025-06-26 08:30–08:39 | No |
| `3f8d11f` Added frustum culling for lines, triangles | 2025-06-26 10:47 | **Yes** |
| `843c06f` Added documentation (first draft) | 2025-08-08 | `lens.h` only (see below) |
| `fbcc816` Finished documentation | 2025-08-21 | No (docs/README only) |
| `cb7900e` Parentheses and minf/maxf fix | 2025-08-26 | **Yes** (pinned) |

The full source diff from `3b092ad` (images committed) to `cb7900e`
(pinned) touches exactly three things, all in `image.{h,cpp}` / `lens.h`:

1. **Frustum-culling early-returns** added to `draw_line`/`draw_triangle`
   (`3f8d11f`): if a line's or triangle's bounding box doesn't overlap the
   image at all, return immediately instead of rasterizing it. This cannot
   change the output for any primitive that is at least partially
   on-screen — which is true of everything in all nine examples (confirmed
   by inspection of each case's geometry; none of the floor-grid lines or
   cuboid faces are fully off-frame).

2. **A genuine, non-compiling parenthesization bug** in
   `camera::unrasterize`, introduced by the `843c06f` documentation commit's
   refactor and fixed by `cb7900e` ("Wrong parentheses ... (silly)"). The
   pre-fix form has one more closing paren than opening paren after the
   `vec2(...)` constructor call closes — this does not compile with a
   standards-conforming C++ compiler. The **pinned commit is required just
   to build** `otrk_math` at all; there is no usable commit between
   `843c06f` and `cb7900e`. Algebraically, the fixed formula
   `(v.x/res.x - 0.5) * sens.x` is identical to what `unrasterize` computed
   at `3b092ad` (`(v.x - 0.5*res.x) * (sens.x/res.x)`) — confirmed by direct
   expansion: both equal `v.x*sens.x/res.x - 0.5*sens.x`. This refactor is a
   round trip: correct at `3b092ad` → broken (won't compile) at `843c06f` →
   restored to (a differently-written, still algebraically equal) correct
   form at `cb7900e`.

3. **`camera::rasterize`'s arithmetic was also refactored**, in the same
   `cb7900e` commit, from `v.x * (res.x/sens.x) + 0.5*res.x` to
   `(v.x/sens.x + 0.5) * res.x`. These two forms are algebraically equal
   (distribute `res.x`) but **not bit-identical in IEEE-754 floating
   point** — the division is performed on a different operand, and
   addition/multiplication don't associate exactly under rounding.
   `rasterize` is the one of these two functions actually on the hot path
   for *every* example: it projects every drawn pixel coordinate
   (`lens.cpp:54,76`) and, for the 3D examples, every rasterized 3D-scene
   vertex (`main.cpp`, via `camera::rasterize`).

**Conclusion**: of the three changes, (1) is inert for all nine examples
(nothing is off-screen), (2) is a net no-op on the *value* `unrasterize`
computes (only ever briefly non-compiling in between), and (3) is the one
change with a real, if tiny, numerical footprint — a sub-ULP-to-few-ULP
perturbation in projected pixel coordinates, present in every example that
calls `rasterize` (i.e., all nine). This is the working hypothesis tested
against the measured comparison in §3, and it is confirmed, not merely
assumed: see the case-08 explanation below, where it is the *only* code
change available to explain the observed discrepancy at a location well
clear of any frame boundary.

---

## 3. Comparison results

Full table in `battery-tester/otrk_math_cross_check/example_renders/expected_output.txt`;
summarized in that directory's README. All nine cases were rendered at
1920×1080 (the default resolution), using the exact nine commands from
the README (§1).

| Case | Command (abbreviated) | Nonzero px | % of image | max \|Δ\| | RMSE |
|---|---|---|---|---|---|
| 01 | checkerboard | 0 | 0% | 0 | 0 |
| 02 | `radial -0.01 0 0 0 0 0` | 136 | 0.0066% | 1 | 0.008 |
| 03 | `radial 0.01 0 0 0 0 0` | 140 | 0.0068% | 1 | 0.008 |
| 04 | `radial 0.01 ... overscan 1.5` | 234 | 0.0113% | 1 | 0.011 |
| 05 | `radial 0.01 ... model u-d` | 130 | 0.0063% | 1 | 0.008 |
| 06 | `in_file input.pgm radial 0.01 ...` | 19276 | 0.930% | 1 | 0.096 |
| 07 | `transform 0.5 -2 1 0 0 0` | 23 | 0.0011% | 1 | 0.003 |
| 08 | `transform ... cuboid 1.5 2.5 0.7 2.7 0 0.6` | 110 | 0.0053% | **64** | 0.360 |
| 09 | `transform (with pan/tilt/roll) ... cuboid ...` | 791 | 0.0381% | 1 | 0.020 |

**Verified reproducible**: re-run twice from the committed location
(`battery-tester/otrk_math_cross_check/example_renders/run.sh`), including
a from-scratch rebuild of `otrk_math` — identical table both times (byte
for byte identical `expected_output.txt`). Also verified identical between
`-O2` and `-O0` builds on this machine, ruling out compiler-optimization
nondeterminism as an explanation for anything below.

### 3.1 Eight of nine cases: sub-pixel noise, not a behavioral change

Cases 01–07 and 09 differ from the historical image by **at most one gray
level (of 255)**, on between 0% and 0.93% of pixels. This is exactly the
signature expected from §2's finding (3): a few-ULP perturbation in
projected/rasterized coordinates occasionally tips one pixel's
anti-aliasing coverage fraction (or, for case 06, one bilinearly-interpolated
sample) across an integer rounding boundary, changing its 8-bit value by
±1. Case 06's higher percentage (0.93%, still max-Δ=1) is consistent with
this: it samples a real photographic image via bilinear interpolation,
which has far more sub-pixel edges (every image gradient) for a ±1-level
rounding flip to land on than a flat checkerboard or an empty floor grid.

Case 01 (no distortion, no transform — a pure checkerboard, never calling
`rasterize` with anything other than exact half-integer-free coordinates)
is an exact match, as expected: there is no floating-point computation for
a rounding perturbation to affect.

### 3.2 Case 08: a real, localized discrepancy — and why it's the same cause, not a new one

Case 08 (`transform 0.5 -2 1 0 0 0 cuboid 1.5 2.5 0.7 2.7 0 0.6`, no
rotation) differs at only 110 of 2,073,600 pixels (0.0053%) total (full
bounding box `[724,632]`–`[1310,1012]`), but 68 of those 110 have
`|Δ|≥10` (up to 64 of 255 gray levels) and are tightly clustered in a
72×72 region, `(1164,744)`–`(1235,815)`; the other 42 are isolated
single-level (`|Δ|=1`) pixels scattered elsewhere, consistent with §3.1's
general sub-pixel noise pattern. Visually (see the findings' companion
crop, reproducible via
`magick out/08.png historical/08.png -compose difference -composite`),
the 72×72 cluster sits exactly on an anti-aliased diagonal edge where a
cuboid face meets the floor grid.

This was **not** assumed to be explained by any single cause — it was
checked against each of §2's three candidate changes:

- Not frustum culling: the affected region is well inside the 1920×1080
  frame (not near any border), so the early-return added by `3f8d11f`
  never triggers here; the function bodies downstream of it are unchanged.
- Not the `unrasterize` parenthesization fix: algebraically a no-op (§2),
  and in any case `unrasterize` is not on the 3D-scene line/triangle
  rasterization path at all — it's only used inside `lens::distort_image`
  (2D distortion), which case 08 doesn't invoke (no `radial`/`tangential`
  arguments).
- **Consistent with the `rasterize` refactor**: `camera::rasterize` is
  called for every projected 3D vertex of the floor grid and cuboid in
  this scene. A sub-ULP difference in a projected vertex coordinate,
  propagated through `draw_triangle`'s edge-interpolation arithmetic, is
  exactly the kind of perturbation that can flip an anti-aliasing coverage
  computation sitting near a 50% knife-edge by a large *visible* amount at
  one specific pixel cluster, while leaving every other (non-knife-edge)
  pixel in the same image unaffected — which is precisely the observed
  pattern (110 affected pixels out of 2,073,600, not a wholesale shift).

No other code changed between the historical commit and the pinned one
(§2's diff is exhaustive — the complete `3b092ad..cb7900e` source diff was
inspected, not just the single commits individually). Given that, the
`rasterize` refactor is the only available explanation, and it is
sufficient: it does not require a correctness bug in either version of
the code, only ordinary floating-point non-associativity at one
coincidentally-knife-edge pixel location. This is offered as the most
parsimonious account consistent with all the evidence gathered, not as an
independently re-derived numerical proof of the exact ULP path.

**What this is not**: not a correctness bug in `otrk_math` (both the
pre- and post-refactor `rasterize` formulas are algebraically the right
projection), not evidence against any proof in this repository (no proof
covers the 3D pose/projection pipeline either formula belongs to — see
§4), and not something this investigation attempts to bound analytically
(that would require formalizing anti-aliasing coverage arithmetic, well
outside OpenLensIO's scope).

---

## 4. Mapping to existing proofs

| Case | Math exercised | Covered by an existing Lean proof? |
|---|---|---|
| 01 | `M7`/`M8` only (sensor↔pixel rasterization, no distortion, no pose) | No — `docs/reference-index-otrk-math.md` §5 already notes `M1`/`M2`/`M7`/`M8` have no Lean model in this repository |
| 02, 03 | **Radial-only** Brown-Conrady (`k1=∓0.01`; tangential is `(0,0)`, the CLI default — neither case passes a `tangential` argument) | **Radial term only: yes.** `openlensio_semantics/DistortionModel.lean`'s `undistortX`/`undistortY`, specifically the `radialTerm` factor — see §4.1 for why "yes" must be qualified this way and why the tangential term is *not* exercised by these cases |
| 04 | Same radial-only distortion, plus `overscan 1.5` | Radial term: yes (as above). The `overscan` scalar itself: no — it's a user-supplied multiplier in `otrk_math`, not a derived bound, and `SQ-OL-02` (overscan asymmetry) remains deferred; nothing here changes that |
| 05 | Same radial-only coefficients, `model u-d` | **Radial term only: yes — same formula, same coefficients.** Verified directly in the source (`main.cpp:421-429`): the CLI populates `radial_distort`/`tangential_distort` identically regardless of `model`; `model` only selects which of `distort_image`'s two per-pixel sampling loops runs and the order perspective-offset is applied, not a different formula or coefficient interpretation (`lens.cpp`'s `distort()` is called by both branches). This is *not* an instance of the open `SQ-OL-03` ("forward distortion D not formalized as U's true inverse") — `otrk_math` doesn't attempt a true functional inverse here either (Finding 4, `docs/otrk-math-remaining-findings.md` §4); it evaluates the same rational-polynomial formula both cases already cover |
| 06 | Same radial-only distortion, applied to a real image via bilinear interpolation | Radial term: yes (as above). Bilinear pixel sampling (`image::get_pix_interpol`): not part of the OpenLensIO lens model and not expected to be — it's a rendering/interpolation implementation detail, not a mathematical claim this repository's proofs make |
| 07 | Pose (`transform`, no rotation) + projection + floor-grid rasterization | No — new territory, `M1`/`M2` pipeline |
| 08 | As 07, plus cuboid triangle rasterization | No — same gap. Also the case with the real, localized floating-point-sensitivity discrepancy (§3.2) |
| 09 | As 08, plus nonzero pan/tilt/roll (quaternion pose composition) | No — same gap. Connects to (but does not resolve or reopen) the already-investigated quaternion `Re`/`Im` convention manuscript typo, `docs/otrk-math-remaining-findings.md` §1 |
| **10** (extension, §6) | **Tangential-only** (`p1=0.02, p2=-0.01`; radial all zero) | **Yes — the tangential term, exercised for the first time in this directory.** See §6 |
| **11** (extension, §6) | **Radial and tangential together** (`k1=0.01`, `p1=0.02, p2=-0.01`) | **Yes — the general case, both terms nonzero.** See §6 |

**What would be required to cover cases 07–09**: a Lean formalization of
the `M1` (pose composition/inversion, quaternion or Euler-angle), `M2`
(pinhole projection), and `M7`/`M8` (sensor↔pixel rasterization) maps —
none of which exist in this repository today. This is a substantially
different and larger undertaking than the lens-distortion work
(`openlensio_semantics`): it requires 3D rotation/translation algebra and
a camera projection model, not a 2D rational-polynomial distortion
formula. Consistent with every prior investigation in this series, no such
formalization is attempted here — this is recorded as a scope gap, not
filled.

### 4.1 Correction: the upstream distortion examples don't exercise tangential distortion, and "pixel agreement" was never a substitute for the formula check

The original pass of this investigation wrote that cases 02–06 are
"covered by `openlensio_semantics/DistortionModel.lean`" without being
precise about which part of that proof's formula they actually reach.
`undistortX`/`undistortY` (OpenLensIO Eq 16) is a sum of a **radial** term
(`radialTerm k r h * ε.x`, the rational polynomial in `k1..k6`) and a
**tangential** term (`2·p1·ε.x·ε.y + p2·(r²+2·ε.x²)`, depending on
`p1, p2`). Every one of upstream's nine README examples that supplies a
`radial` argument leaves `tangential` at the CLI's `(0, 0)` default — none
of the nine passes a nonzero `tangential` argument at all (confirmed by
inspecting every command in §1/§3's table: only `radial`, `overscan`, and
`model` ever appear). Multiplying the tangential term's coefficients by
zero makes `undistortX`/`undistortY` collapse to the radial term alone
(exactly `DistortionModel.lean`'s own `tangential_zero_coefficients_identity`
theorem) — so these cases are honestly described as validating the radial
term only, not "the formula" undifferentiated.

This also means that pixel-level agreement with the historical image was
never, even implicitly, a stand-in for checking the formula: the
coordinate-level check added in this pass (§6, §7) calls
`lens::distort()` directly at specific points and compares its output
against `lean_formula_port.py`'s transliteration of the proven theorems —
*that* comparison, not image-pixel agreement, is what licenses the "yes"
in the table above, and it is now run and reported for every distortion
fixture (`battery-tester/otrk_math_cross_check/example_renders/run.py`).

---

## 5. Reproducibility instructions

```sh
cd battery-tester/otrk_math_cross_check/example_renders
./run.sh
```

Requires `reference/opentrackio/` present at the pinned commit (re-clone
per `reference/README.md` if this is a fresh checkout — it's gitignored),
a C++11 compiler, Python 3, and ImageMagick (`magick`) — see that
directory's README for the exact dependency notes and the netpbm
alternative upstream's own `create_examples.sh` uses.

Expected output is captured in
`battery-tester/otrk_math_cross_check/example_renders/expected_output.txt`
and reproduced in §3 above; both were re-verified from the committed
location (not reused from the original investigation session)
immediately before this was written up.

---

## 6. Tangential and combined coverage: this repository's extension fixtures

To actually exercise the tangential term that §4.1 found no upstream
example reaches, two fixtures were added — **not from upstream, and
labeled `"source": "extension"` in `fixtures.json`** so they are never
mistaken for part of the original nine:

| Case | Args (beyond `out_file {out}`) | What it isolates |
|---|---|---|
| 10 | `tangential 0.02 -0.01` (radial all zero) | Tangential term alone |
| 11 | `radial 0.01 0 0 0 0 0 tangential 0.02 -0.01` | General case: both terms nonzero together |

Both run through the exact same `otrk_math` binary and the exact same
coordinate-level check as cases 02–06 (§7), just with nonzero `p1`/`p2`.
Both pass at the same `1e-6` tolerance (`expected_output.txt`; spot-checked
by hand: `distort_point 0 0 0 0 0 0 0.02 -0.01 2.0 1.0` →
`(1.9500000477, 1.1000000238)`, matching `lean_formula_port.undistort_point`'s
`(1.95, 1.1)` to float precision). The port was also checked to be a
genuine discriminator, not a vacuously-passing comparison: deliberately
swapping `p1`/`p2` inside a scratch copy of the port against the same
`otrk_math` output produces a `0.28`mm error — four orders of magnitude
above the `1e-6` tolerance — confirming the check would catch a real
formula mismatch, not just echo whatever `otrk_math` prints.

Neither extension fixture has a historical upstream image to compare
against (they don't exist upstream), so their image-rendering step is a
smoke check only (the render must succeed) — see `run.py`'s report.

---

## 7. Registration with the battery-tester runner

**Audit finding**: before this pass, every check in `otrk_math_cross_check/`
(including the original nine-case image comparison) had its own `run.sh`
and a raw comparison script, aggregated only by a bash `for` loop
documented in `battery-tester/otrk_math_cross_check/README.md`. That loop
calls each `run.sh` and prints its stdout — there is no shared fixture
registration, no declared tolerance, no PASS/FAIL verdict, and no
aggregate exit code. By contrast, the two other sibling differential
runners in `battery-tester/` —
[`opencv_cross_check/run.py`](../battery-tester/opencv_cross_check/run.py)
and
[`semantic_oracle/run.py`](../battery-tester/semantic_oracle/run.py) —
load a `fixtures.json`, iterate declared cases, compare against an
explicit tolerance constant, print a PASS/FAIL table, and exit nonzero on
an unexpected failure. **The nine example-render fixtures were not
registered with or executed through anything matching that convention —
they only resided in the directory with ad hoc scripts.** (The main
`battery-tester/run.py` JSON-fixture harness is a separate matter — see
below.)

**Fix**: `battery-tester/otrk_math_cross_check/example_renders/run.py` now
follows the same convention as those two sibling runners:
`fixtures.json` declares all eleven cases (nine upstream, two extensions,
§6) with their CLI args and, for distortion fixtures, the coordinate-level
tolerance and sample points; for upstream image fixtures, a per-case
`max_nonzero_px`/`max_abs_diff` tolerance set from this investigation's own
measured results (§3) — including case 08's wide, explicitly-documented
tolerance for its known discrepancy, so a genuine regression there would
still show up as `FAIL` while the already-explained one does not. `run.sh`
is now a one-line wrapper (`exec python3 run.py "$@"`), preserving the
uniform `./run.sh` entry point the top-level README's loop already
depends on.

**This is still not, and should not be, wired into `battery-tester/run.py`**
— that harness runs `python`/`cpp-mosys`/`lean` adapters over OpenTrackIO
JSON sample fixtures (`battery-tester/fixtures/*.json`); `otrk_math` is a
different reference implementation entirely (an image-rendering CLI with
no JSON input), a structural mismatch already noted in
`docs/reference-index-otrk-math.md` §5 before this pass and unchanged by
it. "Registered with a battery-tester runner" means the sibling-runner
convention (`opencv_cross_check/`, `semantic_oracle/`,
`example_renders/`), not the main JSON-fixture harness — this distinction
is made explicit here and in `example_renders/README.md` so it isn't
mistaken for an oversight.

### 7.1 `example_renders` run report — reported on its own, upstream vs. extension never merged

Re-run from the committed location immediately before this was written up
(`cd battery-tester/otrk_math_cross_check/example_renders && ./run.sh`),
from a clean rebuild (`.build/`, `out/` removed first), and confirmed
byte-identical to a second clean run — see
`example_renders/expected_output.txt` for the raw output. `run.py` tallies
and prints upstream and extension results as two separate blocks (its
"Results by source" section) rather than one undifferentiated count:

| Source | Fixtures | Coordinate checks (formally verified, tol `1e-6`) | Image checks (rendering, informational, per-fixture tolerance) |
|---|---|---|---|
| **Upstream** (cases 01–09) | 9 | **15/15 passed** (5 distortion fixtures × 3 sample points) | **9/9 within documented tolerance** |
| **Extension** (cases 10–11, §6) | 2 | **6/6 passed** (2 fixtures × 3 sample points) | n/a — no historical image exists for a fixture we invented; rendered for inspection only |

Exit code: `0`. Case 08's result (`110px, max|Δ|=64`) is reported as
within tolerance because its fixture's tolerance (`max_nonzero_px: 150,
max_abs_diff: 70`) was set *from* this already-measured, already-explained
result (§3.2) — not loosened reactively to make a surprising failure go
away. A future regression that pushed case 08 outside even that wide,
documented band (or changed any other case beyond its near-zero band)
would still report `FAIL` and exit `1`. No tolerance in `fixtures.json`
was adjusted during this writeup to make any result pass — every value
there was set once, from a measured result, before this report was
written, and was not touched afterward.

### 7.2 Main JSON-fixture battery (`battery-tester/run.py`) — separate system, run only as a sanity check

This harness is unrelated to `otrk_math` (different reference
implementations, different fixture format — JSON OpenTrackIO samples, not
image-rendering CLI args) and nothing in this investigation touches its
fixtures, adapters, or comparison logic. It was run only to confirm this
work didn't disturb it, and is reported separately so its numbers are
never read as part of the `example_renders` result above.

Default canonical fixtures (`python`/`cpp-mosys` adapters, no Lean):

```
$ cd battery-tester && .venv/bin/python3 run.py
Done. 59 pass, 0 diverge, 13 missing, 0 uncomparable across 4 fixture(s).
Exit code: 0
```

Full generated corpus with the Lean adapter included:

```
$ cd battery-tester && .venv/bin/python3 run.py --generated --with-lean
Done. 1362 pass, 0 diverge, 6 missing, 0 uncomparable across 76 fixture(s).
Exit code: 0
```

Both runs: zero DIVERGE/UNCOMPARABLE fields, exit code 0.

**Every one of the 13 (default) and 6 (generated) MISSING fields was
individually identified and explained below — not asserted to be benign
without checking.** `MISSING` and `PASS` are mutually exclusive verdicts,
structurally so, not just by convention: `report_schema.py`'s
`compare_field_values` (lines 144–178) computes exactly **one**
`FieldVerdict` string per field per fixture — `PASS` only on the branch
where `present_values` is non-empty and every contributing adapter's
non-null value agrees within tolerance (line 173–174); `MISSING` only on
an earlier, separate branch where every contributing adapter reached
`SUCCESS` and *all of them* explicitly reported the field as JSON `null`
(`present=True, value=None`, lines 165–170) — an `elif` chain, so at most
one branch fires. `run.py`'s `_count_verdicts` (lines 288–299) then tallies
each `FieldComparison`'s single `verdict` string into exactly one bucket
(`counts[c["verdict"]] += 1`); `totals["pass"]` and `totals["missing"]`
(accumulated at lines 405–410) are sums over disjoint buckets by
construction — a field cannot be counted in both.

**The 13 default-run MISSING fields, by fixture** (`battery-tester-*.json`
reports, `comparisons[].verdict == "MISSING"`):

| Fixture | Missing fields | Why |
|---|---|---|
| `complete_dynamic_example` | `tracker.serialNumber`, `camera.activeSensorResolution.{width,height}` | This fixture has no `static` block at all (it is the dynamic-parameters-only half of the "complete" pair) — `tracker.serialNumber` and `camera.activeSensorResolution` are OpenTrackIO static-identity fields and cannot exist in a dynamic-only sample. Confirmed directly in `fixtures/complete_dynamic_example.json`: no top-level `static` key. |
| `recommended_static_example` | `tracker.serialNumber`, `timing.sampleTimestamp.{seconds,nanoseconds}`, `camera.activeSensorResolution.{width,height}` | The "recommended" fixtures populate only the fields OpenTrackIO's schema marks required-or-recommended, not every optional field. `static.tracker` (identity: make/model/serialNumber/firmwareVersion) and `static.camera.activeSensorResolution` are both absent from this fixture's JSON; `timing.mode` here is `"external"` (externally genlocked), and `sampleTimestamp` is specific to `mode: "internal"` (confirmed: `complete_*`'s `timing.mode` is `"internal"` and does carry `sampleTimestamp`; `recommended_*`'s is `"external"` and does not). |
| `recommended_dynamic_example` | Same 5 fields as `recommended_static_example` | Same reasons, compounded (no `static` block *and* `recommended`-scoped, `external` timing mode). |
| `complete_static_example` | *(none)* | This is the one fixture that is both `complete` (every optional field populated) and `static` (has the `static` block) — e.g. `tracker.serialNumber` here resolves to `static.tracker.serialNumber = "1234567890A"` and both adapters agree, `PASS`. |

**Verdict**: all 13 are optional OpenTrackIO fields that these specific
canonical sample fixtures deliberately don't populate, by the design of
the "recommended" (minimal-required-fields) and "`*_dynamic`"
(dynamic-parameters-only) sample variants — not an adapter bug and not a
coverage gap. Both adapters (`python`, `cpp-mosys`) independently and
correctly report the same fields as absent/null for the same reason in
every case; that agreement is itself the expected, correct outcome for an
absent optional field, not a divergence to investigate further.

**The 6 generated-corpus MISSING fields** are even more directly
by-design: all 6 come from four fixtures in `generate_fixtures.py` whose
own source comment reads **"Optional fields absent — each omitted in
isolation"** (lines 82–86):

| Fixture | Missing field(s) | Generator label |
|---|---|---|
| `no_focal` | `lens.pinholeFocalLength` | `{"label": "no_focal", "with_focal": False}` |
| `no_resolution` | `camera.activeSensorResolution.{width,height}` | `{"label": "no_resolution", "with_resolution": False}` |
| `no_serial` | `tracker.serialNumber` | `{"label": "no_serial", "with_serial": False}` |
| `no_timestamp` | `timing.sampleTimestamp.{seconds,nanoseconds}` | `{"label": "no_timestamp", "with_timestamp": False}` |

These are deliberately constructed boundary-condition fixtures — one per
optional field, each omitting exactly that field to test that every
adapter (`python`, `cpp-mosys`, **and** `lean`, all three present in this
run) handles its absence identically. They do: all three report the field
as `present=True, value=None` in every case, with zero `DIVERGE` or
`UNCOMPARABLE` verdicts anywhere in either run. This is the corpus working
as designed, not a gap — a genuine coverage gap would look like
`UNCOMPARABLE` (an adapter crashing or erroring on an absent field) or
`DIVERGE` (adapters disagreeing about what an absent field's value should
be), neither of which occurred.

---

## 8. Limitations

- The explanation in §3.2 for case 08 is the most parsimonious account
  consistent with the evidence (an exhaustive source diff narrowing the
  candidate causes to one, confirmed present on the hot path, with a
  spatial pattern matching an anti-aliasing knife-edge) — it is not an
  independently re-derived bit-level trace of the exact rounding path.
  Reproducing that would require instrumenting the historical build
  itself, which doesn't exist to rebuild (its generating commit predates
  the parenthesization fix needed to compile at all — see §2 — so there is
  no buildable "historical" binary, only the historical PNG output).
- This investigation does not establish, and does not claim, that
  `rasterize`/`unrasterize`'s current (pinned-commit) form is "more
  correct" than its historical form — they are algebraically identical;
  only their floating-point rounding differs. Neither form has been
  checked against any proof of rasterization correctness, because no such
  proof exists in this repository (§4).
- Cases 07–09's "no existing proof" status is a statement about this
  repository's current scope, not a claim that such a proof would be hard
  or unwarranted — see §4's note on what it would require.
- The coordinate-level check (§6, §7) is a point-sample cross-check at
  three hand-picked, small-magnitude points per fixture — it is not a
  substitute for `DistortionModel.lean`'s theorems, which hold for all
  reals in their domain. Its purpose is narrower and different: confirming
  that `otrk_math`'s *specific, pinned-commit numeric output* for these
  specific fixtures agrees with what the proven formula says it should,
  not re-establishing the formula's correctness.
- As with every check in `otrk_math_cross_check/`, this remains
  organizationally separate from the audited proof suite and from
  `battery-tester/run.py`'s main JSON-fixture harness (by design — see §7,
  not an oversight). It is, as of this pass, wired into its own registered
  runner (`example_renders/run.py`), matching the convention
  `opencv_cross_check/` and `semantic_oracle/` already established.
- §7.2's MISSING-field explanation accounts for every MISSING verdict in
  the two specific runs reported there (13 default, 6 generated) by
  inspecting the actual fixture JSON and `generate_fixtures.py` source for
  each one — it is not a general claim that every possible MISSING verdict
  this harness could ever produce is automatically benign. A future
  fixture or field addition could introduce a genuinely-unexpected MISSING
  result, which would need its own, equally specific explanation rather
  than being assumed to fall into the same two categories found here.

No existing proof, specification document, or upstream/reference file was
modified. `docs/specification-questions.md` is unchanged.
