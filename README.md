# opentrackio-proof

[OpenTrackIO](https://www.opentrackio.org) is an SMPTE RIS open standard for camera 
tracking metadata in virtual production. It defines the data model for real-time 
transmission of camera position, orientation, and lens parameters from tracking 
systems to LED volumes, compositing engines, and render farms. Errors in these 
parameters produce visible artifacts in final frames, so the mathematical correctness 
of parameter conversions and data model round-trips is a production-critical property.

This repository provides Lean 4 machine-checked proofs of the key mathematical
claims in the OpenTrackIO ecosystem: that the OpenCV ↔ OpenTrackIO lens calibration
conversion formulas are correct and unique — necessary and sufficient for the
two systems' forward-distortion pipelines to agree, applied in the same
undistorted→distorted direction on both sides (see "Claim scope" in the
`opencv_opentrackio_proofs` section below); that the OpenTrackIO JSON data
model round-trips losslessly through its decoder;
and that the OpenLensIO v1.0.1 Brown-Conrady distortion pipeline satisfies its
structural consistency equations. The proofs cover all inputs in their stated
domains — not sampled cases, not fuzzing bounds, and not approximations.

## Sources

The specifications, papers, and reference implementations this repository verifies
against or cross-checks with:

- **[OpenTrackIO](https://www.opentrackio.org)** — the SMPTE RIS protocol itself.
- **OpenLensIO Lens Model v1.0.0** — Martin Parsley, Robert North, Hendrik Fehlis,
  James Uren; SMPTE RIS, 17 Feb 2025 (`docs/OpenLensIO_v1-0-1.pdf`).
- **"Conversion of OpenCV to OpenTrackIO (OpenLensIO) lens calibration parameters"**
  — SMPTE RIS, corrected version as of 2025-09-02 (`docs/OpenCV_to_OpenTrackIO.pdf`).
- **[ris-osvp-metadata-camdkit](https://github.com/SMPTE/ris-osvp-metadata-camdkit)**
  — Python reference implementation; `opentrackio_parser/` follows its data model,
  and it's one of the `battery-tester`'s differential adapters.
- **[opentrackio-cpp](https://github.com/mosys/opentrackio-cpp)** (Mo-Sys) — C++
  reference implementation; the `battery-tester`'s other differential adapter.
- **[otrk_math](https://bitbucket.org/futureuniverse/opentrackio/src/master/)**
  (TrackMen GmbH / Pixotope) — a newly added, independently-authored C++ simulator
  and mathematical manuscript covering the full world-to-pixel camera pipeline
  (camera pose, projection, lens distortion, rasterization). Vendored read-only at
  `reference/opentrackio/` (gitignored, pinned commit — see `reference/README.md`)
  and indexed in `docs/reference-index-otrk-math.md`.

The repository also contains executable versions of the Lean definitions. These
serve as a single, proof-aligned specification that can be run directly and
differentially tested against other language implementations. In particular, the
battery tester can compare the executable Lean model against the C++ and Python
implementations in this repository, helping ensure that production-oriented code
matches the same semantics as the machine-checked proofs.

The repo contains four projects. They share a single Lean toolchain and Lake build.

---

## opencv_opentrackio_proofs — Conversion theorem proofs

18 theorems proving that the OpenCV ↔ OpenTrackIO lens calibration parameter
conversions from the SMPTE RIS paper are mathematically correct, unique
(necessary, not merely sufficient), and that the two full pipelines — each
applied in the same undistorted→distorted direction — produce identical pixel
output under exactly the conditions the conversions require.

Covers the principal-point conversion, all radial and tangential distortion
parameter conversions, end-to-end pixel coordinate preservation, and the main
pipeline equivalence result: given at least one nonzero tangential coefficient
(`p1 ≠ 0 ∨ p2 ≠ 0` — the forward direction does not hold for a pure-radial lens),
the x-pixel outputs agree for all normalised inputs if and only if `ws/w = fx`
(given all coefficient conversions hold).

**Claim scope.** "The two full pipelines" means: OpenCV's forward-distortion
formula, and the *same* formula shape applied to the converted `l`/`q`
coefficients at the scaled screen point. This is a same-direction
coordinate-conjugacy result — not a claim that these converted coefficients,
if consumed by a real OpenTrackIO implementation as *native* OpenLensIO
undistortion (the opposite, D→U direction — distorted input, undistorted
output — which is the OpenTrackIO JSON schema's default for
`distortion.model` when that field is omitted), would reproduce correct
undistortion. See `opencv_opentrackio_proofs/Pipeline/README.md`'s "Claim
scope" section, `docs/specification-questions.md` (SQ-CV-07), and
`docs/limitations.md`.

An additional 34 mutation-test theorems in `MutationTests.lean` prove that
every known wrong-formula variant — wrong scaling power, wrong coefficient swap,
wrong offset form — is either degenerate or inconsistent with the full-polynomial
identity.

A separate investigation (`DistortionConversionCorrected.lean`,
`Pipeline/PixelIffCorrected.lean`) asks whether the paper's own stated
tangential conversion formula is physically consistent with its coordinate
map, and finds that a one-factor-of-F correction removes the `ws/w = fx`
condition entirely. This does not modify the as-published formalization
above — see `docs/specification-questions.md` (SQ-CV-06) and
`docs/laps/tangential-conversion-physical-fix/`.
`battery-tester/opencv_cross_check/` is a scaffolding sanity check on the
formula transcription (not additional evidence for the question itself,
which the Lean proofs already settle exactly), illustrated with one real
camera calibration.

[Full details](opencv_opentrackio_proofs/README.md)

---

## opentrackio_parser — Parser verification

Lean 4 formal model of the [OpenTrackIO](https://github.com/SMPTE/ris-osvp-metadata-camdkit)
v1.0.1 JSON sample data model over a verified `JsonValue` AST: decoders, encoders,
roundtrip theorems, a `WellFormedSampleJson` predicate, normalization/idempotence theorems,
and an executable harness.

Key properties proved:

- `encodeSample_roundtrip` — encoding a `Sample` and then decoding it returns
  the original `Sample`
- `decodeSample` soundness theorems — decoded samples preserve the model's
  type-carried structural invariants, including positive rationals, nonempty
  arrays, valid protocol-version digits, nonempty strings, and lens encoder
  presence constraints
- `sampleNormalize_idempotent` — normalization is stable after one pass
- `normalization_under_wellFormed` — decode-then-normalize recovers the same
  decoded value whenever the input already decodes successfully; the
  `WellFormedSampleJson` hypothesis is carried as a domain label (it marks the
  intended well-formed-input use case) but is not load-bearing in this
  theorem's own proof — the proof holds from `decodeSample j = .ok s` alone
- Lean harness / battery-tester adapter support extraction of the 18 comparison
  fields used by the differential harness

`encodeVersionDigit_roundtrip` and its dependents — including `encodeSample_roundtrip`,
`sampleNormalize_idempotent`, and `normalization_under_wellFormed` above — use
`native_decide` rather than `decide` for a string-boundary roundtrip the kernel
can't reduce, extending their trust base to include `Lean.ofReduceBool` in
addition to the standard Mathlib axiom set. The parser's *decoder*-soundness
and error-correctness theorems do not carry this extension. See
`docs/maps/correctness-assurance.md` § 7 for the full, mechanically-verified
dependency list.

The harness runs via:

```sh
lake env lean --run opentrackio_parser/HarnessMain.lean
```

or the convenience wrapper:

```sh
scripts/opentrackio-harness.sh
```

Native `lake exe` is deferred due to a Lean 4.29.0 / Darwin 25.3.0 toolchain
linker incompatibility. All Lean proof obligations in the repository are fully
discharged.

This is not a verified byte-level JSON parser. Byte-level JSON parsing, some
numeric upper bounds, regex constraints, and full schema conformance checking are
explicitly outside the proved parser core.

[Full details](opentrackio_parser/README.md)

---

## openlensio_semantics — Lens model semantics

Lean 4 formal verification of the [OpenLensIO](https://openlensio.org) v1.0.1
Brown-Conrady distortion pipeline (D→U direction). 25 public theorem/lemma declarations across
12 source files, all proved over exact reals (ℝ) using Mathlib's noncomputable
infrastructure.

Key definitions:

- `RadialCoefficients` — k1–k6 coefficients in alternating numerator/denominator
  form matching the OpenLensIO rational polynomial layout
- `TangentialCoefficients` — p1, p2 tangential distortion coefficients
- `LensSemantics` / `ValidLensSemantics` — lens parameter record with
  `0 < focalLength` validity predicate
- `undistortPoint` — full Brown-Conrady undistortion with `denominatorNonzero`
  domain predicate
- `undistortFromDistorted` / `fovUndistortFromDistorted` — projection-matrix form
  (Eq 4) and FOV form (Eq 10) undistortion

Key theorems:

- `brown_conrady_zero_identity` — all-zero coefficients reduce undistortion to identity
- `distortion_center_translation_commutes` — the ΔP principal-point offset cancels
  in the undistortion argument (load-bearing lemma for FOV ↔ projection consistency)
- `fov_undistort_eq` — Eq (10) is structurally consistent with Eq (4) under the
  ΔP coordinate translation (Eq 13)
- `pixel_metric_roundtrip` / `image_texture_coordinate_roundtrip` — sensor
  coordinate space conversions are exact inverses
- `semanticExtraction_sound` — lens parameter extraction from raw data satisfies
  `ValidLensSemantics`
- `undistortPoint_injective_zero_tangential` / `undistortPoint_injective_pure_radial` /
  `undistortPoint_injective_on_circle_tangential` — injectivity of the Brown-Conrady
  undistortion map proved in three regimes: on-circle with zero tangential, global with
  zero tangential (caller-supplied scale injectivity), and on-circle with full tangential
  (given a nonzero linear-system determinant hypothesis)
- `radialDescale_left_inverse_zero_tangential` — conditional left inverse: D(r, U(ε)) = ε
  for p=0, where r = sensorRadius(ε) must be supplied by the caller. This is not a local
  inverse in the standard sense — recovering r from the output U(ε) alone requires inverting
  r ↦ R(r)·r, which the spec (Eq 11) says requires numerical iteration for the general model

Central finding: OpenLensIO and OpenCV tangential distortion operate in different
coordinate frames. Coefficient equality does not imply semantic equivalence; the
formal model makes this distinction explicit.

An executable float-layer oracle (`ExecutableSemanticOracle.lean`) and a Python
reference implementation (`battery-tester/semantic_oracle/reference_oracle.py`)
are provided for differential validation. The oracle layer is not formally proved
— it bridges to the exact-real layer for verification.

---

## battery-tester — Differential test harness

Runs the Python camdkit adapter, the Mo-Sys C++ adapter, and optionally the
proof-backed Lean oracle against the same canonical JSON fixtures, then compares
their output field-by-field across 18 comparison fields.

```sh
# Python + C++
python run.py

# Python + C++ + Lean (proof-backed oracle)
python run.py --with-lean

# Single fixture, three-way
python run.py --fixture complete_static_example --with-lean
```

Exposes real implementation bugs — the harness previously found and attributed a
key-name defect in the Python camdkit adapter (`lens.focalLength` vs
`lens.pinholeFocalLength`), independently confirmed by the Lean oracle. That
defect is now fixed upstream (camdkit commit `8ffe4d5`); it is kept here as a
worked illustration of the harness's discrimination mechanism, not as a live finding.

[Full details](battery-tester/README.md)

---

## Building

Requires [elan](https://github.com/leanprover/elan).

```sh
lake update   # downloads Mathlib (~1 GB cache, one-time)
lake build
```

Expected: `Build completed successfully (N jobs).` where N is around 8,400 (this is the
default build; it type-checks every `[[lean_lib]]` target declared in `lakefile.toml`,
including all of `opencv_opentrackio_proofs/` (both the as-published and corrected
pipeline families), `openlensio_semantics/`, `opentrackio_parser/` (decoders and
encoders), and `inverse_approximation/` — not a subset. If you add a new `[[lean_lib]]`
target, add its name to `defaultTargets` in the same change, or it will silently be
excluded from this command.
