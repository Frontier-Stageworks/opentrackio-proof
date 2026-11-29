# Remediation Plan — opentrackio-proof Documentation

Prioritized by severity from `FINDINGS_REGISTER.md`. All items are documentation-only corrections; none require modifying Lean proofs, definitions, fixtures, or build configuration (the underlying code is not implicated by any finding except DOC-006, where the *adapter's error-handling behavior* is the subject, not any proof).

---

## Priority 1 — Immediate factual corrections (do first, each is a single-fact fix)

### R1. Correct the "40 mutation-test theorems" count to "34" (DOC-001)

**Files to change:**
- `README.md:57`
- `docs/specification-questions.md:157`
- `docs/maps/system-assurance-map.md:31`
- `docs/maps/correctness-assurance.md:76,81,141,201`
- `docs/maps/evidence-matrix.md:66,181`
- `docs/maps/property-register.md:75`
- `docs/maps/assurance-case.md:103`
- `docs/opentrackio-proof-summary.md:242,507`

**Change:** Replace every instance of "40 mutation-test theorems" / "40 explicit mutation tests" / "Forty mutation-test theorems" with "34". No other wording in these sentences needs to change — the surrounding claims about what the theorems establish are accurate.

**Acceptance criteria:** `grep -rn "40 mutation\|40 explicit mutation\|Forty mutation" --include="*.md" .` (excluding `.lake/` and this audit's own `audit/documentation/` files, which correctly discuss the historical "40" as a finding) returns zero matches outside of findings-register-style discussion of the defect itself. `grep -c '^theorem ' opencv_opentrackio_proofs/MutationTests.lean` continues to return 34, confirming the correction matches source.

### R2. Correct the camdkit bug description to past tense (DOC-005)

**Files to change:**
- `README.md:191-193`
- `docs/opentrackio_verification_short_paper.md:25`

**Change:** Replace "the harness currently finds a key-name defect" with "the harness previously found and attributed a key-name defect... now fixed upstream," matching `docs/maps/correctness-assurance.md:203`'s existing, accurate phrasing.

**Acceptance criteria:** All three documents describing this episode use consistent past-tense framing; re-reading `ris-osvp-metadata-camdkit/src/test/python/parser/opentrackio_lib.py`'s `get_focal_length()` at time of correction to confirm it still reads `pinholeFocalLength` (re-verify rather than assume, in case the dependency has moved again).

### R3. Correct the `openlensio_semantics` theorem count from 21 to 25, and add the 5 missing theorems to the "What is proved" list (DOC-004)

**Files to change:**
- `README.md:126`
- `openlensio_semantics/README.md:4` and its "What is proved" section (lines 27-137)

**Change:** Update the count. Add short entries for `sensorRadius_nonneg`, `radialScale_mul_strictMono`, `radialScale_hScaleInj`, `undistortSub_injective_pure_radial`, and `undistortSub_nonconstructive_left_inverse_pure_radial` to the existing "Invertibility and injectivity" subsection, consistent with the style already used for the other `InjectivityModel.lean` theorems there.

**Acceptance criteria:** `grep -rhn '^theorem \|^lemma ' openlensio_semantics/*.lean | wc -l` (25) matches the documented count; every name in that output appears somewhere in `openlensio_semantics/README.md`.

---

## Priority 2 — Corrections to overstated or outdated verification-scope claims

### R4. Reconcile `opencv_opentrackio_proofs/Pipeline/` documentation with its actual 31-file, 171-declaration content (DOC-002)

**Files to change:**
- `opencv_opentrackio_proofs/Pipeline/README.md` — expand the "Files" table (currently 5 files) to either list all 31 files or, at minimum, add a new section "Extensions beyond the core iff theorem" pointing to the relevant `audit/*.md` reports and `docs/laps/` subdirectories for: real-calibration validation, numerical-inversion certification, bounded-domain invertibility, rational-distortion bounds/injectivity, inverse conjugacy, y-pixel equivalence.
- `opencv_opentrackio_proofs/README.md` — update "### `Pipeline/` — 3 theorems" to reflect that this describes only the core as-published result, with a pointer to the expanded `Pipeline/README.md`.
- `docs/proof-map.md` — either (a) extend the "Full pipeline equivalence (`Pipeline/`)" table to list the additional theorems, or (b) if full enumeration is judged too large for this document's intended grain, change its opening line from "Maps every public theorem" to something scoped accurately (e.g., "Maps every headline/as-published public theorem; see `audit/*.md` for the real-calibration and numerical-inversion extensions"), so the document's own completeness claim stops being false.

**Acceptance criteria:** A new reader following only `README.md` → `opencv_opentrackio_proofs/README.md` → `Pipeline/README.md` can discover, without searching the repository, that the real-calibration and numerical-inversion work exists and where to find it.

### R5. Refresh or explicitly supersede the whole-repository declaration inventory (DOC-003)

**Files to change:** `docs/laps/whole-repo-review/proof-review.md`, `docs/laps/whole-repo-review/audit-report.md`

**Change:** Either (a) re-run the inventory against the current checkout (339 declarations, 97 files) and update both files with a new dated entry, keeping the 2026-05-24 entry as clearly-marked history; or (b) if the project has moved to a pure per-campaign review model and no longer intends to maintain a periodically-refreshed whole-repo total, add an explicit banner to both files: "Historical snapshot as of HEAD b859352 (2026-05-24) — not maintained; current per-area counts are tracked in [wherever that now lives]."

**Acceptance criteria:** No document in the repository presents a whole-repository declaration total without either being current (re-verified by `grep` within the last review cycle) or explicitly labeled historical.

### R6. Add the `native_decide`/`Lean.ofReduceBool` trust caveat to the top-level parser documentation (DOC-009)

**Files to change:** `README.md` (the "Key properties proved" bullet list under `opentrackio_parser`), `opentrackio_parser/README.md`

**Change:** One sentence: "`encodeVersionDigit_roundtrip` and its dependents use `native_decide`, extending the trust base to include `Lean.ofReduceBool`; see `VersionEncoder.lean` for the full disclosure. All other roundtrip theorems in this directory rest on the standard Mathlib axiom set only."

**Acceptance criteria:** A reader of the top-level parser documentation alone (without opening `.lean` source) can correctly state which roundtrip theorems share the kernel-only trust base and which do not.

---

## Priority 3 — Missing documentation

### R7. Document the `battery-tester` Python dependency and improve its failure mode (DOC-006)

**Files/artifacts to add:**
- `battery-tester/requirements.txt` pinning `cbor2` (and any other transitive dependency discovered by running `pip install` in a clean virtualenv and recording what was needed).
- One line in `battery-tester/README.md`'s setup section: `pip install -r requirements.txt` (or equivalent for the `ris-osvp-metadata-camdkit` sibling checkout's own dependencies, if that is where `cbor2` is actually required — confirm which repository should own the pin before adding it).

**Behavioral note (adapter robustness, not a documentation fix, but closely related):** Consider having `adapters/python_adapter.py` surface the `ModuleNotFoundError` (or any import failure) as an explicit top-line error in the report rather than silently resolving every field to `null`. This is flagged here because it directly affects whether R7's documentation fix would even be noticed as necessary by someone hitting the failure — currently the symptom (mass "DIVERGE") doesn't point at the cause.

**Acceptance criteria:** A fresh clone, following only the documented setup steps in a clean environment with no prior camdkit/battery-tester installation, reproduces results consistent with `battery-tester/README.md`'s stated "17 of 18 fields agree," or the documentation is corrected if the true current figure differs once dependencies are correctly installed.

---

## Structural improvements

### R8. Add an automated documentation-consistency check (DOC-010)

A minimal version, runnable in CI once CI exists (see R9), or as a pre-commit/manual script in the meantime:

```sh
#!/usr/bin/env bash
# scripts/check-doc-counts.sh — fails if documented theorem counts drift from source.
set -euo pipefail
cd "$(dirname "$0")/.."

check() {
  local label="$1" path="$2" expected="$3"
  local actual
  actual=$(grep -rhE '^(theorem|lemma) ' $path | wc -l | tr -d ' ')
  if [ "$actual" != "$expected" ]; then
    echo "MISMATCH: $label — documented $expected, actual $actual" >&2
    exit 1
  fi
  echo "OK: $label ($actual)"
}

check "openlensio_semantics"                "openlensio_semantics/*.lean"              25
check "opencv_opentrackio_proofs (all)"      "opencv_opentrackio_proofs/**/*.lean"      231
check "opentrackio_parser"                   "opentrackio_parser/*.lean"                 67
check "inverse_approximation"                "inverse_approximation/*.lean"              16
check "MutationTests.lean"                   "opencv_opentrackio_proofs/MutationTests.lean" 34
```

This single script, had it existed and been run even manually before each commit touching a `.lean` file, would have caught DOC-001 and DOC-004 at the moment they were introduced, and would catch any future regression of DOC-007 (the lakefile `defaultTargets` fix). Extend the `expected` values as a one-line update whenever a deliberate change to theorem count is made — the point is that the update becomes a visible, reviewable diff instead of a silent drift.

### R9. Add minimal CI

No `.github/workflows` exists. At minimum: a workflow that runs `lake build` on push/PR (catching any future build regression — there is none today, but there is also no automated check that there stays none) and the script from R8. This is a structural recommendation, not a request to add CI enforcement of the mathematical content itself, which would be a larger undertaking outside this audit's scope.

### R10. Reduce documentation duplication between `docs/proof-map.md`, `opencv_opentrackio_proofs/README.md`, `openlensio_semantics/README.md`, and `README.md`

These four documents currently restate overlapping theorem lists independently, which is the structural reason the same stale counts (DOC-001, DOC-004) appear in multiple places that then drift independently. Consider making `docs/proof-map.md` the single source of truth for theorem-name-to-file mappings, with the per-area READMEs linking to relevant sections of it rather than re-listing. This is a larger restructuring than R1-R7 and should be sequenced after the immediate factual corrections, not instead of them.

---

## Suggested sequencing

1. R1, R2, R3 — single-fact corrections, no design decisions required, do immediately.
2. R6 — single-sentence addition, no design decisions required.
3. R7 — requires deciding which repository should own the `cbor2` pin; otherwise mechanical.
4. R4, R5 — require a judgment call on how much of the `Pipeline/` extension work to surface at the top level vs. link to; recommend starting with the "add a pointer" minimal version in R4/R5 and deferring full enumeration to R10's larger restructuring.
5. R8, R9, R10 — structural, can proceed in parallel with or after 1-4; R8 has the highest leverage-to-effort ratio of the structural items and should not wait for R9/R10.

## Acceptance criteria for the remediation pass as a whole

- Every count in `FINDINGS_REGISTER.md`'s "Critical"/"High"/"Medium" rows is either corrected to match source or the source is confirmed to have changed to match the documentation (i.e., no finding is closed by re-asserting the original wrong number).
- `scripts/check-doc-counts.sh` (R8) exists and passes against the post-remediation checkout.
- A re-run of this audit's own methodology (the `grep`/`find` commands in `AUDIT_EVIDENCE.md`) against the post-remediation commit produces zero new DOC-00x findings in the Critical/High/Medium bands.
