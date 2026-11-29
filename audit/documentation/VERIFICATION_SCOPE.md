# Verification Scope — opentrackio-proof

A consolidated, precise statement of what this repository establishes, suitable as the basis for a public-facing verification assurance statement. Audited commit: `3ae7a86bafc41191aa103fd81567b3836972c9ea`. This document reflects the repository's own internal scoping language (which this audit found to be accurate and appropriately hedged — see `CLAIMS_TRACEABILITY_MATRIX.md`) combined with this audit's independently re-derived counts.

---

## 1. What is formally proved (kernel-checked, standard axiom set)

All of the following are Lean 4 theorems, over Lean's kernel, depending only on the standard Mathlib axiom set (`propext`, `Classical.choice`, `Quot.sound`) — confirmed by a repository-wide scan for custom `axiom` declarations (none found outside the single documented exception in §2):

- **OpenCV ↔ OpenTrackIO lens-parameter conversion.** The published principal-point conversion (`cx → ΔPx`) and the published radial/tangential distortion-coefficient conversions (`kᵢ → lᵢ`, `pᵢ → qᵢ`) are proved to be the *unique* algebraic consequence of the paper's own stated universal pixel/distortion-consistency conditions — both necessary and sufficient, not merely sufficient. 18 theorems across `PrincipalPointConversion.lean`, `DistortionConversion.lean`, `PixelEquivalence.lean`, and 3 named theorems in `Pipeline/`.
- **Full pixel-pipeline equivalence (x and y).** Given the coefficient conversions above and at least one nonzero tangential coefficient, the full OpenCV and OpenTrackIO pixel pipelines (radial + tangential distortion + linear projection) agree for every normalized input point **if and only if** `ws/w = fx` (x-dimension) / `hs/h = fy` (y-dimension). This is a **same-direction (undistorted→distorted) coordinate-conjugacy result** — see §6 for what it does not establish.
- **Discrimination/anti-vacuity.** 34 mutation-test theorems (not 40 — see `FINDINGS_REGISTER.md` DOC-001) each show a specific plausible wrong-formula variant (wrong offset form, wrong F-scaling power, coefficient swap) is either degenerate or outright inconsistent with the full-polynomial identity.
- **Extended real-calibration and numerical-inversion work** (`Pipeline/RealCalibration*.lean`, `TightBounds*.lean`, `RationalDistortion*.lean`, `SignedCubicBounds*.lean`, `KinectGlobalDenominator.lean`, `InverseConjugacy*.lean`, `ForwardConjugacy.lean`, `IterationErrorBounds.lean`, `PixelIterationBounds.lean`, `FullImageInjectivity.lean`, `PixelAccuracy2D.lean` — 26 files, ~150 theorem/lemma declarations) — kernel-checked and building, documented in 7 standalone `audit/*.md` reports; not independently re-derived theorem-by-theorem in this documentation audit (see `DOCUMENTATION_AUDIT.md` "Audit Limitations").
- **OpenLensIO Brown-Conrady pipeline internal structural consistency.** The projection-matrix form (Eq 4) and FOV form (Eq 10) of undistortion agree under the Eq 13 coordinate translation; all-zero coefficients reduce undistortion to the identity; the ΔP principal-point offset characterization is confirmed sign-consistent with the spec. 25 theorem/lemma declarations across 12 files, proved over exact reals (ℝ), not Float.
- **Partial injectivity of Brown-Conrady undistortion** (`undistortPoint`): proved on fixed-radius circles (with and without tangential terms, under stated hypotheses), and globally for the zero-tangential case given a caller-supplied scale-injectivity hypothesis.
- **Local existence and uniqueness of the true forward-distortion inverse** for the polynomial (non-rational) Brown-Conrady model (`inverse_approximation/InverseApproximation.lean`, 16 declarations), via Mathlib's Banach fixed-point theorem, under a sufficient (not shown necessary) contraction condition `|t|·L(θ,R) < 1`. This is a **standalone mathematical fact about the polynomial model**, independent of OpenCV/OpenTrackIO units or either JSON `distortion.model` direction.
- **OpenTrackIO JSON data model.** `encodeSample_roundtrip`: encoding any `Sample` constructible in the formal model and decoding it returns the original sample. Decoder soundness: decoded samples preserve type-carried structural invariants (positive rationals, nonempty arrays, valid protocol-version digits, lens-encoder presence). Specific required-field error-correctness (5 named fields). Normalization idempotence and well-formed-input preservation. 67 theorem/lemma declarations across 45 files, operating over an already-parsed `JsonValue` AST (not raw bytes).

**Total kernel-checked theorem/lemma declarations across the repository (re-derived in this audit, not taken from any prior document): 339, across 97 Lean files.** `lake build` confirms all of these — and every other declared `[[lean_lib]]` target — type-check successfully (8409 jobs, exit 0).

## 2. What is conditionally proved (kernel-checked, but with a documented extended trust base)

- `encodeVersionDigit_roundtrip` and its dependents (`encodeVersionValue_roundtrip`, `encodeProtocol_roundtrip` in `VersionEncoder.lean`) use `native_decide` rather than `decide`, because the roundtrip crosses a string boundary (`toString`/`String.toNat?`) the kernel evaluator cannot reduce. These theorems' trust base includes `Lean.ofReduceBool` (the `native_decide` axiom) in addition to the standard Mathlib set — their correctness depends on the Lean native compiler faithfully implementing `toString` and `String.toNat?`, not only on the kernel. This is disclosed inline at the point of use; it is the **only** such instance in the repository (confirmed by a full-repository `native_decide` scan).

## 3. What is empirically tested (not kernel-checked)

- **Differential testing** (`battery-tester/`): compares a Python (camdkit) adapter, a C++ (Mo-Sys `opentrackio-cpp`) adapter, and optionally the Lean model (via `lake env lean --run`, AST-level, not byte-level) against the same JSON fixtures, field-by-field, over 18 comparison fields. Documented result ("17 of 18 fields agree") was **not reproducible in this audit's environment** due to a missing, unpinned Python dependency (`cbor2`) — see `FINDINGS_REGISTER.md` DOC-006. This is a reproducibility gap in the documented setup, not evidence against the underlying claim either way.
- **Float executable oracle** (`openlensio_semantics/ExecutableSemanticOracle.lean`, `battery-tester/semantic_oracle/`): IEEE 754 double-precision implementations provided for differential testing against a Python reference (`reference_oracle.py`) over 7 hand-computed fixture cases. No theorem connects Float behavior to the exact-real definitions, and the domain check's `1e-10` absolute tolerance is a deliberate, documented departure from the exact-real predicate's strict inequality.
- **Mutation-test discrimination** (§1) is itself a form of structured, proof-backed negative testing — each "wrong variant" is kernel-proved degenerate or inconsistent, but the *set* of wrong variants tested is a human-curated, non-exhaustive list (34 of them), not a claim of exhaustive coverage over all possible wrong formulas.

## 4. What is implemented but unverified

- The Float executable layer throughout (`ExecutableSemanticOracle.lean`) — implemented, runs, produces sample output during `lake build`, but carries zero theorems connecting it to the exact-real proofs it approximates.
- The parser's executable harness (`HarnessMain.lean`, `HarnessAdapter.lean`) — runs and passes its checks (confirmed in this audit) but is explicitly "useful infrastructure, not deep semantic proof" in the project's own framing (`docs/opentrackio_verification_short_paper.md:88`).
- `opentrackio-cpp` (the Mo-Sys C++ implementation) — assessed only as a black box via its JSON-in/JSON-out behavior through the differential harness; its internal code is not independently formally verified or audited by this project, by an explicit, recorded project decision.

## 5. What remains conjectural

- **SQ-CV-06**: whether the SMPTE RIS paper's published tangential-distortion conversion (`q = p/F²`) is itself physically consistent with its own coordinate map, versus a mechanically-derived alternative (`q = p/F`) that this repository has also proved the consequences of. Both are internally consistent mathematical statements; which one (if either) correctly describes the paper's *intent* is not resolved by proof and cannot be — it requires either an erratum from the paper's authors or independent empirical confirmation against a reference rendering. Submitted to Mo-Sys 2026-08-15; no reply recorded as of the audited commit.
- **SQ-CV-07**: whether real OpenTrackIO producers/consumers are expected to apply the converted lens coefficients in the direction this repository's pipeline theorems prove (U→D, same-direction conjugacy) or in the OpenTrackIO JSON schema's stated default direction (D→U, native undistortion) — a different direction. Not resolved by any proof in this repository; the existence-and-uniqueness result for the true inverse (§1) is a standalone mathematical fact that does not itself bear on which direction is intended, and the repository is explicit that it does not.
- **SQ-OL-07**: global invertibility, surjectivity, and continuity of the Brown-Conrady undistortion map `U` — plausible for well-calibrated lenses, not proved, and would require analytical machinery (derivative bounds, IVT-style arguments) not present in the current proof infrastructure.

## 6. What is explicitly outside scope

- **No end-to-end theorem** connects "a parsed OpenTrackIO JSON sample" to "semantically correct rendered pixel output." The parser, OpenLensIO-semantics, and OpenCV-conversion proof areas are each internally sound but proved independently; `inverse_approximation/` is independent of all three. There is no module importing across all of them.
- **No byte-level JSON parsing** is verified anywhere in the repository; the parser model operates entirely on an already-parsed `JsonValue` AST.
- **No renderer, compositing-engine, or LED-volume-processor correctness** — every proof area stops at the mathematical pipeline / data-model level.
- **No claim that OpenTrackIO's native D→U undistortion, as consumed by a real implementation, reproduces correct undistortion** when fed coefficients converted by the formulas proved in §1 — this is the open SQ-CV-07 question (§5), not something affirmatively disproved or proved.
- **No numeric range, regex-pattern, or duplicate-key enforcement** in the parser's decoder (frame-rate ≤ 240, UUID format, PTP identity patterns, etc.) — these are type-checked (e.g., positivity) but not range/pattern-checked.
- **No CI enforcement** of any proof, build, or differential-testing result described in this document — every piece of evidence cited was produced by a manual run, confirmed by this audit's own manual re-execution, not by a continuously-enforced pipeline.
- **No TLA+ or temporal/state-machine verification** exists in this repository or either of the two companion implementation repositories.

## 7. External assumptions that remain necessary

- Lean 4's kernel and the standard Mathlib axiom set (`propext`, `Classical.choice`, `Quot.sound`) are sound — the trust floor under every theorem in §1.
- `Lean.ofReduceBool` (native compiler correctness for `toString`/`String.toNat?`) — required only for the 3 theorems named in §2.
- OpenCV's documented pinhole/distortion calibration convention is as OpenCV itself documents it — not independently investigated by this project (accepted as standard, per `docs/maps/correctness-assurance.md §5.2`).
- `nlohmann JSON`'s RFC 8259 conformance (a C++ dependency of `opentrackio-cpp`) — not independently investigated.
- The OpenTrackIO v1.0.1 JSON schema text consulted is current and normative — spot-checked once against `ris-pub.smpte.org` and camdkit's tracked `lens.json`, not continuously monitored.
- The OpenLensIO specification's own version provenance (PDF on disk cover-paged "1.0.0" vs. "v1.0.1" cited throughout the documentation) — an acknowledged, unresolved open item (`FINDINGS_REGISTER.md` DOC-011); every "v1.0.1" conformance claim in this repository inherits this assumption.

## 8. Integration boundaries that remain unverified

- Parser ↔ OpenLensIO semantics: no theorem links a decoded `LensModel`/`CameraModel` value (from `opentrackio_parser/`) to the `LensSemantics`/`ValidLensSemantics` record consumed by the exact-real pipeline (from `openlensio_semantics/`). The `opencv_opentrackio_proofs/Pipeline/` hypotheses (`hF_eq`, `hΔPx`, `hl1`…`hq2`) are stated as abstract real-number conditions, not derived from parsed JSON fields.
- Exact-real ↔ Float executable layers: no error-bound theorem connects `undistortPoint` (exact ℝ) to `undistortPoint_float` (IEEE 754) anywhere in the repository.
- Lean model ↔ production implementations: agreement is established only by field-by-field differential comparison over a finite fixture corpus (82 fixtures on disk, 18 fields), not by a proved correspondence between the Lean `JsonValue` model and either production parser's actual byte-level behavior.
- `denominatorNonzero` (the radial-denominator-nonzero domain predicate required by nearly every pipeline/injectivity theorem) is supplied as a free, undischarged hypothesis throughout `opencv_opentrackio_proofs/Pipeline/` and much of `openlensio_semantics/InjectivityModel.lean`; no theorem derives it from physically-meaningful coefficient bounds over a working radius range (SQ-OL-01, SQ-CV-02, both open).
