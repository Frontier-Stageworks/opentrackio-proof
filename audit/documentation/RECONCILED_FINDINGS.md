# Reconciled Findings — opentrackio-proof Documentation Remediation

Authoritative reconciliation of `DOCUMENTATION_AUDIT.md`, `AUDIT_EVIDENCE.md`,
`CLAIMS_TRACEABILITY_MATRIX.md`, `FINDINGS_REGISTER.md`, `REMEDIATION_PLAN.md`,
`VERIFICATION_SCOPE.md` (the "original audit", all in this directory),
`AUDIT_PEER_REVIEW.md` (the "peer review"), `audit/ADVERSARIAL_LEAN_AUDIT.md` and its
LAPS companion `docs/laps/adversarial-audit-p0-p1/audit-report.md` (the "historical
adversarial audit", 2026-11-19/20), and the current repository source — against each
other and against direct mechanical re-verification performed for this document.

This document does not silently rewrite any of the above. It is the authoritative
account of what is currently true, how the sources disagree, and which specific
claims in each source are superseded. The source documents remain as historical
records; see `docs/laps/whole-repo-review/`'s banners and this document's own
corrections below for the pattern.

**Audited/reconciled against:** commit `3ae7a86bafc41191aa103fd81567b3836972c9ea`
(unchanged since the original audit and peer review — all three passes, including
this one, examine the same commit). `lake build`: exit 0, 8409 jobs, re-confirmed
during this reconciliation.

---

## 1. What this reconciliation re-verified mechanically, and how

Everything in §2–§4 below that is marked **(mechanically reconfirmed)** was
independently re-derived during this reconciliation pass, not taken from any prior
document on trust:

- `lake build` re-run to completion: exit 0, 8409 jobs.
- `#print axioms` re-run via `lake env lean --run` against a generated scratch file,
  for the 3 theorems the peer review's PR-001 named, the theorem PR-002 concerns, and
  26 additional principal/headline theorems spanning all four proof areas (not merely
  spot-checked against the peer review's own report — independently invoked). This is
  now a repeatable, mechanized check: `scripts/generate_inventory.py`, output in
  `docs/generated/theorem-inventory.md`.
- `NormalizationTheorems.lean` and `VersionEncoder.lean` read in full; proof terms
  (not only doc comments) inspected directly.
- A grep-driven closure search for every file citing the `native_decide`-tainted
  roundtrip theorems, to find the *complete* contamination set rather than the
  peer review's named subset (see finding **REC-001** below).
- `README.md:71` and the `opencv_opentrackio_proofs/Pipeline/` directory listing,
  re-checked directly (confirms PR-003, PR-004).
- `battery-tester/README.md` read in full (confirms a correction to DOC-006 — see
  **REC-002** below).
- `opentrackio_parser/README.md`'s existing `WellFormedSampleJson` framing, and its
  two documentation links, read directly (confirms a correction to DOC-002's
  citation pattern and finds an unrelated broken-link defect — see **REC-003**).

---

## 2. Disposition of PR-001 through PR-004 (peer review)

### PR-001 — `native_decide` trust-base propagation: **CONFIRMED, and incomplete as scoped by the peer review itself**

The peer review correctly identified, via its own `#print axioms` run, that
`encodeSample_roundtrip`, `sampleNormalize_idempotent`, and
`normalization_under_wellFormed` carry `Lean.ofReduceBool`-derived axioms, contradicting
`CLAIMS_TRACEABILITY_MATRIX.md` row 3.1/3.6 and `VERIFICATION_SCOPE.md` §1/§2's framing
of these as standard-axiom-set theorems. **Mechanically reconfirmed** in this
reconciliation, exactly: all three carry `propext, Classical.choice, Quot.sound` plus
10 `encodeVersionDigit_roundtrip._native.native_decide.ax_1_{1..10}` ground-term axioms.

**New in this reconciliation:** a grep-driven closure search (every file citing
`encodeSample_roundtrip`, `encodeVersionDigit_roundtrip`, `encodeVersionValue_roundtrip`,
or `encodeProtocol_roundtrip`) found the contamination set is larger than PR-001 named.
Two further public theorems in `NormalizationTheorems.lean` — `sampleNormalize_encodeSample`
and `encodedSample_stable` — also cite `encodeSample_roundtrip` directly and were
**mechanically confirmed** (not merely inferred from the citation) to carry the same 10
extra axioms. The complete, exhaustively-verified contamination set is 8 declarations:

| Declaration | File | Extended axiom set? |
|---|---|---|
| `encodeVersionDigit_roundtrip` | `VersionEncoder.lean` | yes (direct `native_decide` use) |
| `encodeVersionValue_roundtrip` | `VersionEncoder.lean` | yes |
| `encodeProtocol_roundtrip` | `VersionEncoder.lean` | yes |
| `encodeSample_roundtrip` | `SampleEncoder.lean` | yes |
| `sampleNormalize_idempotent` | `NormalizationTheorems.lean` | yes |
| `sampleNormalize_encodeSample` | `NormalizationTheorems.lean` | yes — **not named by PR-001** |
| `normalization_under_wellFormed` | `NormalizationTheorems.lean` | yes |
| `encodedSample_stable` | `NormalizationTheorems.lean` | yes — **not named by PR-001** |

`wellFormed_normalize_eq_encode` (`NormalizationTheorems.lean`) does **not** carry the
extended axiom set — mechanically confirmed (its proof cites only `sampleNormalize` and
`hd`, never `encodeSample_roundtrip`). This matters because PR-002 (below) concerns
exactly this theorem and a sibling that *does* carry the extension; the two must not be
conflated when correcting documentation.

This closure search exhausted the citation graph: `grep` for citations of all four
tainted `VersionEncoder`/`SampleEncoder` theorems across every `.lean` file in the
repository returns exactly `VersionEncoder.lean`, `NormalizationTheorems.lean`,
`SampleEncoder.lean`, and `HarnessMain.lean` (the last is executable/`IO` code that
*runs* `encodeSample_roundtrip`-adjacent logic at runtime, not a theorem with its own
axiom dependency — not applicable to this table). No other file in the repository cites
any of the four tainted declarations, so no further propagation exists to find.

**Disposition:** Confirmed, superseding both the original audit (`VERIFICATION_SCOPE.md`
§1/§2, `CLAIMS_TRACEABILITY_MATRIX.md` 3.1/3.6) and PR-001's own scope (which named 3 of
the 8). Corrected in live documentation: `README.md`, `opentrackio_parser/README.md`,
`docs/limitations.md`, and `docs/maps/correctness-assurance.md` § 7 (now the canonical
statement — see §6 below) all state the full 8-theorem set. `docs/generated/theorem-inventory.md`
makes this mechanically reproducible going forward.

### PR-002 — Unused `WellFormedSampleJson` hypothesis: **CONFIRMED**

**Mechanically reconfirmed** by direct inspection of `NormalizationTheorems.lean`'s proof
terms (not merely the peer review's transcription): both `wellFormed_normalize_eq_encode`
and `normalization_under_wellFormed` bind `WellFormedSampleJson j` anonymously (`_`), and
their proof terms (`simp only [sampleNormalize, hd]` and
`simp only [sampleNormalize, hd, encodeSample_roundtrip]` respectively) cite neither the
hypothesis nor anything derived from it. Both theorems hold from `decodeSample j = .ok s`
alone.

**Disposition:** Confirmed. `opentrackio_parser/README.md` already carried an accurate
framing of this before this reconciliation ("a domain label — it marks intended
application rather than doing load-bearing proof work"); the root `README.md:92-95` and
the in-file comment at `NormalizationTheorems.lean:60` did not, and both have been
corrected to match. The theorem statements and proof bodies were **not** changed (per
this task's operating constraints); only the framing in documentation and doc-comments.
A theorem-strengthening opportunity (dropping the unused hypothesis entirely, or proving
a genuinely stronger well-formedness-dependent variant) is recorded as an engineering
follow-up, not performed here — see `ENGINEERING_FOLLOWUP.md`.

### PR-003 — Fabricated `README.md:71` citation in DOC-002: **CONFIRMED**

**Mechanically reconfirmed**: `README.md` line 71 falls inside the mutation-test
paragraph; no "### Pipeline/ — 3 theorems" heading or Pipeline/-theorem-count claim
exists anywhere in the top-level `README.md` (confirmed by grep: the file's only two
"Pipeline" mentions are unrelated prose, neither a count claim). DOC-002's substantive
finding (the 171-vs-3 gap) is unaffected — it is independently supported by
`opencv_opentrackio_proofs/README.md:71-83` and `docs/proof-map.md:41-47`, both of which
do make the false "3 theorems" claim and both of which have been corrected (§5 below).

**Disposition:** Confirmed. No corresponding "historical record" exists to preserve for
this one (it is a citation error inside the original audit's own `FINDINGS_REGISTER.md`,
which is itself preserved unedited as a historical record per this task's operating
constraints) — the correction lives here and in the fact that the two *valid* citations
were the ones acted on.

### PR-004 — `Pipeline/` file count: **CONFIRMED**

**Mechanically reconfirmed**: `ls opencv_opentrackio_proofs/Pipeline/*.lean | wc -l` → 32,
not 31. The original audit's own evidence table (`AUDIT_EVIDENCE.md`'s per-file
breakdown) already listed 32 filenames and summed to 171 correctly; "31" was a
transcription slip in the prose summary, not a different source count. The 171-declaration
total is correct and unaffected.

**Disposition:** Confirmed, informational. `opencv_opentrackio_proofs/Pipeline/README.md`'s
new "Extensions" table (added by this remediation) states 32 throughout.

---

## 3. Disposition of DOC-001 through DOC-011 (original audit)

| ID | Original finding | Reconciliation disposition |
|---|---|---|
| DOC-001 | "40 mutation-test theorems" should be 34 | **Confirmed, now corrected** in all 8 live locations (§5). Historical audit documents (`audit/ADVERSARIAL_LEAN_AUDIT.md`, `docs/laps/adversarial-audit-p0-p1/`) correctly discuss "40" as the finding itself and were left unedited. |
| DOC-002 | `Pipeline/` 171 vs. 3 declarations | **Confirmed**, with one citation corrected per PR-003 and one count corrected per PR-004. Severity: this reconciliation agrees with the peer review's downgrade recommendation (Critical → High) — the gap is a discoverability defect for proofs that exist, build, and are documented one directory level away, not a soundness risk. Now corrected: see §5 (`Pipeline/README.md`'s new extensions table, `opencv_opentrackio_proofs/README.md`, `docs/proof-map.md`). |
| DOC-003 | Whole-repo inventory stale (145 vs. 339) | **Confirmed**, now corrected with an explicit staleness banner on both `docs/laps/whole-repo-review/` files rather than a silent rewrite, per this task's historical-preservation constraint. `docs/generated/theorem-inventory.md` is the current count going forward. |
| DOC-004 | `openlensio_semantics` 21 vs. 25 theorems | **Confirmed**, now corrected in `README.md` and `openlensio_semantics/README.md`, including the 5 previously-undocumented declarations added to the "What is proved" section. |
| DOC-005 | camdkit bug tense inconsistency | **Confirmed**, now corrected to past tense with the fix commit cited (`8ffe4d5`) in `README.md` and the short verification paper. |
| DOC-006 | battery-tester reproducibility gap | **Confirmed in part, corrected in part — see REC-002 below.** The core reproducibility gap (no pinned dependency manifest; the adapter's silent null-field failure mode on import error) is real and independently reconfirmed. But the claim that "no instruction anywhere in `battery-tester/README.md`... mentions installing `cbor2`" is **false** — see REC-002. |
| DOC-007 | `defaultTargets` gap — already fixed | Reconfirmed fixed; no action. |
| DOC-008 | `sorry`/`admit` absence | Reconfirmed accurate; no action. |
| DOC-009 | `native_decide` trust caveat not surfaced at top level | **Confirmed, and its scope corrected** — the original finding named only `encodeVersionDigit_roundtrip` "and its dependents" without naming them; this reconciliation's REC-001/PR-001 finding gives the complete, named, 8-theorem list now reflected in `README.md`, `opentrackio_parser/README.md`, `docs/limitations.md`, and the canonical `docs/maps/correctness-assurance.md` § 7. |
| DOC-010 | No automated documentation-consistency check | **Addressed** — `scripts/generate_inventory.py` and `scripts/check_doc_consistency.sh` (Phase 8 of this remediation). |
| DOC-011 | OpenLensIO spec version provenance ambiguity | Reconfirmed as an accurately self-disclosed open item; no correction needed (per the original audit's own, correct, assessment). |

---

## 4. New findings from this reconciliation, not present in any prior document

### REC-001 — Incomplete `native_decide` contamination scope in both prior audits

See PR-001 above. Both the original audit's `DOC-009` and the peer review's `PR-001`
under-scoped the contamination set (1 theorem named; then 3). The complete,
exhaustively-grep-verified set is 8. This is now the authoritative figure; see
`docs/maps/correctness-assurance.md` § 7 (canonical) and `docs/generated/theorem-inventory.md`
(mechanically regenerable).

### REC-002 — DOC-006's "no setup instruction exists" claim is factually incorrect

`battery-tester/README.md` (at the audited commit, unchanged since commit `c971fe2`,
well before any audit in this chain) **does** contain a "Setup → Python dependencies"
section reading `pip install cbor2 jsonschema hypothesis pytest` — confirmed by direct
read and by `git log -p --follow` on the file. The original `DOCUMENTATION_AUDIT.md` and
`FINDINGS_REGISTER.md` (DOC-006) state "No instruction anywhere in `battery-tester/README.md`
or the root `README.md`... mentions installing `cbor2`," which is false as written.

This is not a trivial nitpick: the original audit's own `AUDIT_EVIDENCE.md` command
transcript shows it running `pip3 install cbor2 -q`, which only makes sense as an attempt
to follow that exact README instruction — i.e., the original audit's own evidence log is
internally inconsistent with its own prose/findings-register characterization of the same
episode. The real, surviving defect is narrower than DOC-006 stated: there is a one-line
manual instruction, but (a) no machine-readable manifest file existed to `pip install -r`
(now added: `battery-tester/requirements.txt`), (b) the instruction does not account for
PEP-668 externally-managed-Python environments (now addressed in
`battery-tester/README.md`'s setup section), and (c) the Python adapter's behavior on an
import failure — silently resolving every field to `null` rather than raising a visible
error — remains a genuine, confirmed, *reproduced* defect (both the original audit and
this reconciliation's spot-check of the README's own instructions independently hit
PEP 668 and observed the same silent-null failure mode). Item (c) is a code-behavior fix,
out of scope for this documentation-only pass; recorded in `ENGINEERING_FOLLOWUP.md`.

**Disposition:** DOC-006 is downgraded from "confirmed as stated" to "confirmed in its
behavioral-defect half, corrected in its documentation-gap half." The acceptance
criterion in the original `REMEDIATION_PLAN.md` R7 ("pin dependencies, document setup")
is satisfied by `battery-tester/requirements.txt` and the updated setup section.

### REC-003 — Two broken relative Markdown links in `opentrackio_parser/README.md`

Found by the new link-validation check in `scripts/check_doc_consistency.sh`, not by any
prior audit pass: `opentrackio_parser/README.md`'s "Further reading" section linked to
`../docs/opentrack-parser-proof/...` (missing the `laps/` path segment); the files
actually live at `../docs/laps/opentrack-parser-proof/...`. Both links were broken at the
audited commit. Corrected in this pass; the tooling now prevents recurrence.

### REC-004 — Stale "not yet written" future-work claims in `opencv_opentrackio_proofs/README.md`

Not flagged by any prior audit: the "Future work" section claimed the y-pixel-equivalence
proof was "not yet written," when `Pipeline/PixelIffY.lean` and its 3 sibling files (9
declarations total, `opencv_openlensio_full_pipeline_pixel_iff_y` among them) already
existed at the audited commit and are separately acknowledged elsewhere in the same
repository (`docs/maps/correctness-assurance.md` §3.3's "now formally proved," and
DOC-002/finding 1.8 in `CLAIMS_TRACEABILITY_MATRIX.md`). This is the same
consolidation-debt pattern DOC-002 describes, recurring in a different document. Corrected.

---

## 5. Live documents corrected by this remediation pass

Mechanical count corrections (R1, DOC-001 — "40" → "34"): `README.md`,
`docs/specification-questions.md`, `docs/maps/system-assurance-map.md`,
`docs/maps/correctness-assurance.md` (4 instances), `docs/maps/evidence-matrix.md`
(2 instances), `docs/maps/property-register.md`, `docs/maps/assurance-case.md`,
`docs/opentrackio-proof-summary.md` (2 instances).

Tense/framing corrections (R2, DOC-005): `README.md`, `docs/opentrackio_verification_short_paper.md`.

Count and content corrections (R3, DOC-004): `README.md`, `openlensio_semantics/README.md`
(count 21→25; 5 previously-undocumented declarations added with accurate descriptions).

Trust-boundary corrections (R0/R0b, PR-001/PR-002/DOC-009/REC-001): `README.md`,
`opentrackio_parser/README.md`, `docs/limitations.md`, `docs/maps/correctness-assurance.md`
§ 7, `NormalizationTheorems.lean` (doc-comment only — no proof-body or statement change).

Discoverability corrections (R4, DOC-002/PR-003/PR-004):
`opencv_opentrackio_proofs/Pipeline/README.md` (new "Extensions" table covering all 32
files / 171 declarations), `opencv_opentrackio_proofs/README.md` (scoped heading +
corrected "future work"), `docs/proof-map.md` (scoped opening claim + pointer).

Staleness banners (R5, DOC-003): `docs/laps/whole-repo-review/audit-report.md`,
`docs/laps/whole-repo-review/proof-review.md`.

Dependency/setup corrections (R7, DOC-006/REC-002): `battery-tester/README.md`,
new `battery-tester/requirements.txt`.

Link fix (REC-003): `opentrackio_parser/README.md`.

---

## 6. Canonical verification scope document

Per this remediation's Phase 6, **`docs/maps/correctness-assurance.md` is designated the
single canonical public-facing verification-scope document.** It pre-existed this
remediation, was independently praised by the original audit as "the strongest single
document in the repository... the template other top-level documents are brought into
alignment with," and its structure already matched the required distinctions (exact-real
proofs / conditional guarantees / native-computation dependencies / external assumptions /
residual risk / trusted base). Its § 7 ("Trusted Base") has been corrected by this
remediation to state the complete, mechanically-verified `native_decide` contamination
set (REC-001/PR-001) rather than the original, incomplete framing.

`audit/documentation/VERIFICATION_SCOPE.md` (one of the original audit's six
deliverables) is **not** independently maintained going forward — its §1/§2 claims are
superseded by `docs/maps/correctness-assurance.md` § 7 as corrected here, and by
`CLAIMS_TRACEABILITY_MATRIX.md` rows 3.1/3.6 as corrected by the peer review. Both
original documents are preserved unedited as historical audit records; this section is
the explicit superseding correction the operating constraints require in place of
silently rewriting them.

---

## 7. What this reconciliation did not re-verify

- The ~150 declarations across the 26 `Pipeline/` extension files (real-calibration,
  numerical-inversion, bounded-invertibility) were not re-checked theorem-by-theorem
  against their corresponding `audit/*.md` reports — consistent with every prior audit's
  own stated scope limitation. Their existence, declaration counts, and clean build are
  mechanically confirmed (`docs/generated/theorem-inventory.md`); their individual
  mathematical content is not re-derived here.
- The 259 files under `docs/laps/` were not individually re-read in full; two were
  spot-checked in prior passes (`y-pixel-equivalence`, `undistort-invertibility`) and
  found current.
- `battery-tester`'s "17 of 18 fields agree" differential result remains unreproduced in
  this environment (now with a documented, pinnable dependency path — `requirements.txt`
  — but this reconciliation did not itself install `cbor2` into a virtualenv and re-run
  the harness to completion).
- SQ-CV-06 and SQ-CV-07 remain open, exactly as both prior audits found; this
  reconciliation did not attempt to resolve either.
