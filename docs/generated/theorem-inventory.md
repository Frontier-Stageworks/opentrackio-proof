<!-- GENERATED FILE — DO NOT EDIT BY HAND.
     Produced by scripts/generate_inventory.py. Re-run that script to
     regenerate; run it with --check in CI to detect drift. -->
# Theorem and Axiom Dependency Inventory (generated)

Generated against commit `9c92356e9d01723d92832e08f8e27507f4f1ce96`. See `scripts/generate_inventory.py`'s
module docstring for the exact counting/discovery methodology and its known limitations.

## Declaration counts by area

| Area | Lean files | Public theorem/lemma | Private theorem/lemma |
|---|---|---|---|
| `openlensio_semantics/` | 12 | 25 | 2 |
| `opencv_opentrackio_proofs/` | 40 | 231 | 2 |
| `opentrackio_parser/` | 44 | 67 | 30 |
| `inverse_approximation/` | 1 | 16 | 0 |
| **Total** | **97** | **339** | **34** |

## `opencv_opentrackio_proofs/Pipeline/` per-file breakdown

32 files, 171 declarations.

| File | Public declarations |
|---|---|
| `ForwardConjugacy.lean` | 1 |
| `FullImageInjectivity.lean` | 3 |
| `InverseConjugacyApplication.lean` | 2 |
| `InverseConjugacyExample.lean` | 0 |
| `IterationErrorBounds.lean` | 3 |
| `KinectGlobalDenominator.lean` | 3 |
| `OpenCVModel.lean` | 0 |
| `OpenTrackIOModel.lean` | 0 |
| `PixelAccuracy2D.lean` | 5 |
| `PixelIff.lean` | 1 |
| `PixelIffCorrected.lean` | 2 |
| `PixelIffCorrectedY.lean` | 1 |
| `PixelIffHelpers.lean` | 5 |
| `PixelIffHelpersY.lean` | 6 |
| `PixelIffY.lean` | 1 |
| `PixelIterationBounds.lean` | 3 |
| `PixelSufficiency.lean` | 1 |
| `PixelSufficiencyY.lean` | 1 |
| `RadialPipeline.lean` | 1 |
| `RationalDistortionBounds.lean` | 7 |
| `RationalDistortionBridge.lean` | 5 |
| `RationalDistortionExamples.lean` | 13 |
| `RationalDistortionInjectivity.lean` | 7 |
| `RationalRadialBounds.lean` | 11 |
| `RealCalibrationExamples.lean` | 7 |
| `RealCalibrationExamplesImproved.lean` | 21 |
| `RealCalibrationKinectImproved.lean` | 14 |
| `SignedCubicBounds.lean` | 10 |
| `SignedCubicBoundsGlobal.lean` | 4 |
| `TightBoundsInjectivity.lean` | 3 |
| `TightBoundsNoDenominator.lean` | 12 |
| `TightBoundsWithDenominator.lean` | 18 |

## Mutation-test theorem count

`opencv_opentrackio_proofs/MutationTests.lean`: **34** theorems (matched via `^theorem `).

## Lakefile target coverage

All `[[lean_lib]]` targets are included in `defaultTargets`. No gap.

## Full-coverage axiom dependencies (`Lean.collectAxioms`, mechanically run)

**373 of 373 project-owned theorem/lemma declarations inspected** (every declaration discovered by this script's own source scan — public and private, across all 4 proof areas). **8** carry axioms beyond Lean's three standard foundational axioms (`propext`, `Classical.choice`, `Quot.sound`); **0** are axiom-free (a strictly stronger property than "standard axioms only"); the remainder depend on some nonempty subset of the three standard axioms only. Zero `sorryAx` dependencies found anywhere (verified, not merely absent-by-grep).

### Declarations carrying extended (non-standard) axioms

| Declaration | File | Extra axioms |
|---|---|---|
| `NormalizationTheorems::sampleNormalize_idempotent` | `opentrackio_parser/NormalizationTheorems.lean` | native_decide-derived, 10 ground-term axioms (source: `encodeVersionDigit_roundtrip`) |
| `NormalizationTheorems::encodedSample_stable` | `opentrackio_parser/NormalizationTheorems.lean` | native_decide-derived, 10 ground-term axioms (source: `encodeVersionDigit_roundtrip`) |
| `NormalizationTheorems::sampleNormalize_encodeSample` | `opentrackio_parser/NormalizationTheorems.lean` | native_decide-derived, 10 ground-term axioms (source: `encodeVersionDigit_roundtrip`) |
| `NormalizationTheorems::normalization_under_wellFormed` | `opentrackio_parser/NormalizationTheorems.lean` | native_decide-derived, 10 ground-term axioms (source: `encodeVersionDigit_roundtrip`) |
| `SampleEncoder::encodeSample_roundtrip` | `opentrackio_parser/SampleEncoder.lean` | native_decide-derived, 10 ground-term axioms (source: `encodeVersionDigit_roundtrip`) |
| `VersionEncoder::encodeVersionDigit_roundtrip` | `opentrackio_parser/VersionEncoder.lean` | native_decide-derived, 10 ground-term axioms (source: `encodeVersionDigit_roundtrip`) |
| `VersionEncoder::encodeVersionValue_roundtrip` | `opentrackio_parser/VersionEncoder.lean` | native_decide-derived, 10 ground-term axioms (source: `encodeVersionDigit_roundtrip`) |
| `VersionEncoder::encodeProtocol_roundtrip` | `opentrackio_parser/VersionEncoder.lean` | native_decide-derived, 10 ground-term axioms (source: `encodeVersionDigit_roundtrip`) |

This is the complete set found by inspecting all 373 declarations directly — not a curated subset extrapolated via citation-graph search. It matches the 8-declaration set this script's `EXPECTED_NATIVE_DECIDE_DECLS` allowlist expects; any declaration outside that allowlist carrying an extension, or any allowlisted declaration carrying a *different* extension than expected, fails this script's `--check`/generation run (see `verify_axiom_results()`), rather than being silently included here.

## Known limitations

- Declaration discovery (`discover_decls()`) is regex-based over source text. It has been cross-checked, for every declaration it finds, against the Lean elaborator's own environment metadata (module origin, exact kernel name including `private`-mangling and namespace qualification) during axiom inspection — a discovery mismatch (a regex-found name the elaborator cannot locate, or more than one elaborated candidate matching it) is a hard failure of this script, not a silently-dropped row. It could still miss a declaration written in a style this repository does not currently use, e.g. multiple declarations on one line, or a `theorem`/`lemma` keyword appearing inside a block comment or string literal that happens to start a line (none observed as of this writing).
- `mutation_test_count()` and `lakefile_target_gap()` are intentionally narrow, single-purpose checks (one file; one TOML table) and are not derived from `discover_decls()`.
- Axiom inspection now covers every declaration `discover_decls()` finds — public and private — rather than a hand-curated principal-theorem list. This closes the gap described in the pre-hardening revision of this file and in `audit/documentation/ENGINEERING_FOLLOWUP.md` item 8.

