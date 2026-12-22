# Tangential Single Example

## What this checks

One hand-picked numeric example answering: should the OpenCV→OpenTrackIO
tangential-distortion conversion be `h1 = p1/f` or `h1 = p1/f²`? Runs the
real, unmodified `reference/opentrackio/lens.cpp`'s `lens::distort()` —
not a reimplementation of its formula.

- **Findings doc**: `docs/tangential-units-cross-check.md` §6.
- **Specification question**: `SQ-CV-06` (`docs/specification-questions.md`,
  status unchanged by this or any later investigation — still "submitted,
  awaiting response").
- **Lean theorems being compared against**:
  `opencv_opentrackio_proofs/DistortionConversion.lean`'s
  `tangential_q1_conversion`/`tangential_q2_conversion` (the published,
  faithful-to-paper `/F²` result) vs.
  `opencv_opentrackio_proofs/DistortionConversionCorrected.lean`'s
  `tangential_q1_conversion_physical`/`tangential_q2_conversion_physical`
  (the dimensionally-derived, corrected `/F` result). Neither file is
  imported or modified by this check.

## Setup

`f=10mm`, OpenCV tangential `p1=0.05` (`p2=0`, all radial coefficients
zero, isolating the tangential term), point `x_U=2mm, y_U=1mm`.

## Files

| File | Contents |
|---|---|
| `check_tangential.cpp` | The driver: computes OpenCV ground truth (`x''` in normalized coordinates, scaled to mm), then calls the real `lens::distort()` with each candidate `h1` |
| `expected_output.txt` | Captured output, re-verified from this committed location |
| `run.sh` | Builds and runs it |

## Running

```sh
./run.sh
```

or manually:

```sh
g++ -std=c++11 -I../../../reference/opentrackio check_tangential.cpp \
    ../../../reference/opentrackio/lens.cpp ../../../reference/opentrackio/image.cpp \
    -o /tmp/check_tangential
/tmp/check_tangential
```

Needs `reference/opentrackio/` present — re-clone per `../../../reference/README.md`
if missing (pinned commit `cb7900ee47fa2af1b381a18018a9b8faeadfa017`).

## Expected result

The `/f²` (published) conversion is off by `-0.018mm`; the `/f` (corrected)
conversion matches the OpenCV ground truth exactly. See `expected_output.txt`
for the full numbers.
