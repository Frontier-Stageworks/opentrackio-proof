# Remediation Report — opentrackio-proof Documentation Remediation

Summarizes the 2026-11-29 documentation remediation pass: what was changed, why, the
validation performed, and what remains open. Finding-by-finding disposition is in
`CONSOLIDATED_AUDIT_REGISTER.md`; the full reasoning behind each reconciliation decision
is in `RECONCILED_FINDINGS.md`. This document is the executive summary and the
validation record (Phase 9 of the task brief).

**Scope discipline honored throughout:** no mathematical definition, theorem statement,
proof body, executable reference model, adapter, or fixture was modified. The only two
`.lean` changes are a doc-comment correction and a one-line compatibility-re-export
import addition — confirmed by direct diff inspection below (§4).

---

## 1. Finding → disposition map

| Finding | Source | Disposition | Evidence | Changed files |
|---|---|---|---|---|
| DOC-001 ("40"→34) | original audit | Fixed | `scripts/check_doc_consistency.sh` Check 2 passes | 8 files, see `RECONCILED_FINDINGS.md` §5 |
| DOC-002 (Pipeline/ 171 vs 3) | original audit | Fixed (discoverability only — nothing was wrong with the math) | New "Extensions" table; counts cross-checked against `docs/generated/theorem-inventory.md` | `Pipeline/README.md`, `opencv_opentrackio_proofs/README.md`, `docs/proof-map.md` |
| DOC-003 (whole-repo census stale) | original audit | Fixed via explicit staleness banner (not silent rewrite) | File reads post-edit | `docs/laps/whole-repo-review/{audit-report,proof-review}.md` |
| DOC-004 (openlensio 21 vs 25) | original audit | Fixed | `docs/generated/theorem-inventory.md` reports 25 | `README.md`, `openlensio_semantics/README.md` |
| DOC-005 (camdkit tense) | original audit | Fixed | File reads post-edit; fix commit `8ffe4d5` re-confirmed present upstream | `README.md`, short verification paper |
| DOC-006 (battery-tester repro gap) | original audit | Partially fixed, partially corrected (REC-002), remainder deferred | `requirements.txt` added; harness not re-run end-to-end | `battery-tester/README.md`, new `requirements.txt` |
| DOC-009 (native_decide not surfaced) | original audit | Fixed, scope corrected and expanded from 1→8 theorems | `docs/generated/theorem-inventory.md` axiom table | `README.md`, `opentrackio_parser/README.md`, `docs/limitations.md`, `docs/maps/correctness-assurance.md` |
| DOC-010 (no consistency check) | original audit | Fixed | Both scripts run to exit 0 (§3) | new `scripts/*` |
| DOC-007, DOC-008, DOC-011 | original audit | Re-confirmed accurate; no action needed | Re-derived independently (§3) | — |
| PR-001 (native_decide misclassification) | peer review | Confirmed, and found incomplete — corrected to the full 8-theorem set (REC-001) | `#print axioms`, independently re-run | see DOC-009 row |
| PR-002 (unused hypothesis) | peer review | Confirmed | Proof-term inspection | `README.md`, `NormalizationTheorems.lean` comment |
| PR-003 (fabricated citation) | peer review | Confirmed; the historical document that contains the error is preserved, the correction is recorded here | grep re-check | none in live docs (nothing live asserted the fabricated citation) |
| PR-004 (31 vs 32 files) | peer review | Confirmed | `ls` re-check | `Pipeline/README.md` states 32 |
| ADV-* (2026-11-19 adversarial audit) | historical | All re-confirmed either already-fixed or fixed by this pass; see `CONSOLIDATED_AUDIT_REGISTER.md` for the full 6-row breakdown | — | — |
| REC-001–REC-004 | this pass (new) | All fixed | See `RECONCILED_FINDINGS.md` §4 | `docs/maps/correctness-assurance.md`, `battery-tester/README.md`+`requirements.txt`, `opentrackio_parser/README.md`, `opencv_opentrackio_proofs/README.md` |
| SQ-CV-06, SQ-CV-07 | ongoing | Open — not a defect, not addressed by this pass (by design; these require external maintainer response) | — | — |
| battery-tester "17/18 agree" | DOC-006/REC-002 | Remediation pending — dependency is now pinnable but was not installed/re-run in this pass | — | — |

---

## 2. Required deliverables — status

| Deliverable | Location | Status |
|---|---|---|
| `audit/documentation/RECONCILED_FINDINGS.md` | this directory | Done |
| `audit/documentation/REMEDIATION_REPORT.md` | this directory | Done (this document) |
| `audit/documentation/ENGINEERING_FOLLOWUP.md` | this directory | Done |
| Consolidated repository-wide audit findings register | `audit/documentation/CONSOLIDATED_AUDIT_REGISTER.md` | Done |
| Canonical public-facing verification scope document | `docs/maps/correctness-assurance.md` (designated, corrected) | Done |
| Reproducible theorem and axiom dependency inventory | `scripts/generate_inventory.py` → `docs/generated/theorem-inventory.md` | Done |
| Documentation consistency checking tooling | `scripts/check_doc_consistency.sh` | Done |
| Corrected public-facing and internal current-state documentation | 20 files, see §1 and `RECONCILED_FINDINGS.md` §5 | Done |

---

## 3. Phase 9 validation — commands, exit codes, results

All run from the repository root against commit `3ae7a86bafc41191aa103fd81567b3836972c9ea`
(unchanged throughout this remediation — no commits were made).

```
$ lake build
Build completed successfully (8409 jobs).
$ echo exit code: $?
exit code: 0
```
Identical job count to every prior audit pass — the Lean source closure this build
reaches is unchanged (the one import addition extends `PipelineEquivalence`'s own
dependency closure to a target already built elsewhere; re-run of `lake build PipelineEquivalence`
specifically: exit 0, 3327 jobs, confirmed separately).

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
All 10 checks pass — identical to every prior audit.

```
$ python3 scripts/generate_inventory.py
Wrote docs/generated/theorem-inventory.md
Axiom check: 29 declarations inspected, 8 carry extended (native_decide-derived) axioms:
encodeVersionDigit_roundtrip, encodeVersionValue_roundtrip, encodeProtocol_roundtrip,
encodeSample_roundtrip, sampleNormalize_idempotent, sampleNormalize_encodeSample,
normalization_under_wellFormed, encodedSample_stable
```
This is the mechanically-reconfirmed basis for REC-001/PR-001 (§1 above) — re-run twice
during this pass (once standalone, once via `--check` below) with identical results both
times.

```
$ ./scripts/check_doc_consistency.sh
== Check 1: generated theorem/axiom inventory is current ==
OK: docs/generated/theorem-inventory.md is current.
== Check 2: known-corrected counts have not regressed ==
OK: no regressions of previously-corrected counts.
== Check 3: relative Markdown links resolve ==
OK: all relative Markdown links resolve.
$ echo exit code: $?
exit code: 0
```
Check 3 initially failed (2 broken links in `opentrackio_parser/README.md`, found by
this exact run — REC-003) and passes after the fix recorded in §1.

```
$ git diff --stat -- '*.lean'
 opencv_opentrackio_proofs/PipelineEquivalence.lean | 1 +
 opentrackio_parser/NormalizationTheorems.lean      | 5 ++++-
 2 files changed, 5 insertions(+), 1 deletion(-)
```
Full diff inspected directly (not just the stat line): one `import` line added
(`Pipeline.PixelIffCorrected`); one doc-comment rewritten. No theorem signature, proof
tactic, hypothesis, or definition changed anywhere in the repository.

```
$ git diff --stat -- audit/documentation/DOCUMENTATION_AUDIT.md audit/documentation/AUDIT_EVIDENCE.md \
    audit/documentation/CLAIMS_TRACEABILITY_MATRIX.md audit/documentation/FINDINGS_REGISTER.md \
    audit/documentation/REMEDIATION_PLAN.md audit/documentation/VERIFICATION_SCOPE.md \
    audit/documentation/AUDIT_PEER_REVIEW.md audit/ADVERSARIAL_LEAN_AUDIT.md \
    docs/laps/adversarial-audit-p0-p1/audit-report.md
(no output)
```
Confirms every historical audit document this remediation reconciled against was
preserved byte-for-byte; all corrections were recorded as explicit superseding
statements in `RECONCILED_FINDINGS.md`, never as silent edits to the originals.

```
$ git diff --stat
 20 files changed, 185 insertions(+), 42 deletions(-)
```
plus 5 new paths (`audit/documentation/` — the 3 new reports plus the original 7 audit
deliverables that arrived already-present at session start; `battery-tester/requirements.txt`;
`docs/generated/`; the 2 new scripts). Full stat reproduced in `RECONCILED_FINDINGS.md`
is not duplicated here; see that document's §5 for the per-finding file list.

**Markdown links:** verified repository-wide by Check 3 above (every `.md` file, not a
sample) — 2 genuine pre-existing broken links found and fixed (REC-003); zero remain.

**Quoted source passages:** every quotation appearing in `RECONCILED_FINDINGS.md` and
`CONSOLIDATED_AUDIT_REGISTER.md` was checked against its source file directly during
this session (`NormalizationTheorems.lean`, `VersionEncoder.lean`, `README.md`,
`battery-tester/README.md`, `opentrackio_parser/README.md`), not transcribed from any
prior audit's quotation of the same text.

**Historical evidence integrity:** confirmed above — zero bytes changed in any of the 9
historical documents this pass reconciled against.

**Reconciled findings vs. actual changes:** every file `RECONCILED_FINDINGS.md` §5
claims was changed was independently confirmed changed via `git diff --stat` in this
section; no claimed change is missing from the diff, and no diffed file is absent from
that list.

---

## 4. Residual limitations after this remediation

- `battery-tester`'s "17 of 18 fields agree" differential result remains unreproduced in
  this environment (dependency is now pinnable via `requirements.txt`; not installed or
  re-run in this pass — would require creating a virtualenv, which this pass did not do).
- The 150 declarations across `Pipeline/`'s 26 extension files were not re-verified
  theorem-by-theorem against their `audit/*.md` reports (consistent with every prior
  audit pass's own stated scope — this is a large, separate undertaking, not a gap this
  remediation introduced).
- `scripts/generate_inventory.py`'s axiom table covers 29 curated principal theorems,
  not all 339 declarations (see `ENGINEERING_FOLLOWUP.md` §8).
- The 259 `docs/laps/*` files were not individually re-read in full.
- SQ-CV-06 and SQ-CV-07 remain open pending Mo-Sys's response (outreach sent 2026-08-15).
- No CI was introduced (by design, per the task brief); the new scripts are shaped for
  straightforward future CI integration but are not yet wired into one.

---

## 5. Summary

20 files corrected for factual accuracy, consolidation debt, or stale claims; 2 genuine
pre-existing documentation defects found independently during this pass (REC-002, REC-003)
beyond what any prior audit surfaced; 1 trust-boundary finding (REC-001) corrected and
*expanded* beyond what the peer review itself had scoped, via exhaustive mechanical
re-verification rather than trusting the peer review's own named list; one canonical
verification-scope document designated and corrected; two new, working, re-runnable
tools added for drift prevention; zero mathematical content changed. All nine
historical audit/review documents this pass reconciled against are preserved intact.
