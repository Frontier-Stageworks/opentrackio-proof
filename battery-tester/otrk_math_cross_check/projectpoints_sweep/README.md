# OpenCV `projectPoints` Sweep

## What this checks

The same question as `../tangential_single_example/` — `h1=p1/f` or
`h1=p1/f²`? — systematically: 80 cases over 5 focal lengths × 2
independently-signed `(p1,p2)` pairs × 2 radial-coefficient sets (zero, and
nonzero — checking the tangential conversion still holds with radial
active) × 4 asymmetric off-axis points.

Ground truth comes from **real, compiled OpenCV** — `cv2.projectPoints`
with an identity camera matrix, so the returned coordinates are exactly
OpenCV's normalized distorted coordinates `(x'', y'')` — called through its
Python bindings, not a Python port of its formula. The other side links
directly against the real, unmodified `reference/opentrackio/lens.cpp`.

- **Findings doc**: `docs/opencv-projectpoints-cross-check.md` (full
  write-up, including the `(1-F)` scaling derivation `results.txt`'s last
  section numerically confirms).
- **Specification question**: `SQ-CV-06` (status unchanged — still
  "submitted, awaiting response").
- **Lean theorems being compared against**: same as
  `../tangential_single_example/` — `DistortionConversion.lean` (published)
  vs. `DistortionConversionCorrected.lean` (corrected). Neither imported or
  modified.

## Files

| File | Contents |
|---|---|
| `gen_cases.py` | Generates the shared test-case matrix → `cases.txt` (no distortion math, just enumeration) |
| `cases.txt` | The exact 80 test vectors used (`id F p1 p2 k1 k2 k3 x' y'` per line) |
| `opencv_groundtruth.py` | Calls real `cv2.projectPoints` on each case → `groundtruth.csv` |
| `groundtruth.csv` | Captured real-OpenCV output for all 80 cases |
| `lens_cpp_driver.cpp` | Links the real, unmodified `lens.cpp`/`image.cpp`; runs `lens::distort()` for both the published and corrected conversions → `lens_cpp_results.csv` |
| `lens_cpp_results.csv` | Captured `lens.cpp` output for all 80 cases × 2 variants |
| `compare.py` | Joins the two CSVs and reports errors (pure arithmetic, no distortion-formula logic of its own) |
| `results.txt` | Captured `compare.py` output — the numbers quoted in the findings doc |
| `requirements.txt` | Pinned Python deps (`numpy==2.5.5`, `opencv-python-headless==5.1.0.95`) |
| `run.sh` | Runs the full pipeline end-to-end from a fresh venv |

## Running

```sh
./run.sh
```

Creates `.venv` on first run if one doesn't exist (gitignored; set
`OTRK_VENV=/path/to/venv` to reuse an existing one). Needs
`reference/opentrackio/` present — re-clone per
`../../../reference/README.md` if missing (pinned commit
`cb7900ee47fa2af1b381a18018a9b8faeadfa017`).

Manual equivalent:

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python3 gen_cases.py
g++ -std=c++11 -I../../../reference/opentrackio lens_cpp_driver.cpp \
    ../../../reference/opentrackio/lens.cpp ../../../reference/opentrackio/image.cpp \
    -o /tmp/lens_cpp_driver
/tmp/lens_cpp_driver
.venv/bin/python3 opencv_groundtruth.py
.venv/bin/python3 compare.py
```

## Expected result

Published (`/F²`) conversion: wrong on every one of the 80 cases, up to
`0.29mm`. Corrected (`/F`) conversion: matches real OpenCV to within
`6×10⁻⁵mm` on every case (consistent with `lens.cpp`'s internal 32-bit
`float`, not residual error). See `results.txt` for full numbers, including
the `err_naive/(F-1)` ratio holding constant to 5 significant figures across
a 17× focal-length range.
