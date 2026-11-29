# Audit Evidence Log — opentrackio-proof Documentation Audit

## Audited commit and environment

- Commit: `3ae7a86bafc41191aa103fd81567b3836972c9ea`
- Branch: `main`
- Working tree: clean at audit start; no changes made to any file outside `audit/documentation/`
- Host: macOS, Darwin 27.2.0, arm64
- Lean toolchain: `leanprover/lean4:v4.29.0` (pinned by `lean-toolchain`), matching `lakefile.toml`'s `mathlib` requirement at `rev = "v4.29.0"`
- `.lake/` build cache present at audit start (9.4 GB), containing a pre-built Mathlib and dependencies

## Files inspected (representative; not exhaustive — see limitations)

Full repository file tree enumerated via `find` (all `.md`, `.lean`, `.toml`, `lean-toolchain` files, excluding `.lake/`). Read in full: `README.md`, `opencv_opentrackio_proofs/README.md`, `opencv_opentrackio_proofs/Pipeline/README.md`, `openlensio_semantics/README.md`, `docs/proof-map.md`, `docs/limitations.md`, `docs/specification-questions.md`, `docs/opentrackio_verification_short_paper.md`, `docs/maps/correctness-assurance.md`, `docs/laps/whole-repo-review/audit-report.md`, `audit/ADVERSARIAL_LEAN_AUDIT.md` (sections 1-8 headers, §5 and §2.1 in full), `opentrackio_parser/VersionEncoder.lean`, `ris-osvp-metadata-camdkit/src/test/python/parser/opentrackio_lib.py` (focal-length method). Grepped for specific claims/patterns: all other listed files (see command transcript below).

## Commands executed and results

### Repository state
```
$ git rev-parse HEAD
3ae7a86bafc41191aa103fd81567b3836972c9ea
$ git branch --show-current
main
$ git status --short
(empty — clean)
$ git log --oneline | wc -l
125
$ git log --format="%ai" | tail -1 ; git log --format="%ai" | head -1
2026-05-15 17:22:15 -0400
2026-11-23 12:58:31 -0500
```

### Build
```
$ cat lean-toolchain
leanprover/lean4:v4.29.0
$ lake build
...
Build completed successfully (8409 jobs).
real 0m2.890s
$ echo exit code: $?
0
```
Re-run with output redirected to confirm exit code captured correctly (not from a later command in a pipeline): confirmed `0`.

### lean_lib / defaultTargets consistency
```
$ grep -c '^\[\[lean_lib\]\]' lakefile.toml
65
$ grep -A1 '^\[\[lean_lib\]\]' lakefile.toml | grep '^name' | sed 's/name = //' | tr -d '"' | sort > /tmp/libnames.txt
$ wc -l /tmp/libnames.txt
65
$ <extracted defaultTargets list, sorted> > /tmp/defaulttargets.txt
$ diff /tmp/libnames.txt /tmp/defaulttargets.txt
(no output — identical)
```

### sorry / admit / axiom / native_decide scan
```
$ grep -rn "sorry\b" --include="*.lean" . | grep -v "\.lake" | wc -l
8
$ grep -rln "sorry\b" --include="*.lean" . | grep -v "\.lake"
opentrackio_parser/HarnessAdapter.lean
opentrackio_parser/IntegrationSmoke.lean
openlensio_semantics/SemanticBridge.lean
opencv_opentrackio_proofs/Pipeline/PixelAccuracy2D.lean
opencv_opentrackio_proofs/Pipeline/SignedCubicBoundsGlobal.lean
opencv_opentrackio_proofs/Pipeline/KinectGlobalDenominator.lean
opencv_opentrackio_proofs/Pipeline/RealCalibrationExamplesImproved.lean
opencv_opentrackio_proofs/Pipeline/SignedCubicBounds.lean
```
Manual inspection of each hit (8 lines read in context) confirmed all are inside `/- ... -/` doc comments stating the absence of `sorry`, none are actual tactic invocations or `:= sorry` terms.
```
$ grep -rn "\badmit\b" --include="*.lean" . | grep -v "\.lake"
opentrackio_parser/HarnessAdapter.lean:10:  No new proofs. No sorry, admit, axiom, unsafe, partial.
$ grep -rn "^axiom\|^  axiom\| axiom " --include="*.lean" . | grep -v "\.lake"
opentrackio_parser/VersionEncoder.lean:35:  Trust implication: this theorem's axiom set includes Lean.ofReduceBool (the
```
(Inspected in full — a doc-comment sentence, not an `axiom` declaration; no `axiom` keyword declarations exist anywhere in the repository.)
```
$ grep -rn "native_decide" --include="*.lean" . | grep -v ".lake"
opentrackio_parser/VersionEncoder.lean:27: (comment)
opentrackio_parser/VersionEncoder.lean:32: (comment)
opentrackio_parser/VersionEncoder.lean:43: fin_cases d <;> native_decide
```
One actual use, at line 43, matching the surrounding disclosure comment.

### Theorem/lemma counts (final methodology: `grep -E '^(theorem|lemma) '`, exact match verified against false positives from `grep -c '^theorem\|^  theorem'`, which was found to over-count by matching indented comment prose — see note below)
```
$ grep -REn --include="*.lean" --exclude-dir=".lake" "^(theorem|lemma) " . | wc -l
339
$ grep -REn --include="*.lean" "^(theorem|lemma) " openlensio_semantics/ | wc -l
25
$ grep -REn --include="*.lean" "^(theorem|lemma) " opencv_opentrackio_proofs/ | wc -l
231
$ grep -REn --include="*.lean" "^(theorem|lemma) " opentrackio_parser/ | wc -l
67
$ grep -REn --include="*.lean" "^(theorem|lemma) " inverse_approximation/ | wc -l
16
$ find . -name "*.lean" -not -path "*/.lake/*" | wc -l
97
$ grep -c '^theorem ' opencv_opentrackio_proofs/MutationTests.lean
34
$ grep -c '^theorem ' opencv_opentrackio_proofs/MutationTestsY.lean
5
```
**Methodology note (self-correction during audit):** An initial pass used `grep -c '^theorem\|^  theorem'` (intending to also catch 2-space-indented declarations), which returned 35 for `MutationTests.lean`. Re-investigation (`grep -n '^  theorem' opencv_opentrackio_proofs/MutationTests.lean`) found the extra match was line 6, a doc-comment reading "  theorems in PrincipalPointConversion and DistortionConversion are meaningful." — prose, not a declaration. The corrected count (34) matches `audit/ADVERSARIAL_LEAN_AUDIT.md §5.1`'s independently-reported figure exactly, cross-validating both this audit's corrected methodology and that prior audit's finding.
```
$ ls opencv_opentrackio_proofs/Pipeline/*.lean | wc -l
31
$ grep -rh '^theorem \|^lemma ' opencv_opentrackio_proofs/Pipeline/*.lean | wc -l
171
$ ls openlensio_semantics/*.lean | wc -l
12
```

### Pipeline/ per-file breakdown (theorem+lemma count)
```
ForwardConjugacy.lean:1  InverseConjugacyApplication.lean:2  FullImageInjectivity.lean:3
IterationErrorBounds.lean:3  KinectGlobalDenominator.lean:3  PixelIffCorrectedY.lean:1
PixelIffCorrected.lean:2  PixelIff.lean:1  PixelAccuracy2D.lean:5  PixelIterationBounds.lean:3
PixelIffY.lean:1  PixelIffHelpers.lean:5  PixelIffHelpersY.lean:6  RationalDistortionBounds.lean:7
PixelSufficiency.lean:1  RadialPipeline.lean:1  PixelSufficiencyY.lean:1  RationalDistortionBridge.lean:5
RationalDistortionExamples.lean:13  RationalDistortionInjectivity.lean:7  RationalRadialBounds.lean:11
RealCalibrationExamples.lean:7  RealCalibrationKinectImproved.lean:14  RealCalibrationExamplesImproved.lean:21
SignedCubicBounds.lean:10  SignedCubicBoundsGlobal.lean:4  TightBoundsInjectivity.lean:3
TightBoundsWithDenominator.lean:18  TightBoundsNoDenominator.lean:12
InverseConjugacyExample.lean:0  OpenTrackIOModel.lean:0  OpenCVModel.lean:0
```
Sum = 171 (confirmed by independent `wc -l` of the combined grep output above).

### openlensio_semantics exact declaration list
```
$ grep -rhn '^theorem \|^lemma ' openlensio_semantics/*.lean
```
25 declarations, listed in full in `FINDINGS_REGISTER.md` DOC-004.

### Harness execution
```
$ lake env lean --run opentrackio_parser/HarnessMain.lean
PASS  protocol decoder
PASS  positive rational decoder
PASS  transform decoder
PASS  camera decoder
PASS  lens decoder
PASS  sample decoder
PASS  roundtrip: empty sample
PASS  roundtrip: sample with id
PASS  normalize: protocol-only json
PASS  normalize: encoded shell
all harness checks passed
```
No `[[lean_exe]]` target found in `lakefile.toml` (`grep -n "lean_exe" lakefile.toml` → no output), confirming the documented packaging decision.

### Darwin version check (relevant to the documented "Darwin 25.3.0" linker-incompatibility claim)
```
$ uname -a
Darwin Mac 27.2.0 Darwin Kernel Version 27.2.0 ... RELEASE_ARM64_T8132 arm64
```
This audit's host is Darwin 27.2.0, not the 25.3.0 referenced in `docs/laps/opentrack-parser-proof/executable-harness/proof-plan.md:80` and `proof-review.md:34`. No `[[lean_exe]]` target exists to re-test the specific linker failure on this host; since the workaround path (`lake env lean --run`) was confirmed working and is the only documented/intended execution path, this version difference does not affect any finding — recorded for completeness since the audit brief asks to verify platform-specific claims where feasible.

### Battery-tester execution attempt
```
$ cd battery-tester && python3 run.py
Writing report to: battery-tester-2026-11-29-1.txt
Done. 0 pass, 59 diverge, 13 missing across 4 fixture(s).
```
Report inspected: every `python` column value is `null` across all 4 canonical fixtures; `cpp-mosys` column values present and plausible.
```
$ python3 -c "import sys; sys.path.insert(0, '.'); import adapters.python_adapter as pa"
Traceback (most recent call last):
  ...
  File ".../ris-osvp-metadata-camdkit/src/test/python/parser/opentrackio_lib.py", line 13, in <module>
    from cbor2 import loads
ModuleNotFoundError: No module named 'cbor2'
$ python3 -c "import camdkit"
ModuleNotFoundError: No module named 'camdkit'
$ pip3 show camdkit opentrackio ris-osvp-metadata-camdkit
WARNING: Package(s) not found: camdkit, opentrackio, ris-osvp-metadata-camdkit
$ find . -iname "requirements*.txt" -o -iname "pyproject.toml" -o -iname "setup.py"
(no output, excluding .lake/)
$ pip3 install cbor2 -q
error: externally-managed-environment (PEP 668) — blocked, not forced
```
**Limitation recorded:** this audit did not pass `--break-system-packages` or create a virtualenv to force the dependency installation, since doing so would modify the host Python environment beyond the repository under audit without clear authorization to do so for that purpose. The "17 of 18 fields agree" claim in `battery-tester/README.md` was therefore neither confirmed nor refuted by this audit — reported as unverifiable-in-this-environment, consistent with the audit brief's instruction not to equate inaccessible evidence with evidence of failure.

### camdkit key-name bug verification
```
$ cd ~/github/ris-osvp-metadata-camdkit && git log -1 --format="%H %ai"
dc56404c573209ee0dd2c3bd0829625f79f0eef5 2026-10-10 14:01:25 -0400
$ grep -n "focalLength\|focal_length" src/test/python/parser/opentrackio_lib.py
405:    def get_focal_length(self):
$ <read lines 395-419>
```
Confirmed: `get_focal_length()` reads `self.pd["lens"]["pinholeFocalLength"]` — the normative key — not `lens.focalLength`. This is the same file the battery-tester's `python_adapter.py` imports (confirmed by the `ModuleNotFoundError` traceback's own file path, above).

## External references checked

- OpenTrackIO JSON schema `distortion.model` field description: not independently re-fetched from `ris-pub.smpte.org` by this audit (network access not exercised); this audit relied on the repository's own quoted transcription (`docs/specification-questions.md:188-199`), which itself states it was "verified directly against the schema published at ris-pub.smpte.org, and independently against the local `ris-osvp-metadata-camdkit` checkout's tracked `src/test/resources/classic/subschemas/lens.json`." This audit did not re-verify the schema text against the live URL; it is recorded here as unverified-by-this-audit, not confirmed.
- SMPTE RIS "Conversion of OpenCV to OpenTrackIO" paper: not independently re-fetched; this audit relied on the repository's own transcribed formulas and did not re-derive the source paper's mathematics from an independently obtained copy.
- OpenLensIO v1.0.1 PDF: the repository's own self-disclosed version-provenance note (`openlensio_semantics/README.md:221-226`) was read and is reported as-is in `FINDINGS_REGISTER.md` DOC-011; the PDF itself (`docs/OpenLensIO_v1-0-1.pdf`) was not re-opened by this audit to independently confirm its cover-page text.

## Unavailable dependencies

- `cbor2` Python package (required transitively by `battery-tester`'s Python adapter via the sibling `ris-osvp-metadata-camdkit` checkout) — not installed in this environment; installation blocked by PEP 668 externally-managed-environment protection and not forced.
- No C++ toolchain / `opentrackio-cpp` build was independently exercised in this audit beyond noting that the battery-tester report's `cpp-mosys` column returned plausible, non-null values (implying its adapter executed successfully without this audit needing to separately build it).

## Unresolved questions carried forward (not resolved by this audit, per the audit brief's instructions)

- SQ-CV-06 (tangential F vs. F² conversion) and SQ-CV-07 (U→D vs. D→U direction) remain open per the repository's own tracking; this audit did not attempt to resolve either, consistent with the brief's instruction not to silently resolve external specification ambiguities.
- Whether `battery-tester`'s documented "17 of 18 fields agree" figure is currently accurate once the missing dependency is correctly installed — genuinely unknown to this audit, not inferred in either direction.

## Limitations affecting confidence

- The 259 files under `docs/laps/` were not individually read; this audit's confidence in their internal quality rests on (a) spot-checking several (`whole-repo-review/audit-report.md` in full, `y-pixel-equivalence` and `nonconstructive-left-inverse` referenced but not opened in full, `tangential-conversion-physical-fix` referenced via the specification-questions register) and (b) the consistent, high quality of every LAPS artifact that *was* read, which is suggestive but not proof of uniform quality across all 259.
- The 7 `audit/*.md` reports covering the `Pipeline/` real-calibration and numerical-inversion extensions (DOC-002's "ample documentation elsewhere" claim) were confirmed to exist and to be substantial (238-909 lines each) by `wc -l`, and their section headers were read for `ADVERSARIAL_LEAN_AUDIT.md`, but their content was not independently verified theorem-by-theorem against the corresponding `Pipeline/*.lean` files in this audit. The claim "this work is documented elsewhere, just not linked from the top level" should be understood as "substantial, titled, appropriately-scoped documents exist," not as "every one of the ~150 theorems in those 26 files was individually re-checked against its corresponding `audit/*.md` paragraph."
- This audit's own theorem-counting methodology (`grep -E '^(theorem|lemma) '`) will undercount any declaration not starting at column 0 (e.g., one declared inside an indented `namespace`/`section` block using 2-space indentation that isn't exactly `theorem `/`lemma ` at line start preceded by nothing). It correctly **excludes** `private theorem`/`private lemma` declarations, since those lines begin with `private`, not `theorem`/`lemma` — this is the intended behavior, not a gap: `grep -rc '^private theorem\|^private lemma' --include="*.lean" . | grep -v ":0"` found 34 private declarations repository-wide (30 in `opentrackio_parser/` — mostly helper lemmas in `NumericLiteralRoundtrip.lean` — plus 2 each in `openlensio_semantics/` (`InjectivityModel.lean`, `FovModel.lean`) and `opencv_opentrackio_proofs/`). Every documentation claim audited in this report (e.g., "21 public theorems," "40 mutation-test theorems") is explicitly phrased in terms of *public* theorems, so excluding `private` declarations from the 339-total count is the methodologically correct comparison, not an oversight. (An earlier draft of this note incorrectly stated that no `private` declarations exist anywhere in the repository, based on a grep that checked only `^private theorem`/`^private def`, omitting `^private lemma`; this was caught and corrected before publishing this report.)
