# Findings Register — opentrackio-proof Documentation Audit

Audited commit: `3ae7a86bafc41191aa103fd81567b3836972c9ea` (branch `main`, clean tree).

Severity scale: Critical / High / Medium / Low / Informational. Confidence: Confirmed (independently reproduced against current checkout), Suspected (plausible, not independently reproduced), Unverifiable (requires inaccessible external evidence), Improvement opportunity (not a defect).

---

## DOC-001 — "40 mutation-test theorems" is wrong and unresolved in 8 locations

- **Severity:** High
- **Confidence:** Confirmed
- **Status:** Confirmed, unresolved (previously flagged internally, fix not applied)
- **Documentation:** `README.md:57`; `docs/specification-questions.md:157`; `docs/maps/system-assurance-map.md:31`; `docs/maps/correctness-assurance.md:76,81,141,201`; `docs/maps/evidence-matrix.md:66,181`; `docs/maps/property-register.md:75`; `docs/maps/assurance-case.md:103`; `docs/opentrackio-proof-summary.md:242,507`
- **Source evidence:** `opencv_opentrackio_proofs/MutationTests.lean` (34 `theorem` declarations, lines 23–549, independently counted via `grep -c '^theorem ' opencv_opentrackio_proofs/MutationTests.lean` → 34) + `MutationTestsY.lean` (5 declarations) = 39 total across both files, not 40 in either file individually or combined.
- **Claim:** "An additional 40 mutation-test theorems in `MutationTests.lean` prove that every known wrong-formula variant ... is either degenerate or inconsistent" (`README.md:57`), repeated with the same number in 7 other documents as load-bearing anti-vacuity/discrimination evidence.
- **Evidence:** Direct recount of `MutationTests.lean` theorem declarations yields 34, not 40. `audit/ADVERSARIAL_LEAN_AUDIT.md §5.1` (committed 2026-11-20, 9 days before the audited commit) already identified this exact discrepancy, listed the same 8 locations, and recommended either adding 6 theorems or correcting the count to 34 everywhere. As of the audited commit, none of the 8 locations has been corrected.
- **Explanation:** A documentation number was set once (presumably against an earlier or intended version of `MutationTests.lean`) and propagated by copy across 8 separate files without being re-derived from source in any of them. A prior self-audit caught this and it was not acted on.
- **Consequence:** The "40" figure is cited specifically as *evidence quantity* for anti-vacuity/discrimination coverage (`docs/maps/evidence-matrix.md`, `docs/maps/property-register.md`) — i.e., a reader is meant to treat the number itself as part of the assurance argument, not as incidental color. An inflated count overstates the discrimination coverage by ~18%.
- **Recommended correction:** Correct "40" to "34" in all 8 locations, or add 6 further mutation-test theorems if 40 was the original target and some were lost. Given the number is already machine-derivable, consider generating it rather than hand-typing it in 8 places (see REMEDIATION_PLAN.md).

---

## DOC-002 — `opencv_opentrackio_proofs/Pipeline/` proof surface is undocumented at the consolidated level (171 declarations vs. 3 claimed)

- **Severity:** Critical
- **Confidence:** Confirmed
- **Status:** Confirmed, unresolved
- **Documentation:** `README.md:71` ("### Pipeline/ — 3 theorems"); `opencv_opentrackio_proofs/README.md:71-83,106-125` ("### `Pipeline/` — 3 theorems" + "Repository layout" listing 6 files); `docs/proof-map.md:41-47` ("### Full pipeline equivalence (`Pipeline/`)" — 3 theorems listed)
- **Source evidence:** `opencv_opentrackio_proofs/Pipeline/` contains 31 `.lean` files (confirmed via `ls`); `grep -c '^theorem \|^lemma '` across them totals 171 declarations, not 3.
- **Claim:** All three consolidated documents state or imply that `Pipeline/` contains exactly 3 theorems across 5–6 files (`OpenCVModel.lean`, `RadialPipeline.lean`, `PixelSufficiency.lean`, `PixelIffHelpers.lean`, `PixelIff.lean`, and the investigative `PixelIffCorrected.lean`).
- **Evidence:** The directory also contains (non-exhaustive): `PixelSufficiencyY.lean`, `PixelIffY.lean`, `PixelIffCorrectedY.lean`, `PixelIffHelpersY.lean` (the y-pixel-equivalence work, which `docs/maps/correctness-assurance.md §3.3` describes as "now formally proved" and is *not* mentioned in any of the 3 documents cited above); `RealCalibrationExamples.lean`, `RealCalibrationExamplesImproved.lean`, `RealCalibrationKinectImproved.lean` (21, 7, 14 declarations); `TightBoundsWithDenominator.lean`, `TightBoundsNoDenominator.lean`, `TightBoundsInjectivity.lean` (18, 12, 3 declarations); `RationalDistortionBounds.lean`, `RationalDistortionBridge.lean`, `RationalDistortionExamples.lean`, `RationalDistortionInjectivity.lean`, `RationalRadialBounds.lean` (7, 5, 13, 7, 11 declarations); `SignedCubicBounds.lean`, `SignedCubicBoundsGlobal.lean` (10, 4); `KinectGlobalDenominator.lean`, `FullImageInjectivity.lean`, `ForwardConjugacy.lean`, `InverseConjugacyApplication.lean`, `IterationErrorBounds.lean`, `PixelIterationBounds.lean`, `PixelAccuracy2D.lean` (3, 3, 1, 2, 3, 3, 5). This work corresponds to 7 of the 9 standalone reports in `audit/` (`BOUNDED_DOMAIN_INVERTIBILITY.md`, `CERTIFIED_NUMERICAL_INVERSION.md`, `IMPROVED_REAL_CALIBRATION_BOUNDS.md`, `INVERSE_CONJUGACY_IMPLEMENTATION.md`, `PIXEL_ACCURACY_DOMAIN_AUDIT.md`, `REAL_CALIBRATION_VALIDATION.md`, `REAL_CAMERA_CERTIFICATION_GAPS.md`) and to multiple `docs/laps/` subdirectories (`bounded-domain-invertibility/`, `bounded-inverse-approximation/`, `undistort-invertibility/`, etc.) — so the work is extensively documented, just not reachable from any of the 3 consolidated documents a new reader would start with.
- **Consequence:** A reader relying on `README.md`, `opencv_opentrackio_proofs/README.md`, or `docs/proof-map.md` — including `docs/proof-map.md`'s own stated purpose, "maps *every* public theorem" — would conclude the OpenCV/OpenLensIO pipeline work consists of 18 (root) + 3 (Pipeline) = 21 theorems, when the actual figure is 18 + 171 = 189 within `opencv_opentrackio_proofs/` alone. This is the single largest quantitative gap found in this audit.
- **Recommended correction:** At minimum, add a pointer from `opencv_opentrackio_proofs/Pipeline/README.md`'s "Files" table and from the 3 consolidated documents to the `audit/*.md` reports and `docs/laps/` subdirectories covering the other 26 files. Ideally, restructure `docs/proof-map.md` to actually enumerate (or programmatically generate) all 171 declarations, consistent with its own stated completeness claim.

---

## DOC-003 — Whole-repository declaration inventory is stale by ~134% (145 claimed/recorded vs. 339 current)

- **Severity:** High
- **Confidence:** Confirmed
- **Status:** Confirmed, unresolved
- **Documentation:** `docs/laps/whole-repo-review/proof-review.md:8` ("All 138 public theorem/lemma declarations..."); `docs/laps/whole-repo-review/audit-report.md:94-98,108,170,223` (records and certifies "145" as the current, complete total)
- **Source evidence:** `grep -REn --include="*.lean" --exclude-dir=".lake" "^(theorem|lemma) " .` over the current checkout returns 339 declarations across 97 files (25 `openlensio_semantics` + 231 `opencv_opentrackio_proofs` + 67 `opentrackio_parser` + 16 `inverse_approximation`).
- **Claim:** `audit-report.md` (dated 2026-05-24, HEAD `b859352`) asserts "Total coverage: 138 + 7 = 145 / 145 — complete" and verdict "accepted with notes," presented as the authoritative whole-repository declaration census.
- **Evidence:** The audited commit is 125 commits and ~6 months later. In that interval `opencv_opentrackio_proofs/` alone grew from 9 files/57 declarations (as recorded in the 2026-05-24 audit's own table) to 39 files/231 declarations — the `Pipeline/` growth described in DOC-002 above. No newer `docs/laps/whole-repo-review/*` artifact exists superseding these numbers; the directory still presents 2026-05-24 as its most recent state.
- **Explanation:** This is not the same defect as DOC-002 (which concerns *consolidated top-level* documents): this is the project's own internal "we counted everything, here is the complete total" artifact, which exists precisely to prevent the kind of drift DOC-002 describes, but which itself was not re-run after the growth it was meant to catch.
- **Consequence:** Anyone citing `docs/laps/whole-repo-review/audit-report.md` as evidence of "complete declaration coverage" (its own verdict language) is citing a census that is missing roughly 194 declarations, with no marker on the document itself indicating it has been superseded.
- **Recommended correction:** Re-run the whole-repo declaration inventory against the current checkout and either update `docs/laps/whole-repo-review/proof-review.md`/`audit-report.md` in place with a dated revision, or explicitly mark them "historical — superseded, see [new inventory]" if a rolling per-campaign model is intended instead of a periodically-refreshed whole-repo one.

---

## DOC-004 — `openlensio_semantics` theorem count and theorem list both understate actual content (21 claimed vs. 25 actual; 5 declarations missing from the published list)

- **Severity:** Medium
- **Confidence:** Confirmed
- **Status:** Confirmed, unresolved
- **Documentation:** `README.md:126` ("21 public theorems across 12 source files"); `openlensio_semantics/README.md:4` (same claim) and its "What is proved" section (lines 27-137, the entire narrative "key theorems" listing)
- **Source evidence:** `grep -rhn '^theorem \|^lemma ' openlensio_semantics/*.lean` returns 25 named declarations (24 `theorem` + 1 `lemma`) across the same 12 files.
- **Claim:** "21 public theorems across 12 source files."
- **Evidence:** The 25 actual declarations are: `sensorRadius_nonneg`, `radial_denominator_nonzero_zero_coeffs`, `radial_zero_coefficients_identity`, `tangential_zero_coefficients_identity`, `brown_conrady_zero_identity`, `deltaP_characterisation`, `deltaC_characterisation`, `distortion_center_translation_commutes`, `projection_matrix_undistort_eq`, `fov_undistort_eq`, `angle_of_view_eq`, `pixel_metric_roundtrip`, `image_texture_coordinate_roundtrip`, `semanticExtraction_sound`, `undistortPoint_injective_zero_tangential`, `radialTerm_eq_radialScale` (lemma), `undistortPoint_injective_pure_radial`, `radialTerm_pos`, `radialTerm_ne_zero`, `undistortPoint_injective_on_circle_tangential`, `radialDescale_left_inverse_zero_tangential`, `radialScale_mul_strictMono`, `radialScale_hScaleInj`, `undistortSub_injective_pure_radial`, `undistortSub_nonconstructive_left_inverse_pure_radial`. Of these, `sensorRadius_nonneg`, `radialScale_mul_strictMono`, `radialScale_hScaleInj`, `undistortSub_injective_pure_radial`, and `undistortSub_nonconstructive_left_inverse_pure_radial` do not appear anywhere in `openlensio_semantics/README.md`'s "What is proved" section (lines 27-137), even though a dedicated `docs/laps/nonconstructive-left-inverse/` artifact directory exists covering at least the last of these.
- **Consequence:** Lower severity than DOC-002/DOC-003 (the gap is 4 declarations plus a count-off-by-4, not an order-of-magnitude miss), but `undistortSub_nonconstructive_left_inverse_pure_radial` is a non-trivial result (a nonconstructive left-inverse via `Function.invFun`, explicitly called out as future work in `docs/limitations.md:52-53` as "not yet stated") that a reader of the consolidated README would not know exists.
- **Recommended correction:** Update the "21" count to "25," and add the 5 missing declarations (or explicitly note which are considered internal/helper and why, if the omission is intentional methodology rather than oversight) to the "What is proved" listing.

---

## DOC-005 — camdkit key-name bug is described as a current finding in two documents, past-tense/fixed in a third

- **Severity:** Medium
- **Confidence:** Confirmed
- **Status:** Confirmed, unresolved (internal inconsistency; underlying bug is fixed upstream)
- **Documentation:** `README.md:191-193` ("Exposes real implementation bugs — the harness **currently finds** a key-name defect in the Python camdkit adapter (`lens.focalLength` vs `lens.pinholeFocalLength`), independently confirmed by the Lean oracle."); `docs/opentrackio_verification_short_paper.md:25` ("It **exposed** a real key-name bug: the Python adapter read `lens.focalLength`, while the normative OpenTrackIO field is `lens.pinholeFocalLength`.") vs. `docs/maps/correctness-assurance.md:203` ("one historical divergence found, attributed, and **fixed upstream**")
- **Source evidence:** `ris-osvp-metadata-camdkit/src/test/python/parser/opentrackio_lib.py:405-410` — `get_focal_length()` reads `self.pd["lens"]["pinholeFocalLength"]`, the normative key, not `focalLength`. Confirmed by direct read of the method body in the checkout at `/Users/markstalzer/github/ris-osvp-metadata-camdkit` (the same file the `battery-tester` Python adapter imports, per its own `ModuleNotFoundError` traceback during this audit's reproduction attempt — see DOC-006).
- **Claim:** `README.md` uses present-tense "currently finds," which reads as a live, reproducible defect; the short paper's past tense ("exposed... read") is ambiguous about whether the bug is still present.
- **Explanation:** The bug was real at some point in the project's history (confirmed both by the Lean-oracle narrative and by `docs/maps/correctness-assurance.md`'s "fixed upstream" framing) but the camdkit checkout available in this environment already has it fixed. `README.md`'s present-tense phrasing has not been updated to reflect that.
- **Consequence:** Low-to-medium practical impact (the claim is used as an illustrative success story for differential testing, not as a load-bearing correctness claim), but it is exactly the "resolved issue presented as open" pattern this audit was asked to check for, and it is directly contradicted by another document in the same repository.
- **Recommended correction:** Change `README.md:191-193` and the short paper's framing to past tense / explicitly note the fix (matching `correctness-assurance.md`'s language), or if the intent was to describe the bug as a historical illustrative example regardless of current camdkit state, say so explicitly ("...previously exposed a now-fixed key-name defect...").

---

## DOC-006 — `battery-tester` differential-testing result is not reproducible from documented setup alone; failure mode is misleading

- **Severity:** Medium
- **Confidence:** Confirmed
- **Status:** Confirmed, unresolved
- **Documentation:** `battery-tester/README.md:9` ("Python and C++ agree on 17 of 18 comparison fields"); `README.md:199-214` ("Building" section, no Python dependency instructions); no `requirements.txt`/`pyproject.toml`/`setup.py` found anywhere in the repository (confirmed by `find`).
- **Source evidence:** `python3 run.py` in `battery-tester/` (default adapters: python, cpp-mosys) produced `Done. 0 pass, 59 diverge, 13 missing across 4 fixture(s).` Every Python-side field value in the generated report was `null`. Root cause traced to `ModuleNotFoundError: No module named 'cbor2'` raised when `adapters/python_adapter.py` imports `opentrackio_lib` from the sibling `ris-osvp-metadata-camdkit` checkout, which itself imports `cbor2` at module scope.
- **Claim (implicit):** That following the repository's documented build/run instructions reproduces the stated "17 of 18 fields agree" result.
- **Evidence:** No instruction anywhere in `battery-tester/README.md` or the root `README.md` mentions installing `cbor2` or any other Python dependency; there is no manifest file to `pip install -r`. The adapter does not fail loudly on import error at a level that would make the missing dependency obvious from the summary line alone — the harness catches it and reports `null` for every field, which renders as a large-scale "diverge" result indistinguishable, from the report alone, from a genuine mass implementation disagreement.
- **Consequence:** A new contributor or auditor following only the documented instructions would, as this audit did, obtain a result that looks like catastrophic implementation divergence rather than a missing dependency — the opposite of the intended "17/18 agree" demonstration, and actively misleading about where the problem lies.
- **Recommended correction:** Add a `requirements.txt` (at minimum pinning `cbor2`) and reference it from both READMEs' build instructions; have the adapter fail fast with an explicit "dependency missing" error distinguishable from a genuine per-field divergence, rather than silently returning `null` for every field.

---

## DOC-007 — `lakefile.toml` `defaultTargets` historical gap — confirmed fixed (no action needed)

- **Severity:** Informational
- **Confidence:** Confirmed
- **Status:** Confirmed fixed
- **Documentation:** `lakefile.toml` (inline comment, lines 6-11) references `audit/ADVERSARIAL_LEAN_AUDIT.md §2.1`'s finding that `defaultTargets` previously covered only 4 of 63 targets.
- **Source evidence:** Programmatic diff of all 65 `[[lean_lib]] name = "..."` declarations against the `defaultTargets` list in the current `lakefile.toml` shows zero omissions (both sorted lists are identical, 65 entries each). `lake build` exits 0 with 8409 jobs.
- **Note:** Recorded for completeness since the audit brief asks to verify whether previously-reported issues are now resolved, not just whether new ones exist. This one is resolved, and the lakefile carries a durable comment to prevent regression — a good practice worth replicating for the other count-drift findings above.

---

## DOC-008 — `sorry`/`admit` absence claims are accurate (no action needed)

- **Severity:** Informational
- **Confidence:** Confirmed
- **Status:** Confirmed accurate
- **Source evidence:** `grep -rn "sorry\b"` across all `.lean` files (excluding `.lake/`) returns 8 textual hits, all inside comments explicitly stating the absence of `sorry` (e.g. `opencv_opentrackio_proofs/Pipeline/PixelAccuracy2D.lean:38`, "No axioms, no `sorry`."). Zero hits of `:= sorry`, `by sorry`, or a bare `sorry` tactic call. Confirmed independently of and consistent with `docs/laps/whole-repo-review/audit-report.md`'s own forbidden-construct scan (which found the same 3 comment-only hits at its 2026-05-24 snapshot).

---

## DOC-009 — `native_decide`/`lake exe` trust and packaging claims are accurate but not surfaced at the top level

- **Severity:** Low
- **Confidence:** Confirmed
- **Status:** Improvement opportunity
- **Documentation:** `opentrackio_parser/VersionEncoder.lean:26-39` (inline trust-caveat comment); `README.md:111-113`, `docs/limitations.md:38-41`, `docs/opentrackio_verification_short_paper.md:92` (Darwin-linker / `lake exe` claims)
- **Source evidence:** `grep -rn "native_decide"` finds exactly one proof use (`VersionEncoder.lean:43`, `fin_cases d <;> native_decide`), with an adjacent comment correctly stating that this theorem's axiom set includes `Lean.ofReduceBool` in addition to `propext`/`Classical.choice`/`Quot.sound`. No `[[lean_exe]]` target exists in `lakefile.toml`, confirming the documented workaround (`lake env lean --run opentrackio_parser/HarnessMain.lean`) is the sole execution path by design; it was run in this audit and all harness checks passed.
- **Assessment:** The claim is accurate and appropriately hedged where it is made (`VersionEncoder.lean`'s inline comment is a model instance of exactly the kind of trust-boundary disclosure this audit was asked to check for). However, none of the top-level consolidated documents (`README.md`, `docs/proof-map.md`, the verification short paper) mention that `encodeVersionDigit_roundtrip`/`encodeVersionValue_roundtrip`/`encodeProtocol_roundtrip` depend on `Lean.ofReduceBool` rather than being pure-kernel proofs like the rest of the parser's roundtrip theorems. A reader who only reads the top level would believe (correctly, for every *other* roundtrip theorem, but not this one) that all parser roundtrip proofs rest solely on the standard Mathlib axiom set.
- **Recommended correction:** Add a one-sentence footnote to the "Key properties proved" list in `README.md`/`opentrackio_parser/README.md` noting that `encodeVersionDigit_roundtrip` and its dependents use `native_decide` and therefore carry the `Lean.ofReduceBool` axiom, mirroring the existing inline comment.

---

## DOC-010 — No automated documentation-consistency check exists

- **Severity:** Low
- **Confidence:** Confirmed
- **Status:** Improvement opportunity
- **Source evidence:** No `.github/` directory; no script under `scripts/` (confirmed by directory listing) that counts declarations and compares to a documented value; every count-drift finding above (DOC-001 through DOC-004) was independently reproducible with a single `grep`/`find` command.
- **Assessment:** Not a documentation-accuracy defect per se, but the root cause common to DOC-001 through DOC-004: there is no mechanism that would have caught any of them automatically, including the fact that DOC-001 was already manually caught once (by `audit/ADVERSARIAL_LEAN_AUDIT.md`) and still was not fixed.
- **Recommended correction:** See `REMEDIATION_PLAN.md` for a concrete CI check design.

---

## DOC-011 — OpenLensIO spec version provenance ambiguity (self-disclosed, unresolved)

- **Severity:** Low
- **Confidence:** Confirmed (as an accurately self-disclosed open item, not as a hidden defect)
- **Status:** Confirmed, open (by the repository's own admission)
- **Documentation:** `openlensio_semantics/README.md:221-226` ("Version note")
- **Source evidence:** The file explicitly states the on-disk PDF (`docs/OpenLensIO_v1-0-1.pdf`) carries cover-page version "1.0.0" dated 2025-02-17, while the project's own documentation (including the very same README's first line) cites "v1.0.1."
- **Assessment:** This is **not** a documentation defect in the sense of an unjustified or unverified claim — it is a model instance of the repository correctly refusing to silently resolve an external ambiguity, exactly as the audit brief requests ("Do not silently resolve ambiguities in external specifications"). It is recorded here because every "v1.0.1" claim elsewhere in the repository (dozens of instances) inherits this unresolved provenance question, and a reader encountering any single one of those claims in isolation would not know to check this note.
- **Recommended correction:** None required for correctness; consider cross-referencing this note from the handful of other places "v1.0.1" is asserted without qualification (e.g., `README.md:17`), purely for discoverability.

---

## Summary by Severity

| Severity | Count | IDs |
|---|---|---|
| Critical | 1 | DOC-002 |
| High | 2 | DOC-001, DOC-003 |
| Medium | 3 | DOC-004, DOC-005, DOC-006 |
| Low | 3 | DOC-009, DOC-010, DOC-011 |
| Informational | 2 | DOC-007, DOC-008 |
