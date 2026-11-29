# Peer Review of the Documentation Audit — opentrackio-proof

An independent review of `audit/documentation/{DOCUMENTATION_AUDIT,FINDINGS_REGISTER,CLAIMS_TRACEABILITY_MATRIX,VERIFICATION_SCOPE,AUDIT_EVIDENCE,REMEDIATION_PLAN}.md` (the "original audit"), re-verifying its claims against the current repository rather than accepting its conclusions. Every command the original audit ran was re-run independently; every cited line number was re-read at the source; the headline Lean theorems were re-inspected directly; and `#print axioms` was run against the theorems the original audit characterized by trust level, rather than relying on a textual `grep` for `native_decide`.

## Audited commit

- Commit: `3ae7a86bafc41191aa103fd81567b3836972c9ea` (branch `main`) — identical to the original audit's audited commit; this repository's HEAD has not moved, so every finding below is directly comparable, not re-derived against a moved target.
- `lake build` re-run independently: exit 0, `Build completed successfully (8409 jobs)` — matches the original audit exactly.

## Verdict

The original audit's **mechanical count-based findings (DOC-001, DOC-003, DOC-004, DOC-005, DOC-006, DOC-007, DOC-008)** independently reproduce exactly, down to individual cited line numbers. This is genuinely careful work for that class of claim.

However, the original audit's own central thesis — stated in its Executive Summary — is that the repository's weaknesses are confined to "counts and currency," and that "no instance was found of a top-level document claiming kernel-checked status for something only empirically or `native_decide`-tested." **That specific claim is false.** This review found a confirmed instance, by directly printing Lean's axiom dependencies rather than grepping for the token `native_decide` — and found that the instance was already sitting, fully written up, inside a document (`audit/ADVERSARIAL_LEAN_AUDIT.md`) the original audit cites as having reviewed, in a section it chose not to read in full. A second, related finding (an unused "load-bearing" hypothesis) was sitting in the same unread section. Both are corrected below as PR-001 and PR-002. Two further, smaller citation/count errors internal to the original audit itself are corrected as PR-003 and PR-004.

None of this overturns the original audit's overall conclusion that the repository is unusually disciplined, that no `sorry`/`admit` exists, or that the build is reproducible. It does overturn the specific, load-bearing claim that the *trust-boundary* findings (as opposed to the *count* findings) were exhaustively checked. For a Lean-literate reader, PR-001 is the most consequential finding in either document, because it is exactly the category of error — "claims kernel-level confidence for a `native_decide`-tainted result" — that the original audit explicitly says it checked for and found zero instances of.

---

## PR-001 — `encodeSample_roundtrip` and two other theorems are falsely classified as standard-axiom-set; the original audit's own cited source already said otherwise

- **Severity:** High (reclassified upward from the original audit's silence/implicit "Fully supported" — see rationale below)
- **Confidence:** Confirmed, by direct `#print axioms` against the current checkout
- **Documents affected:** `CLAIMS_TRACEABILITY_MATRIX.md` row 3.1 (`encodeSample_roundtrip`) and row 3.6 (`normalization_under_wellFormed`); `VERIFICATION_SCOPE.md` §1 (lists `encodeSample_roundtrip` under "formally proved, kernel-checked, standard axiom set") and §2 ("native_decide... is the **only** such instance in the repository")
- **Source evidence (this review, independently run):**
  ```
  $ cat > /tmp/axiom_check.lean <<EOF
  import VersionEncoder
  import SampleEncoder
  #print axioms encodeSample_roundtrip
  EOF
  $ lake env lean --run /tmp/axiom_check.lean
  'encodeSample_roundtrip' depends on axioms: [propext, Classical.choice, Quot.sound,
   encodeVersionDigit_roundtrip._native.native_decide.ax_1_1, ... ax_1_10]
  ```
  Also reproduced for `sampleNormalize_idempotent` and `normalization_under_wellFormed` (`NormalizationTheorems.lean`) — same ten extra axioms. Traced structurally: `SampleEncoder.lean:226` cites `encodeProtocol_roundtrip` directly inside `encodeSample_roundtrip`'s own proof; `encodeProtocol_roundtrip` (`VersionEncoder.lean:50`) calls `encodeVersionValue_roundtrip`, which calls `encodeVersionDigit_roundtrip` (`VersionEncoder.lean:43`, `fin_cases d <;> native_decide`) — the repository's one and only `native_decide` use. `NormalizationTheorems.lean`'s two theorems in turn cite `encodeSample_roundtrip`.
- **The claim as written:** `CLAIMS_TRACEABILITY_MATRIX.md` row 3.1 states `encodeSample_roundtrip` is "Kernel-checked (standard Mathlib axiom set only — this specific theorem does not depend on the parser's one `native_decide` use, see 3.4)" and marks it **Fully supported**. Row 3.6 makes the same "Fully supported" claim for `normalization_under_wellFormed` without mentioning any extended trust base. `VERIFICATION_SCOPE.md` §1 lists `encodeSample_roundtrip` in the bucket of theorems depending "only on the standard Mathlib axiom set," and §2 states native_decide's use is "the **only** such instance" of an extended-trust-base theorem in the repository — both false, by the axiom printout above.
- **Why this matters more than a count error:** DOC-001 through DOC-006 in the original register are all "the document says N, the source says M" errors — important, but they do not change what kind of evidence a theorem constitutes. This one does: `encodeSample_roundtrip` is the headline theorem for the entire `opentrackio_parser` area (cited in `README.md`, the short verification paper, and `docs/proof-map.md` as the flagship roundtrip result), and the original audit's own "Verification-Scope Discrepancies" section specifically claims to have checked for exactly this failure mode — "claiming kernel-checked status for something only... `native_decide`-tested" — and reports finding none. This is the one place that check should have fired and did not.
- **Already known internally, and already missed by the original audit's own cited source:** `audit/ADVERSARIAL_LEAN_AUDIT.md` §3.5 (lines ~440–490) documents this exact propagation, including an identical `#print axioms` table, and its LAPS companion `docs/laps/adversarial-audit-p0-p1/audit-report.md` (committed in the same two commits, `bc43589`/`7110483`, 2026-11-20) lists it explicitly as a Low-severity Material Finding: *"`native_decide` (`VersionEncoder.lean:43`) propagates 10 extra compiler/FFI-trust axioms into `encodeSample_roundtrip`, `sampleNormalize_idempotent`, `normalization_under_wellFormed`."* The original documentation audit's own `AUDIT_EVIDENCE.md` states it read `audit/ADVERSARIAL_LEAN_AUDIT.md` "sections 1-8 headers, **§5 and §2.1 in full**" — i.e., it deliberately scoped its full reading to the mutation-test count (§5) and the lakefile-targets gap (§2.1), and never read §3 in full, where this finding already lived. It also never cites or appears to have opened `docs/laps/adversarial-audit-p0-p1/audit-report.md` at all, despite that file being the LAPS-protocol companion to the very document it does cite, committed in the same two commits.
- **Recommended correction:** Change `CLAIMS_TRACEABILITY_MATRIX.md` row 3.1's status from "Fully supported" to "Supported with qualifications," matching the existing, correctly-hedged treatment already given to row 3.4 (`encodeVersionDigit_roundtrip` itself). Add `encodeSample_roundtrip`, `sampleNormalize_idempotent`, and `normalization_under_wellFormed` to DOC-009's scope (currently it names only `encodeVersionDigit_roundtrip` and "its dependents" generically, without naming these three — a reader following DOC-009's own recommended fix text verbatim ("All other roundtrip theorems in this directory rest on the standard Mathlib axiom set only") would be writing a second false claim into `README.md`, since `encodeSample_roundtrip` is itself "a roundtrip theorem in this directory" and does not meet that bar). Correct `VERIFICATION_SCOPE.md` §1 and §2 accordingly.

## PR-002 — `WellFormedSampleJson` is an unused, vestigial hypothesis in two theorems the documentation frames as load-bearing on it

- **Severity:** Medium
- **Confidence:** Confirmed, by direct inspection of the current proof terms
- **Documents affected:** `README.md:92-93` ("`normalization_under_wellFormed` — normalization preserves decoded semantics for well-formed inputs"); `opentrackio_parser/NormalizationTheorems.lean:59-60`'s own comment ("Option A: for schema-clean JSON that decodes to s, normalization also decodes to s"); `CLAIMS_TRACEABILITY_MATRIX.md` row 3.6 (marks this "Fully supported... with the directional gap accurately disclosed")
- **Source evidence (current file, read in full by this review):**
  ```lean
  theorem wellFormed_normalize_eq_encode (j : JsonValue) (s : Sample)
      (_ : WellFormedSampleJson j) (hd : decodeSample j = .ok s) :
      sampleNormalize j = encodeSample s := by
    simp only [sampleNormalize, hd]

  theorem normalization_under_wellFormed (j : JsonValue) (s : Sample)
      (_ : WellFormedSampleJson j) (hd : decodeSample j = .ok s) :
      decodeSample (sampleNormalize j) = .ok s := by
    simp only [sampleNormalize, hd, encodeSample_roundtrip]
  ```
  Both `WellFormedSampleJson j` hypotheses are bound to `_` — anonymous, confirmed unused by both proof terms, which cite only `sampleNormalize`, `hd`, and `encodeSample_roundtrip`.
- **The actual content of the theorem, versus the documented framing:** Both theorems are true unconditionally for **any** `j` such that `decodeSample j = .ok s` — well-formedness does no logical work. This is not a vacuous-hypothesis problem in the sense of an impossible precondition (the theorem is not weaker than it looks); it is the reverse — the theorem is *more general* than its own name and surrounding prose claim, and a reader citing "normalization is proved safe specifically for well-formed inputs" is citing a precondition the kernel-checked proof shows is not load-bearing in that theorem. This is precisely a case of the documentation (and the in-file comment immediately above the theorem) misdescribing what a Lean hypothesis actually does — the class of error this review was specifically asked to check for.
- **Already known internally and already missed by the same unread section:** `audit/ADVERSARIAL_LEAN_AUDIT.md` §3.5 calls this out verbatim as a "P1 finding," explicitly naming the `README.md:92-93` contradiction, and its LAPS companion rates it a Medium "Material Finding" with the "Semantic Audit Summary" row "Comment/formal mismatch: **fail**." The original documentation audit's `CLAIMS_TRACEABILITY_MATRIX.md` row 3.6, instead, calls the same theorem "Fully supported... accurately disclosed" — the opposite conclusion, reached by not reading the section of its own cited source where the correct conclusion was already recorded.
- **Recommended correction:** Either drop the unused `WellFormedSampleJson j` hypothesis and restate both theorems in terms of `decodeSample j = .ok s` alone (the true, more general statement), or add a comment explaining why it is retained despite being redundant. Update `README.md:92-93`'s phrasing and `CLAIMS_TRACEABILITY_MATRIX.md` row 3.6 to stop presenting well-formedness as the operative precondition.

## PR-003 — DOC-002's `README.md:71` citation is fabricated; the quoted heading does not exist in that file

- **Severity:** Low (citation-accuracy defect in the audit itself; does not overturn DOC-002's substantive point, which survives on the other two correctly-cited documents)
- **Confidence:** Confirmed
- **Source evidence:**
  ```
  $ sed -n '65,80p' README.md     # top-level README, line 71 of 214 total
  ```
  Line 71 of the top-level `README.md` falls inside the mutation-test paragraph ("An additional 40 mutation-test theorems in `MutationTests.lean` prove..."). The heading `### Pipeline/ — 3 theorems` **does not appear anywhere in the top-level `README.md`** (confirmed by `grep -n "Pipeline" README.md` — only two unrelated hits, neither a heading). That exact heading does exist, correctly, at `opencv_opentrackio_proofs/README.md:71` — a *different* file that happens to share the same line number for an unrelated reason (coincidence of document length, not a shared source).
- **What this means for DOC-002:** `FINDINGS_REGISTER.md` DOC-002 cites three documents as jointly making the "3 theorems" claim: `README.md:71`, `opencv_opentrackio_proofs/README.md:71-83,106-125`, and `docs/proof-map.md:41-47`. This review confirms the latter two citations exactly (the heading, table, and "Maps every public theorem" opening line are all present and accurately quoted). The first is not — the top-level `README.md` never states a Pipeline/ theorem count at all; its only Pipeline-related content is the unqualified "the main pipeline equivalence result: the x-pixel outputs agree... iff `ws/w = fx`" sentence (line 42-43), which implies nothing about a theorem count. DOC-002's core finding (the `Pipeline/` directory's 32-file, 171-declaration extension is invisible from the two documents that do make an explicit, now-false completeness claim) is unaffected and remains Confirmed. The citation of `README.md:71` specifically should be removed or corrected — as written, a reader checking it would conclude the finding is partly unsupported, when in fact it is supported by the other two sources.
- **Recommended correction:** Remove `README.md:71` from DOC-002's documentation list, or replace it with an accurate description of what the top-level README does (and does not) imply about Pipeline/'s scope.

## PR-004 — `Pipeline/` contains 32 files, not 31; the original audit's own evidence table already shows this

- **Severity:** Informational (does not change the 171-declaration count or any downstream conclusion)
- **Confidence:** Confirmed
- **Source evidence:**
  ```
  $ ls opencv_opentrackio_proofs/Pipeline/*.lean | wc -l
  32
  ```
  reproduced independently by this review via both `ls` and `find`. `DOCUMENTATION_AUDIT.md`'s Executive Summary and `FINDINGS_REGISTER.md` DOC-002 both state "31 files." But `AUDIT_EVIDENCE.md`'s own "Pipeline/ per-file breakdown" table — the original audit's own primary evidence — lists 32 distinct filenames (count them: the table includes `InverseConjugacyExample.lean:0`, `OpenTrackIOModel.lean:0`, and `OpenCVModel.lean:0` alongside the other 29, for 32 total), and those 32 entries' counts correctly sum to 171. The "31" figure appears to be a simple arithmetic slip made when summarizing the table into prose, not a different, conflicting source count.
- **Recommended correction:** Change "31 files" to "32 files" in `DOCUMENTATION_AUDIT.md` and `FINDINGS_REGISTER.md` DOC-002. Low stakes, but worth fixing precisely because this audit's entire methodological claim is that every count it reports is independently grep/find-derived rather than copied — this one instance shows a count was transcribed from a table rather than re-derived, and transcription introduced exactly the kind of one-off error the audit's own Recommendation #1 (mechanize all counts) is designed to prevent.

---

## Findings independently re-verified and confirmed accurate (no correction needed)

To be specific about what *did* hold up under re-verification, not just what didn't:

- **DOC-001** ("40 mutation-test theorems" should be 34): re-verified `grep -c '^theorem ' MutationTests.lean` → 34. All 8 cited document/line-number pairs were individually re-read and match the quoted text exactly (`README.md:57`, `docs/specification-questions.md:157`, `docs/maps/system-assurance-map.md:31`, `docs/maps/correctness-assurance.md:76,81,141,201`, `docs/maps/evidence-matrix.md:66,181`, `docs/maps/property-register.md:75`, `docs/maps/assurance-case.md:103`, `docs/opentrackio-proof-summary.md:242,507`). Spot-checked three `MutationTests.lean` theorems directly (not just counted them) and confirmed they are genuine contradiction/degeneracy results, not vacuous or trivially true.
- **DOC-003** (whole-repo inventory stale, 145 vs. 339): re-verified the 339/97 total independently; re-read `docs/laps/whole-repo-review/audit-report.md` and `proof-review.md` and confirmed the cited 145/66/138+7 figures, commit `b859352`, and date 2026-05-24 are all accurately quoted. Also confirmed, as an additional point in the original audit's favor, that the stale document already contains its own self-aware note ("the whole-repo proof-review.md theorem count (138) is stale and should be updated to 145") — i.e., the staleness problem DOC-003 describes is itself a recurring pattern the project has flagged on itself before and not fully broken.
- **DOC-004** (openlensio_semantics 21 vs. 25): re-derived the full 25-name list independently via `grep -rhn '^theorem \|^lemma '`; the list matches the original audit's name-for-name exactly, including the theorem/lemma split (24/1).
- **DOC-005** (camdkit key-name bug, present tense vs. fixed): independently confirmed in the sibling `ris-osvp-metadata-camdkit` checkout that `get_focal_length()` reads `pinholeFocalLength`, fixed by commit `8ffe4d5` ("fix: get_focal_length reads lens.pinholeFocalLength not lens.focalLength (#210)", 2026-05-21). Additionally traced, via `git log -p --follow`, that the `README.md` line using present tense ("currently finds") was added 2026-05-19 — two days *before* the camdkit fix landed, meaning the claim was accurate when written and has simply not been revisited since. This corroborates the original audit's "explanation" paragraph with evidence the original audit did not itself present.
- **DOC-006** (battery-tester `cbor2` reproducibility gap): independently re-ran `python3 run.py` in the same environment and reproduced the identical failure mode (`ModuleNotFoundError: No module named 'cbor2'`, ultimately `0 pass, 59 diverge, 13 missing`). Also confirmed no `requirements.txt`/`pyproject.toml`/venv exists anywhere under `battery-tester/` or the sibling camdkit checkout, and that a stray `__pycache__/python_adapter.cpython-315.pyc` present in the working tree is untracked and was generated by this review's own repro attempt (not evidence of a prior successful run with the dependency present).
- **DOC-007/DOC-008** (lakefile defaultTargets fix confirmed; sorry/admit absence confirmed): independently re-derived both — 65 `[[lean_lib]]` targets with zero diff against `defaultTargets`; 8 `sorry` text hits, all in comments, zero actual tactic/term uses; zero `admit`; zero custom `axiom` declarations.
- **Build reproducibility**: `lake build` re-run to completion in this review, exit 0, `8409 jobs` — exact match.
- **Private-declaration accounting** (`AUDIT_EVIDENCE.md`'s limitations note): independently re-derived 34 private theorem/lemma declarations split 30/2/2 across `opentrackio_parser`/`openlensio_semantics`/`opencv_opentrackio_proofs` — matches exactly.
- **Headline theorem hypothesis characterizations**: `opencv_openlensio_full_pipeline_pixel_iff` was read in full; the `hp : p1 ≠ 0 ∨ p2 ≠ 0` hypothesis (used only in the forward direction) and the `hden` denominator-nonzero hypothesis (an unconditional, undischarged free hypothesis, not derived from any coefficient bound) are exactly as the original audit's `VERIFICATION_SCOPE.md`/`CLAIMS_TRACEABILITY_MATRIX.md` describe them. `VersionEncoder.lean` was read in full; the `native_decide` trust-caveat comment is accurate as far as it goes (it correctly scopes the risk to the three theorems in its own file — it simply doesn't know, or wasn't checked against, who calls those theorems next). The `inverse_approximation/InverseApproximation.lean` Banach-fixed-point comment ("sufficient contraction threshold, not shown necessary... standalone fact, independent of OpenCV/OpenTrackIO units") was read and matches `VERIFICATION_SCOPE.md` §1's characterization exactly.
- **No new mutation-test, injectivity, or conversion theorem was found to be vacuous, statement-laundered, or circularly hypothesized** in this review's own spot checks — consistent with the original audit's conclusion on this point, and with the independent prior finding of the same thing in `audit/ADVERSARIAL_LEAN_AUDIT.md`'s "Semantic Audit Summary" table (all rows pass except the two already discussed in PR-001/PR-002).
- **SQ-CV-06 / SQ-CV-07 hedging**: confirmed both are still recorded "open"/"submitted" with no reply, consistent with the outreach date (2026-08-15) on record. The original audit's assessment that the repository never crosses from "open question" to "accepted correction" language was independently spot-checked against `docs/specification-questions.md` and `docs/limitations.md` and found accurate.

## Additional unaddressed items, already on record internally, that the original audit did not surface

These were not invented by this review — they are pre-existing, still-open "low" items from `audit/ADVERSARIAL_LEAN_AUDIT.md` §3.5 that remain true at the audited commit and that the documentation audit did not carry forward into its own `FINDINGS_REGISTER.md`, despite citing the file they come from:

- `README.md:42-43`'s one-sentence headline statement of the pipeline iff ("the x-pixel outputs agree for all normalised inputs if and only if `ws/w = fx`") omits the `hp : p1 ≠ 0 ∨ p2 ≠ 0` caveat, which is needed for the forward (→) direction and is stated only in the separate "Claim scope" paragraph immediately below. Confirmed still present, unchanged, at the audited commit.
- `opencv_opentrackio_proofs/PipelineEquivalence.lean` (the "compatibility re-export" module) imports `Pipeline.OpenCVModel`, `RadialPipeline`, `PixelSufficiency`, `PixelIffHelpers`, and `PixelIff`, but not `Pipeline.PixelIffCorrected` — confirmed by direct read of the file. A consumer who does `import PipelineEquivalence` alone does not get the corrected-tangential investigation theorems into scope, with no comment in the file noting the omission.

Both are Low severity and were already correctly triaged as such internally; they are listed here only because a documentation audit whose stated purpose is to catch exactly this class of gap should have caught them given it cites the document they live in.

## Severity calibration note

One judgment call, offered as a recommendation rather than a confirmed error: `DOC-002` ("Pipeline/ undocumented, 171 vs. 3") is rated **Critical** in the original register. Every other finding in that register that shares its root cause (stale-count-in-top-level-document) is rated High or lower. This review's view is that Critical should be reserved for defects that could cause a reader to trust an unsound, non-existent, or vacuous proof as sound; DOC-002, however large the magnitude, is a *discoverability* gap for proofs that genuinely exist, build, and are extensively documented one directory level down — it does not by itself put any correctness claim at risk. Recommend downgrading DOC-002 to High and treating PR-001 (above) as the audit's only Critical/High-severity *trust-boundary* finding, since that is the one that actually bears on whether a reader's confidence in a specific headline theorem's evidentiary strength is justified.

## No findings retracted

Every original finding (DOC-001 through DOC-011) was checked and none is a false positive, a duplicate, or internally contradictory; none rests on a misread Lean hypothesis in the direction of overclaiming theorem strength (the one hypothesis-related issue found, PR-002, is the opposite — underclaiming generality by framing an unused hypothesis as necessary). No finding in the original register alleges OpenTrackIO/OpenLensIO specification nonconformance beyond what the repository's own hedged open-question register already claims; this review found no unsupported nonconformance allegation to flag.

---

## Revised severity summary

| ID | Finding | Severity | Status |
|---|---|---|---|
| PR-001 | `encodeSample_roundtrip`/`sampleNormalize_idempotent`/`normalization_under_wellFormed` falsely classified as standard-axiom-set in `CLAIMS_TRACEABILITY_MATRIX.md`/`VERIFICATION_SCOPE.md`; already documented in the audit's own cited source, unread section | **High** | New (this review) |
| PR-002 | Unused `WellFormedSampleJson` hypothesis in two normalization theorems contradicts "load-bearing" framing in `README.md`/in-file comment | Medium | New (this review) |
| DOC-002 | `Pipeline/` 171 vs. 3 declarations, undocumented at consolidated level | High *(recommend downgrade from Critical — see calibration note)* | Confirmed; one of its three citations is wrong (PR-003) |
| DOC-001 | "40" vs. 34 mutation-test theorems, 8 locations | High | Confirmed exactly, all 8 citations verified |
| DOC-003 | Whole-repo inventory stale (145 vs. 339) | High | Confirmed exactly |
| DOC-004 | openlensio_semantics 21 vs. 25 theorems | Medium | Confirmed exactly, full name list verified |
| DOC-005 | camdkit bug tense inconsistency | Medium | Confirmed, with added provenance (fix landed 2 days after the claim was written) |
| DOC-006 | battery-tester reproducibility gap | Medium | Confirmed, independently reproduced |
| PR-003 | DOC-002's `README.md:71` citation is fabricated | Low | New (this review) |
| PR-004 | "31 files" should be "32" in Pipeline/ count | Informational | New (this review) |
| DOC-009 | native_decide trust caveat not surfaced at top level | Low → **should absorb PR-001's broader scope** | Confirmed but incomplete — see PR-001 |
| DOC-007, DOC-008, DOC-010, DOC-011 | (various, informational/low) | Unchanged | Confirmed accurate as originally stated |
| — | Missing `hp` caveat in README headline sentence; `PipelineEquivalence.lean` import gap | Low | Pre-existing internal findings the documentation audit did not carry forward |

## Recommendation

Treat `REMEDIATION_PLAN.md` R1–R10 as still valid and worth doing. Add two items ahead of R6 (which currently understates the native_decide scope):

- **R0 (new, do before R6):** Correct `CLAIMS_TRACEABILITY_MATRIX.md` row 3.1, row 3.6, and `VERIFICATION_SCOPE.md` §1/§2 to reflect that `encodeSample_roundtrip`, `sampleNormalize_idempotent`, and `normalization_under_wellFormed` all carry the `native_decide`-derived axioms. Rewrite R6's proposed one-sentence fix so it does not itself introduce a new false claim ("All other roundtrip theorems in this directory rest on the standard Mathlib axiom set only") — it must name these three theorems as exceptions, not just `encodeVersionDigit_roundtrip`'s immediate dependents.
- **R0b:** Resolve the unused `WellFormedSampleJson` hypothesis per `audit/ADVERSARIAL_LEAN_AUDIT.md` §3.5's own recommended action (drop it, or document why it is retained), and update `README.md:92-93` accordingly.

Both are mechanical, single-fact-pattern fixes in the same spirit as R1–R3, and both are already fully specified — derivation, exact line numbers, and recommended fix — in `audit/ADVERSARIAL_LEAN_AUDIT.md` §3.5, which only needed to be read past §2.1.
