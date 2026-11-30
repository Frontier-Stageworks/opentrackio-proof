# Engineering Follow-Up — opentrackio-proof

Issues surfaced by the 2026-11-29 documentation remediation (see
`RECONCILED_FINDINGS.md`, `CONSOLIDATED_AUDIT_REGISTER.md`) that require changes
beyond documentation. None of these were implemented by this pass — its operating
constraints excluded modifying theorem statements, proof bodies, executable
semantics, adapters, or fixtures. Each item below states the issue, why it wasn't
fixed here, and a recommended next step.

---

## 1. Unused `WellFormedSampleJson` hypothesis (theorem-strengthening opportunity)

**Issue:** `wellFormed_normalize_eq_encode` and `normalization_under_wellFormed`
(`opentrackio_parser/NormalizationTheorems.lean`) both bind `WellFormedSampleJson j`
anonymously and don't use it. The true, more general statement is provable from
`decodeSample j = .ok s` alone.

**Options:**
- (a) Drop the hypothesis and restate both theorems in terms of `decodeSample j = .ok s`
  alone — strictly more general, same proof.
- (b) Keep the hypothesis but add a comment explaining it's intentionally retained
  (e.g., as a stable public API surface other call sites may already depend on, or
  anticipating a future strengthening that *would* need it).
- (c) Investigate whether a genuinely stronger, well-formedness-*dependent* theorem is
  possible and worth adding as a new, separately-named declaration (e.g., something
  that uses `WellFormedSampleJson` to establish a property `decodeSample j = .ok s`
  alone cannot) — this would not replace the existing theorems, just add one that
  actually needs the hypothesis.

**Why not fixed here:** Changing the theorem statement (even to a strictly more
general one) is a proof-body change, explicitly out of scope for a documentation-only
remediation pass.

**Recommendation:** (a) is the simplest and most honest fix if no future strengthening
is planned; (c) is worth a short LAPS-governed investigation if the project wants
`WellFormedSampleJson` to eventually do real work in this file.

---

## 2. Reducing `native_decide` trust-base scope (8 theorems currently extended)

**Issue:** `encodeVersionDigit_roundtrip` uses `native_decide` because `decide` gets
stuck on the `toString`/`String.toNat?` string-boundary roundtrip. This propagates
`Lean.ofReduceBool`-derived axioms into 7 other public theorems (see
`RECONCILED_FINDINGS.md` § 2, REC-001).

**Is this worth eliminating?** Not obviously. `native_decide`'s trust extension here
is narrow (compiler/FFI correctness for two specific, simple string operations, not an
arbitrary native computation), disclosed, and the alternative — a hand-proved
`decide`-compatible roundtrip lemma for `toString`/`String.toNat?` on `Fin 10`, or a
from-scratch kernel-reducible digit encoder — is realistic but nontrivial engineering
for a narrow trust gain. This repository's own `NumericLiteralRoundtrip.lean` already
contains a related nontrivial standalone lemma (`nat_repr_toNat?_some`) proving decimal
rendering and `String.toNat?` are inverses for all naturals — reusing or adapting that
lemma's approach for the 10-digit `Fin 10` case specifically (rather than the general
natural-number case) may be enough to replace the `native_decide` call with `decide` or
`simp`/`omega`, eliminating all 8 theorems' trust extension in one change.

**Why not fixed here:** Proof-body change, out of scope.

**Recommendation:** Worth attempting in a dedicated LAPS slice; low risk (the statement
doesn't change, only the proof), bounded scope (one theorem's proof), and removes the
repository's only non-standard-axiom dependency. Not urgent — the current disclosure is
accurate and complete after this remediation.

---

## 3. Unpinned dependencies: `ris-osvp-metadata-camdkit`, `opentrackio-cpp`

**Issue:** `battery-tester`'s Python adapter imports from a sibling checkout
(`~/github/ris-osvp-metadata-camdkit`) by relative path, not a versioned package
dependency; similarly for the C++ `opentrackio-cpp` build. Neither sibling repository's
commit is pinned or recorded anywhere machine-readable in this repository.

**Why not fixed here:** Out of scope for a documentation-only pass, and changing how
sibling repositories are referenced could affect build/CI configuration, which the
task's operating constraints also exclude.

**Recommendation:** Record the expected sibling-repo commit (or tag) in
`battery-tester/README.md` and/or a lockfile-style manifest, so "reproduce the
differential result" has a fully specified starting point, not just "whatever commit
happens to be checked out in the sibling directory."

---

## 4. Battery-tester Python adapter: silent failure on import error

**Issue:** When `cbor2` (or any transitive import) is missing, `adapters/python_adapter.py`
currently resolves every field to `null` rather than raising a visible, top-line error.
This renders as "massive implementation divergence" in the report — indistinguishable,
without investigation, from a genuine mass disagreement between implementations.
Reproduced independently in this remediation pass's REC-002 finding (and, before that,
by the original documentation audit and by this remediation's own attempt to follow the
now-documented setup instructions).

**Why not fixed here:** Adapter-implementation change, explicitly excluded by this
task's operating constraints ("Do not repair adapter implementation defects during this
task").

**Recommendation:** Have the adapter catch `ImportError`/`ModuleNotFoundError` at
startup and exit with a clear, distinguishable "dependency missing" message (or a
distinct report status, e.g. `ADAPTER_UNAVAILABLE`, rather than `DIVERGE` with all-null
fields) before attempting to parse any fixture. Low-risk, localized change.

---

## 5. Differential-testing failure classification

**Issue:** The battery-tester's report format does not currently distinguish between
(a) a genuine field-level semantic divergence between two working implementations,
(b) an adapter that failed to execute at all (see item 4), and (c) a fixture the adapter
doesn't support. All three currently render as some flavor of "diverge" or "missing."

**Why not fixed here:** Adapter/harness-implementation change, out of scope.

**Recommendation:** Introduce an explicit per-field or per-fixture status enum
(`AGREE` / `DIVERGE` / `ADAPTER_UNAVAILABLE` / `UNSUPPORTED_FIXTURE`) in the report
format, so a reader (or a future CI gate) can distinguish "found a real bug" from
"the test didn't actually run."

---

## 6. CI and reproducible build infrastructure

**Issue:** No `.github/` directory or equivalent CI configuration exists. Every build,
test, and differential-testing result in this repository's documentation is produced by
a manual run, confirmed only by periodic manual/audit re-execution.

**Why not fixed here:** The task brief explicitly excludes introducing CI workflows
during this remediation ("Do not introduce CI workflows during this task, but design
the tooling for straightforward future CI integration").

**Recommendation:** The two scripts added by this remediation
(`scripts/generate_inventory.py --check`, `scripts/check_doc_consistency.sh`) are
already shaped for direct CI use — each exits nonzero on drift and prints a specific,
actionable diagnostic. A minimal future CI workflow would run: `lake build`,
`scripts/check_doc_consistency.sh`, and (optionally) the parser harness
(`lake env lean --run opentrackio_parser/HarnessMain.lean`). This is the single highest-
leverage follow-up item — every mechanical finding in this remediation (and in both
prior audits) would have been caught automatically, at the commit that introduced it,
by this combination.

---

## 7. Remaining formal verification gaps (not defects — recorded for completeness)

These are pre-existing, correctly-disclosed scope boundaries, not newly discovered
problems. Recorded here only because the task brief asks for "remaining formal
verification gaps" explicitly, and because future engineering work should know they
exist before assuming they don't:

- No end-to-end theorem connects a parsed OpenTrackIO JSON sample to the
  OpenLensIO/OpenCV pixel-pipeline equivalence theorems — the three proof areas
  (parser, OpenLensIO semantics, OpenCV conversion) are each internally sound but
  proved independently, with no composing theorem across all three.
- `denominatorNonzero`/`hden` (the radial-denominator-nonzero domain predicate) remains
  a free, undischarged hypothesis throughout most of `opencv_opentrackio_proofs/Pipeline/`;
  `openlensio_semantics/InjectivityModel.lean`'s `radialScale_hScaleInj` already shows
  the *pattern* for constructively discharging a related hypothesis from explicit
  coefficient-sign conditions — extending that pattern to `hden` itself across the
  pipeline theorems is unfinished, pre-existing work (tracked internally as
  SQ-OL-01/SQ-CV-02).
- No error-bound theorem connects the exact-real `undistortPoint` to the Float
  executable oracle (`undistortPoint_float`) anywhere in the repository.
- SQ-CV-06 and SQ-CV-07 remain genuinely open pending external maintainer response
  (see `CONSOLIDATED_AUDIT_REGISTER.md`).

None of these require action from this engineering-follow-up document beyond staying
visible; they are already accurately disclosed in `docs/limitations.md` and
`docs/specification-questions.md`, and this remediation did not find any case where
they were *mis*-disclosed.

---

## 8. Extending the mechanical axiom inventory to full coverage — RESOLVED 2026-11-29

**Issue (as originally recorded):** `scripts/generate_inventory.py`'s axiom-dependency
table covered a curated list of ~29 principal/headline theorems, not all 339 public
declarations in the repository.

**Resolution:** Implemented in the assurance-infrastructure-hardening pass — see
`audit/ASSURANCE_INFRASTRUCTURE_HARDENING.md`. `scripts/generate_inventory.py` now
inspects all 373 project-owned theorem/lemma declarations (339 public + 34 private,
every one `discover_decls()` finds), not a curated subset. The original recommendation
("generate the theorem list programmatically from a full declaration scan") undersold
the real obstacle: a declaration name alone is not enough to invoke `#print axioms`
correctly from outside its own file — `private` declarations are not resolvable by
short name from a different module's scope at all, and namespace-qualified names
resolve ambiguously without tracking the enclosing `namespace` block. The actual fix
calls `Lean.collectAxioms` directly on each declaration's resolved kernel `Name`
(obtained by cross-referencing the regex-discovered name against the Lean elaborator's
own environment metadata — module origin, `private`-mangling, namespace qualification —
rather than guessing the mangled name from the source text). This mechanically confirmed,
across the full 373-declaration set and not merely the previously-curated 29, that
exactly 8 declarations carry the `native_decide` extension and zero carry `sorryAx` —
the same answer the manual citation-graph closure search (REC-001) found, now backed by
exhaustive inspection rather than curation plus a grep-driven closure argument.
