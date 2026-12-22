# `otrk_math` Cross-Check — Preserved Research Artifacts

## What this is

Permanent, version-controlled copies of the numerical test harnesses, test
vectors, and raw results produced while investigating the vendored
`otrk_math` reference repository (`reference/opentrackio/`, gitignored —
see `../../reference/README.md` for provenance and the pinned commit). Each
subdirectory was originally developed and run in a scratch/session-local
environment; everything here has been re-verified to build and run
correctly from this exact location before being committed (see "Verified
reproducible" below).

This directory follows the same role as `battery-tester/opencv_cross_check/`
and `battery-tester/semantic_oracle/` — a differential/numeric sanity check
living alongside the main JSON-fixture battery — but is scoped specifically
to cross-checks against the `otrk_math` reference implementation and
manuscript, not the Mo-Sys/camdkit adapters those other directories use.

## Structure

| Directory | What it checks | Findings doc | Spec question | Lean theorem(s) |
|---|---|---|---|---|
| [`tangential_single_example/`](tangential_single_example/) | One hand-picked numeric example: does the tangential conversion need `h1=p1/f` or `h1=p1/f²`? Runs the real, unmodified `lens.cpp`. | `docs/tangential-units-cross-check.md` §6 | `SQ-CV-06` | `opencv_opentrackio_proofs/DistortionConversion.lean` (`tangential_q1_conversion`, published `/F²`) vs. `DistortionConversionCorrected.lean` (`tangential_q1_conversion_physical`, corrected `/F`) |
| [`projectpoints_sweep/`](projectpoints_sweep/) | The same question, systematically: 80 cases (5 focal lengths × 2 tangential pairs × 2 radial sets × 4 off-axis points), ground truth from **real, compiled OpenCV** (`cv2.projectPoints`, not a reimplementation) vs. the real `lens.cpp`. | `docs/opencv-projectpoints-cross-check.md` | `SQ-CV-06` | same as above |
| [`principal_point_numeric/`](principal_point_numeric/) | Does the `otrk_math` manuscript's principal-point formula match our corrected theorem, or the known-buggy one? | `docs/otrk-math-remaining-findings.md` §2 | *(none — not an open question; this confirms agreement)* | `opencv_opentrackio_proofs/PrincipalPointConversion.lean` (`principal_point_conversion_necessary`, `buggy_principal_point_conversion_inconsistent`); exact (not just numeric) version in `investigations/otrk_manuscript_cross_check/PrincipalPointIdentity.lean` |
| [`quaternion_and_inverse_gap/`](quaternion_and_inverse_gap/) | Two independent checks against `algebra.h`/`lens.cpp`: (1) is the manuscript's quaternion sin/cos convention a typo, and (2) how large is `M4⁻¹`'s round-trip approximation gap? | `docs/otrk-math-remaining-findings.md` §1, §4 | §1: none (documentation-only, see finding). §4: `SQ-OL-07` | §1: none (explicitly out of scope, see plan). §4: none new — supports `docs/laps/nonconstructive-left-inverse/`'s existing scope |
| [`example_renders/`](example_renders/) | **Registered runner** (`run.py`, same convention as `opencv_cross_check/` and `semantic_oracle/`). Reproduces all nine `reference/opentrackio/README.md` worked examples plus two of this repository's own tangential/combined extension fixtures (10, 11 — upstream's examples never pass a nonzero `tangential` argument). Two separate layers per fixture: a coordinate-level check (real `lens::distort()` vs. the proven Lean formula, tight tolerance — formally verified) and a full-image render comparison against the historical PNG (upstream fixtures only; rasterization/interpolation, informational, not correctness evidence). | `docs/otrk-math-example-renders-cross-check.md` | Touches `SQ-OL-02` (case 04, overscan) without changing its status | Cases 02–06, 10, 11: `openlensio_semantics/DistortionModel.lean` (`undistortX`/`undistortY`) — cases 02–06 exercise the radial term only (tangential is zero), 10–11 exercise the tangential and combined terms. Cases 01, 07–09 (checkerboard-only and 3D pose/projection/rasterization): none — new territory, see the findings doc §4 |

## Dependency versions and upstream commit

- **`reference/opentrackio` pinned commit**: `cb7900ee47fa2af1b381a18018a9b8faeadfa017`
  (branch `master`, "Parentheses and minf/maxf fix", 2025-08-26) — see
  `../../reference/README.md` for the re-clone command. All C++ checks here
  link directly against this unmodified clone's `lens.cpp`/`image.cpp`/`algebra.h`;
  none of it is copied or reimplemented.
- **C++ compiler**: any C++11 compiler (verified with Apple clang 21.0.0 /
  `clang-2100.5.3.3`, but nothing here is compiler-specific).
- **Python** (`projectpoints_sweep/`, `example_renders/`): 3.9+ (verified
  with 3.15.0). `projectpoints_sweep/` pins packages in its own
  `requirements.txt` (`numpy==2.5.5`, `opencv-python-headless==5.1.0.95` —
  real, compiled OpenCV via its Python bindings, not a Python
  reimplementation of its distortion formula); `example_renders/` uses
  only the Python stdlib.
- **ImageMagick** (`example_renders/` only): any recent version (verified
  with 7.1.2-35, Q16-HDRI) for PNG↔PGM conversion, substituting for netpbm
  (`pngtopnm`/`ppmtopgm`/`pnmtopng`, which upstream's own
  `create_examples.sh` uses and which isn't installed on the machine this
  was developed on). All comparison arithmetic is plain Python over the
  decoded raw bytes, not ImageMagick's own diff metrics.
- **Lean / Lake**: only relevant to `principal_point_numeric/`'s companion
  Lean proof (`investigations/otrk_manuscript_cross_check/PrincipalPointIdentity.lean`),
  which uses this repository's own pinned toolchain (`lean-toolchain`,
  `leanprover/lean4:v4.29.0`) and is built via `lake build PrincipalPointIdentity`
  from the repository root — not from inside this directory.

## Running everything

Each subdirectory has its own `run.sh` (builds, runs, and reprints the
result to stdout) and a captured `*expected_output.txt` / `results.txt` to
diff against:

```sh
cd battery-tester/otrk_math_cross_check
for d in tangential_single_example projectpoints_sweep principal_point_numeric quaternion_and_inverse_gap example_renders; do
  echo "=== $d ==="
  ./"$d"/run.sh
done
```

Requires `reference/opentrackio/` to be present (re-clone per
`../../reference/README.md` if this is a fresh checkout — it's gitignored,
not vendored into git history). `projectpoints_sweep/run.sh` creates its
own `.venv` on first run (gitignored, ~5s including OpenCV install); set
`OTRK_VENV=/path/to/existing/venv` to reuse one instead of creating a new
one each time.

## Verified reproducible

Every script in this directory was re-run from this exact committed
location (not just from the original scratch session) immediately before
being committed, including a **fresh** Python venv built only from
`projectpoints_sweep/requirements.txt` (no reuse of any session-local
state) — all outputs matched the captured `expected_output.txt`/`results.txt`
exactly. A reviewer repeating the steps above on a fresh checkout should
see the same.

## What is and isn't preserved here

- **Preserved**: all source code, the exact test vectors/parameters used,
  the raw numeric outputs those vectors produced, and the scripts to
  regenerate them.
- **Not preserved** (by design, per repository convention — see
  `../.gitignore` and this directory's own `.gitignore`): compiled
  binaries (`.build/`, rebuilt on demand), the Python virtual environment
  (`.venv/`), and the `reference/opentrackio/` clone itself (gitignored at
  the repository root — re-clone from `../../reference/README.md`'s pinned
  commit; nothing here depends on it being modified in any way).
- **Not modified by this preservation step**: no existing Lean proof, no
  `docs/specification-questions.md` status, and no upstream/reference file.
