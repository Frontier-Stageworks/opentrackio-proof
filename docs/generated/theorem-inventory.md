<!-- GENERATED FILE — DO NOT EDIT BY HAND.
     Produced by scripts/generate_inventory.py. Re-run that script to
     regenerate; run it with --check in CI to detect drift. -->
# Theorem and Axiom Dependency Inventory (generated)

Generated against commit `3ae7a86bafc41191aa103fd81567b3836972c9ea`. See `scripts/generate_inventory.py`'s
module docstring for the exact counting methodology and its known omissions.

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

## Principal-theorem axiom dependencies (`#print axioms`, mechanically run)

| Theorem | Standard axioms only | Extra axioms |
|---|---|---|
| `opencv_openlensio_full_pipeline_pixel_iff` | **yes** | — |
| `opencv_openlensio_full_pipeline_pixel_corrected` | **yes** | — |
| `physical_pixel_agreement_scale_independent_example` | **yes** | — |
| `opencv_openlensio_full_pipeline_pixel_iff_y` | **yes** | — |
| `undistortPoint_injective_pure_radial` | **yes** | — |
| `undistortPoint_injective_zero_tangential` | **yes** | — |
| `undistortPoint_injective_on_circle_tangential` | **yes** | — |
| `D_exists_unique_preimage` | **yes** | — |
| `inverse_approx_error` | **yes** | — |
| `D_injective_on_disk` | **yes** | — |
| `principal_point_conversion_iff` | **yes** | — |
| `principal_point_conversion_necessary` | **yes** | — |
| `radial_distortion_conversion` | **yes** | — |
| `tangential_q1_conversion` | **yes** | — |
| `tangential_q2_conversion` | **yes** | — |
| `whole_tangential_field_iff` | **yes** | — |
| `tangential_q1_conversion_physical` | **yes** | — |
| `decodeSample_transforms_sound` | **yes** | — |
| `decodeSample_protocol_sound` | **yes** | — |
| `decodeSample_lens_encoders_sound` | **yes** | — |
| `encodeVersionDigit_roundtrip` | no | native_decide (Lean.ofReduceBool), 10 ground-term axioms |
| `encodeVersionValue_roundtrip` | no | native_decide (Lean.ofReduceBool), 10 ground-term axioms |
| `encodeProtocol_roundtrip` | no | native_decide (Lean.ofReduceBool), 10 ground-term axioms |
| `encodeSample_roundtrip` | no | native_decide (Lean.ofReduceBool), 10 ground-term axioms |
| `sampleNormalize_idempotent` | no | native_decide (Lean.ofReduceBool), 10 ground-term axioms |
| `sampleNormalize_encodeSample` | no | native_decide (Lean.ofReduceBool), 10 ground-term axioms |
| `normalization_under_wellFormed` | no | native_decide (Lean.ofReduceBool), 10 ground-term axioms |
| `wellFormed_normalize_eq_encode` | **yes** | — |
| `encodedSample_stable` | no | native_decide (Lean.ofReduceBool), 10 ground-term axioms |

"Standard axioms only" means the declaration's transitive axiom set is exactly `{propext, Classical.choice, Quot.sound}` — Lean/Mathlib's three standard foundational axioms. Any other entry means `#print axioms` reported additional axioms, which for every case in this repository as of this generation means the `native_decide`-derived `Lean.ofReduceBool`-style ground-term axioms, propagated transitively from `encodeVersionDigit_roundtrip` (`VersionEncoder.lean`), the repository's one `native_decide` use.

## Known omissions and limitations

- This inventory's declaration counts cover the four areas listed above; it does not separately enumerate `MutationTestsY.lean` or any other uncommitted/in-progress file (none existed at generation time).
- The axiom-dependency table covers the curated `PRINCIPAL_THEOREMS` list in `scripts/generate_inventory.py`, not all 339 declarations. Extending it to every public declaration is possible (import every module, `#print axioms` every public name) but was not done here — see `audit/documentation/ENGINEERING_FOLLOWUP.md`.
- Counting methodology limitations are documented in this script's module docstring; they were cross-checked against a manual audit and found exact at that time (see `audit/documentation/AUDIT_EVIDENCE.md`).

