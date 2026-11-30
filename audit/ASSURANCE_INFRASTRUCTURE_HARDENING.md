# Assurance Infrastructure Hardening — opentrackio-proof

Focused hardening pass on the repository's own assurance tooling
(`scripts/generate_inventory.py`) and on remaining inconsistencies in the
canonical assurance documentation, performed after the 2026-11-29
documentation audit/reconciliation/remediation pass recorded in
`audit/documentation/`. This document is the record of that pass: what was
wrong with the tooling, why, what changed, and what was verified.

**Scope boundary (unchanged from the task brief):** no mathematical theorem
statement, proof body, optical definition, parser semantic, executable
reference model, adapter, or test fixture was modified by this pass. Every
change is to `scripts/generate_inventory.py`, its new regression test file,
documentation wording, and the audit register. `docs/generated/theorem-inventory.md`
was regenerated (it is explicitly a generated file); no other `.lean` file's
content changed.

---

## 1. Why this pass exists

The acceptance criterion for this pass, stated in the task brief and repeated
here because it is the thing every change below is in service of:

> A failure of the verification inspection infrastructure must never be
> silently interpreted as successful verification.

Before this pass, `scripts/generate_inventory.py` did not meet that bar. Its
own return-code handling discarded failure signals, its inspection scope was
a hand-curated 29-theorem list rather than the full declaration set, and
several documents it was meant to keep honest had drifted from their own
underlying evidence records. None of this was a *proof* defect — the Lean
kernel was never wrong — but the tooling that reports on the kernel's
findings could silently under-report or mis-report them, which is the
specific failure mode this hardening pass closes.

---

## 2. What was found, and why `run_axiom_checks()`'s exit code was ignored

Investigating the task brief's first required question directly: the
pre-hardening `run_axiom_checks()` returned a 3-tuple
`(results, raw_output, returncode)`. `main()` called it as:

```python
axiom_results, axiom_raw_output, _rc = run_axiom_checks()
```

The leading underscore is the tell — `_rc` was captured and never read again
anywhere in the file. This was not a deliberate design choice recorded
anywhere; it is simply an unchecked return value. The practical consequence:
if `lake env lean --run` crashed, timed out, or exited nonzero for any reason
(a Lean toolchain upgrade breaking the scratch-file syntax, a module failing
to elaborate, an out-of-memory kill), the script's regex-matching code in
`render()` would still run against whatever partial text happened to be in
`proc.stdout + proc.stderr`. Every expected theorem name would most likely
fail to match the `'name' depends on axioms: [...]` pattern and render as
`NOT FOUND — check import/name`, but this was *never checked anywhere* and
`main()` still printed `Wrote ...` and returned exit code 0. Running this in
`--check` mode would have caught the resulting diff against the committed
file (coincidentally), but a plain regeneration run — which is what a
developer or CI job would normally invoke — would have silently committed a
file full of `NOT FOUND` rows while reporting success.

**Fix:** `run_axiom_checks()` now raises `AxiomInspectionError` (a dedicated
exception type, never caught except at the top of `main()`) for a nonzero
return code, a timeout, empty output, a missing `SUMMARY` line, a
found/notfound/total arithmetic mismatch, any `NOTFOUND` or `AMBIGUOUS`
result, or a malformed `RESULT` line. `main()` catches only
`AxiomInspectionError`, prints the diagnostic to stderr, and calls
`sys.exit(2)`. Every other exception propagates and crashes the script
loudly, which is the correct fail-closed behavior for a bug in the tooling
itself.

---

## 3. Is `lake env lean --run` the right invocation? (Found a real bug here,
##    in this hardening pass's own first real run of the hardened script)

Investigated directly, not assumed — and the investigation found a genuine
defect that would have affected the pre-hardening script on every single
invocation, undetected, for exactly the reason § 2 describes.

`lake env lean --run <file>.lean` elaborates every top-level command in the
file (including `#eval`, and, in the pre-hardening version, `#print axioms`)
exactly as plain `lean <file>.lean` would — but then **unconditionally**
attempts to invoke a declaration named `main`, whether or not the file
defines one, and whether or not that file's own top-level commands already
ran and succeeded. If no `main` is in scope (the file's own, or one pulled in
transitively by whatever it imports), the process prints `(interpreter)
unknown declaration 'main'` to stderr and exits 1 — *after* already printing
every `#eval`-driven diagnostic correctly.

This was not found by reading the Lean source first; it was found by running
the finished, fail-closed hardened script for real against this repository.
Its first real end-to-end run reported:

```
AXIOM INSPECTION FAILED: lake env lean --run exited 1 (process failure, not
an inspection finding). stderr tail:
(interpreter) unknown declaration 'main'
```

— with the full, correct `found=373, notfound=0, total=373` result already
printed in stdout immediately above that error. The hardened script's own
fail-closed gate (§ 2) caught this immediately and loudly, exactly as
designed; investigating *why* it fired revealed that the condition it caught
was an artifact of this invocation style, not an actual inspection failure.
(An earlier prototype of the full-coverage mechanism, used only to validate
the discovery/stripping logic in §§ 4–5 below, happened not to hit this: its
ad hoc module-import list — built differently from the hardened script's
`{d.module for d in decls}`, which only imports modules that have at least
one theorem/lemma declaration — included every `.lean` file in each area
regardless of whether it had a declaration, which incidentally pulled in
`opentrackio_parser/HarnessMain.lean` and its `def main`, giving `--run`
something to dispatch to. The hardened script's import list is the more
correct, minimal one, which is exactly why it exposed the gap the looser
prototype masked.)

Critically, the pre-hardening script's scratch file — built from the curated
`PRINCIPAL_THEOREMS` dict — also never defined or imported a `main`. Its
`run_axiom_checks()` call would therefore have hit this exact same exit-code-1
condition on every real invocation, always discarded via the unchecked `_rc`
(§ 2). This is direct, concrete evidence of why ignoring that return code was
a load-bearing bug and not a theoretical one: the pre-hardening tool's own
documented, mechanically-reproduced results (as cited by
`RECONCILED_FINDINGS.md`) were produced by a code path whose process-level
success was never actually verified by the tool itself.

**Fix:** the generated scratch file now ends with a trivial
`def main : IO Unit := pure ()`. Confirmed by direct test
(`import VersionEncoder; #eval IO.println "..."` with vs. without a trailing
no-op `main`): without it, exit 1 and the `unknown declaration` message every
time; with it, exit 0, with all `#eval` output preserved and correct. This
is the invocation-appropriateness finding the task brief's investigation
item asked for: `lake env lean --run` is the right *command*, but a
generated file driven purely by `#eval` side effects is not, by itself, a
well-formed input to it — it needs a `main`, even a no-op one, or the
process's own exit status is meaningless for a file like this one.

One invocation-level change was made: the scratch file is now created via
`tempfile.mkstemp(dir=REPO_ROOT, prefix=".inventory_axiom_scratch_",
suffix=".lean")` rather than a fixed filename
(`_inventory_axiom_scratch.lean`). The fixed name was a real (if low-probability)
hazard: a user file at that exact path would have been silently overwritten,
and a crash between writing and unlinking it could have left a stray file
indistinguishable from a real one. The new path is randomized, still lives
under `REPO_ROOT` (required so `lake env` resolves the project's `LEAN_PATH`),
and is removed in a `finally` block; `.gitignore` gained a matching pattern as
a backstop against a hard kill leaving one behind.

---

## 4. Declaration discovery: regex vs. elaborated environment metadata

Investigated directly by prototyping both approaches against this repository
before choosing one (see commit history of this pass / the prototyping notes
preserved in this document for anyone repeating this investigation):

**Pure elaborated-metadata discovery** (enumerate `env.constants`, filter to
`ConstantInfo.thmInfo`, filter by module origin via `Environment.getModuleIdxFor?`)
was tried first and rejected as the *sole* discovery mechanism: Lean's
equation-lemma and match-compiler machinery registers compiler-generated
auxiliary lemmas (`.eq_1`, `.match_1.eq_2`, `._simp_1_3`,
`._sparseCasesOn_N.else_eq`) as `thmInfo` constants indistinguishable, by
`ConstantInfo` alone, from a source-level `theorem`/`lemma`. A prototype run
against just `VersionEncoder.lean` returned 24 `thmInfo` constants for a
module with 3 source-level theorems; most of the extra 21 were these
synthetic lemmas. Using elaborated metadata alone, with nothing to filter
against, would have silently inflated the inventory.

**Pure regex discovery** (the pre-hardening approach, used to emit `#print
axioms <bare-name>` commands) has two correctness defects beyond the
identifier-character-class bug found and fixed in this pass (§ 5): it cannot
resolve `private` declarations from a scratch file outside their defining
module at all (Lean's `private` visibility is enforced at name resolution,
and a different file has no way to spell the short name), and it resolves a
namespace-qualified declaration's bare name ambiguously or not at all unless
the exact enclosing `namespace` is independently known and opened or
qualified for.

**Resolution — hybrid, elaborated-metadata-primary:** `discover_decls()`
still uses regex over source (tracking `namespace`/`end` blocks, now with a
corrected identifier character class) to produce an *expected* name for every
declaration. The generated Lean scratch file does not use this expected name
to construct a `#print axioms` command string; instead, for each target
module it enumerates that module's actual `thmInfo` constants via
`env.getModuleIdxFor?`, strips the compiler's `_private.<Module>.<k>.`
mangling prefix if present, and keeps the one candidate (erroring if more
than one, via a dedicated `AMBIGUOUS` result) whose resulting name exactly
equals the regex-derived expected name. It then calls `Lean.collectAxioms`
(the same function `#print axioms` calls internally, found in
`Lean/Util/CollectAxioms.lean`) directly on that constant's resolved kernel
`Name` — bypassing surface-syntax visibility rules entirely, since
`collectAxioms` operates on `Name → MetaM (Array Name)` and looks the
constant up directly in the environment, not through scope-aware identifier
resolution. This correctly handles `private` declarations (confirmed: two
distinct `private theorem list_mapM_ok'` declarations in
`SampleEncoder.lean` and `LensEncoder.lean` resolve to distinct,
correctly-disambiguated internal names `_private.SampleEncoder.0.list_mapM_ok'`
and `_private.LensEncoder.0.list_mapM_ok'`) and namespace-qualified
declarations (confirmed: `PipelineEquivalence.radial_ratio_scaled_eq` in
`Pipeline/PixelIffHelpers.lean` resolves correctly and is disambiguated from
its same-named-content-free sibling in `PixelIffHelpersY.lean`, which uses a
distinct bare name `radial_ratio_scaled_eq_y`).

This design gets the elaborator's soundness (exact kernel identity, correct
regardless of `private`/namespace) without inheriting its noise (synthetic
equation lemmas), by requiring agreement between the two independent
mechanisms rather than trusting either alone. A mismatch — the elaborator
can't find a candidate matching the regex-derived name, or finds more than
one — is a hard failure (`NOTFOUND`/`AMBIGUOUS`), not a silently-skipped row.

---

## 5. A bug this hardening pass found in its own prototype, before shipping it

While prototyping the full-coverage run, 3 of 373 expected declarations
reported `NOTFOUND`. All three traced to one cause: the discovery regex's
identifier character class, `[A-Za-z0-9_'.]+`, does not include `?` or `!`,
both valid trailing characters in Lean identifiers. This silently truncated:

- `theorem lookup?_some_implies_field_present` → captured as `lookup`
- `theorem lookup?_none_implies_no_matching_field` → also captured as `lookup`
  (both `JsonRawModel.lean` declarations collided under the same wrong name)
- `theorem nat_repr_toNat?_some` → captured as `nat_repr_toNat`
  (`NumericLiteralRoundtrip.lean`)

This is exactly the class of defect the task brief's investigation items
anticipated ("ensure missing declarations... cause nonzero exit codes";
"avoid hardcoded repository counts or assertions that will become stale") —
found here not by inspection of the old script in isolation, but by actually
running the new full-coverage mechanism and refusing to accept a `NOTFOUND`
result as anything other than a hard failure requiring investigation. Fixed
by widening the character class to `[A-Za-z0-9_'.?!]+`. Re-run after the fix:
`found=373, notfound=0, total=373`, zero ambiguous matches.

---

## 6. Full-coverage axiom inspection: what was actually found

With declaration discovery and axiom inspection both corrected, the hardened
`scripts/generate_inventory.py` was run against the repository's actual
state (commit at time of this pass — see `git rev-parse HEAD` in the commands
log, § 9).

**Coverage:** 373 of 373 project-owned theorem/lemma declarations inspected
— 339 public, 34 private, across all four proof areas
(`openlensio_semantics`, `opencv_opentrackio_proofs`, `opentrackio_parser`,
`inverse_approximation`). Zero `NOTFOUND`, zero `AMBIGUOUS`.

**Axiom sets found:** Exactly 8 declarations carry an extended (non-standard)
axiom set — the same 8 identified by the prior reconciliation pass's manual
citation-graph closure search (`RECONCILED_FINDINGS.md` REC-001), now
confirmed by exhaustive mechanical inspection of literally every declaration
rather than a curated 29-theorem list plus a grep-driven closure argument.
The other 365 depend on some subset of Lean's three standard foundational
axioms (`propext`, `Classical.choice`, `Quot.sound`) only. Zero `sorryAx`
dependencies found anywhere.

**A documentation inaccuracy this run surfaced:** the extended axiom set is
not a single shared axiom named `Lean.ofReduceBool`, as
`docs/maps/correctness-assurance.md` § 7 previously stated. In this Lean
version (4.29.0), `Lean.collectAxioms` reports ten synthetic ground-term
axioms per affected declaration, named
`encodeVersionDigit_roundtrip._native.native_decide.ax_1_1` through `_10`.
The literal string `Lean.ofReduceBool` occurs zero times in any declaration's
collected axiom set in this repository. The underlying trust claim (these
eight theorems depend on the Lean native compiler, not only the kernel, via
`native_decide`) was and remains correct; only the specific axiom name was
wrong. Corrected in § 7 (see § 8 below).

This closes the gap the task brief's canonical-reconciliation section named
directly: *"Claims that exactly eight declarations inherit native computation
dependencies when only a curated subset has been mechanically inspected."*
That gap is now closed — all 373 were mechanically inspected, not a curated
subset — and the "exactly eight" claim survives, now on firmer evidence.

**Fail-closed verification:** `verify_axiom_results()` was run against this
result set and did not raise — every one of the 8 extended declarations is
on the `EXPECTED_NATIVE_DECIDE_DECLS` allowlist and carries exactly the
expected 10-axiom extension, no more and no less; no declaration outside the
allowlist carries any extension; no `sorryAx` anywhere.

---

## 7. Classifying axiom-free vs. standard-only vs. inspection failure

The pre-hardening script's render logic classified any declaration with zero
extra axioms as `"yes"` under "Standard axioms only" — collapsing two
genuinely different properties (an empty axiom list vs. a nonempty subset of
the three standard ones) into one label, and giving that same label no way to
represent "inspection did not run for this declaration" distinctly from
"inspection ran and found it clean." The hardened `DeclResult` dataclass
exposes `is_axiom_free` (axiom list is empty — a strictly stronger property)
and `is_standard_only` (axiom list is a nonempty subset of the three
standard axioms, or empty) separately; the generated inventory's "Known
limitations" section and summary line report both counts. A declaration for
which inspection failed never reaches `DeclResult` construction at all — it
surfaces as a `NOTFOUND`/`AMBIGUOUS` result that halts the run before
`verify_axiom_results()` is ever called, per § 2's fail-closed contract.

---

## 8. Canonical assurance documentation: corrected discrepancies

Each correction below was made only where direct, mechanical re-verification
in this pass contradicted the live document; nothing was changed on
suspicion alone, and no historical audit record was edited (consistent with
the prior remediation pass's preservation rule).

1. **18-field agreement vs. the historical 17-of-18 dated result.**
   `docs/maps/correctness-assurance.md` § 3.1 (claim row, "Evidence
   produced" line, § 8 summary bullet) and `docs/maps/assurance-case.md`
   (PROP-001's "Current support" block) stated, as the current-support
   conclusion, that all three implementations "agree on 18 comparison
   fields." The actual dated evidence record
   (`docs/maps/evidence-matrix.md` EVID-001, execution state: "17/18 fields
   agree; 1 expected DIVERGE... fresh: as of 2026-05-19") does not support
   this — and the camdkit `pinholeFocalLength` fix that would resolve the
   18th field (commit `8ffe4d5`, verified via `git log` in the sibling
   checkout: dated 2026-05-21) landed *after* that last executed run, with
   no subsequent re-run on record. `battery-tester/README.md:9` already
   correctly stated "17 of 18" and needed no change;
   `docs/maps/property-register.md`'s PROP-001 entry already correctly
   separates the asserted "Claim" from the hedged "Evidence summary" and
   also needed no change. Both overstating documents were corrected to
   state the 17/18 dated result, the subsequent fix, and that full 18/18
   agreement is inferred from the fix landing, not independently reproduced.

2. **`Lean.ofReduceBool` axiom-name claim.** See § 6 above. Corrected in
   `docs/maps/correctness-assurance.md` § 7.

3. **New residual-risk disclosure: unpinned sibling-repository revisions.**
   Investigated per the task brief's question "whether current claims have
   actually been reproduced against pinned implementation revisions" — they
   have not: `battery-tester`'s adapters import `ris-osvp-metadata-camdkit`
   and `opentrackio-cpp` from sibling checkouts by relative path, with no
   commit or version pin recorded anywhere machine-readable
   (`audit/documentation/ENGINEERING_FOLLOWUP.md` item 3, pre-existing,
   unresolved). No report in `battery-tester/` records which sibling commit
   produced it. This had no corresponding residual-risk entry in
   `docs/maps/correctness-assurance.md` § 6; added as new § 6.8. The
   underlying gap (pinning the sibling revisions) is unimplemented
   engineering work and was not fixed here — only disclosed, consistent
   with this pass's documentation/tooling-only scope.

4. **Claims not requiring correction, checked and found accurate:**
   - "Assertions about arbitrary valid samples versus evidence limited to
     finite fixture corpora" (task brief item) — already correctly
     distinguished in `correctness-assurance.md` § 3.1 ("Property being
     asserted" vs. "Evidence produced") and in `property-register.md`'s
     "Quantifiers in the claim" field. No change needed.
   - `opencv_opentrackio_proofs/PipelineEquivalence.lean` — re-examined per
     the task brief's explicit question. Contains six `import` statements
     and zero declarations of its own (confirmed: `grep -c "^theorem\|^lemma"`
     = 0). It re-exports existing `Pipeline/` declarations by import only;
     introduces no new public API and no dependency beyond the six already-
     project-internal files it imports. ADV-REEXPORT-01's prior fix (adding
     the missing `Pipeline.PixelIffCorrected` import) is the only change
     this file has ever had; re-confirmed, no further action needed.
   - "Sufficiency of existing documentation consistency checks" —
     `scripts/check_doc_consistency.sh`'s three checks (inventory staleness,
     known-regression greps, relative-link validity) are narrow by design
     and do not claim to be exhaustive; nothing in this pass found them
     claiming more than they check.

---

## 9. Commands run and results

All commands below were actually run from the repository root, on commit
`9c92356e9d01723d92832e08f8e27507f4f1ce96` (unchanged by this pass — only
tooling, documentation, and the generated inventory changed).

```
$ lake build
...
Build completed successfully (8409 jobs).
EXIT=0
# Only pre-existing linter warnings (unused variables/simp args in files this
# pass did not touch); identical job count to the prior remediation pass's
# own re-run. Re-run in full for this pass, not assumed from the prior one.

$ python3 scripts/generate_inventory.py
Wrote docs/generated/theorem-inventory.md
Axiom check: 373 declarations inspected (full coverage), 8 carry extended axioms:
  NormalizationTheorems::sampleNormalize_idempotent, NormalizationTheorems::encodedSample_stable,
  NormalizationTheorems::sampleNormalize_encodeSample, NormalizationTheorems::normalization_under_wellFormed,
  SampleEncoder::encodeSample_roundtrip, VersionEncoder::encodeVersionDigit_roundtrip,
  VersionEncoder::encodeVersionValue_roundtrip, VersionEncoder::encodeProtocol_roundtrip
EXIT=0   (real 3m20.970s)
# This exact invocation failed on its first real attempt during this pass —
# see § 3 — with exit 2 from this script's own fail-closed gate, which is
# what led to finding and fixing the `lake env lean --run` / `main` issue.
# The run recorded here is the post-fix, passing run.

$ python3 scripts/generate_inventory.py --check
OK: docs/generated/theorem-inventory.md is current.
EXIT=0
# Confirms the generation above is reproducible/idempotent, not a one-off.

$ python -m pytest scripts/test_generate_inventory.py -v -m "not slow"
...
======================= 17 passed, 1 deselected in 0.05s =======================

$ python -m pytest scripts/test_generate_inventory.py -v -m "slow"
scripts/test_generate_inventory.py::test_real_repository_state_passes PASSED
================= 1 passed, 17 deselected in 213.06s (0:03:33) =================
# Runs discover_decls(), run_axiom_checks(), verify_axiom_results() for real
# and asserts the extended-axiom set equals exactly EXPECTED_NATIVE_DECIDE_DECLS.

$ bash scripts/check_doc_consistency.sh
== Check 1: generated theorem/axiom inventory is current ==
OK: docs/generated/theorem-inventory.md is current.
== Check 2: known-corrected counts have not regressed ==
OK: no regressions of previously-corrected counts.
== Check 3: relative Markdown links resolve ==
OK: all relative Markdown links resolve.
EXIT=0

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
EXIT=0
```

**Limitations of this validation pass:**
- `lake build` was re-run from the existing (already-built) `.lake/build`
  state, not from a fully clean `lake clean && lake build` — consistent with
  every prior audit pass in this repository's history, and sufficient to
  confirm no `.lean` file regressed, since none was touched.
- The parser executable harness (`HarnessMain.lean`) and
  `check_doc_consistency.sh` exercise code and documents this pass did not
  modify (aside from the specific wording corrections in § 8); they were run
  as part of this pass's validation sweep per the task brief, not because
  this pass had specific reason to expect them to behave differently — and
  in fact they did not.
- `battery-tester`'s differential harness was not re-run end-to-end in this
  pass (same virtualenv-permission constraint recorded in prior passes,
  `audit/documentation/RECONCILED_FINDINGS.md` § 7); this is precisely the
  gap § 8 item 1's documentation correction discloses rather than papers
  over.
- The full-coverage axiom inspection takes ~3.3 minutes per invocation
  (dominated by `lake env lean --run` elaborating the generated scratch
  file's ~97 imports and running `Lean.collectAxioms` 373 times). This is
  acceptable for a manual or scheduled CI run but is why § 10 separates it
  from the sub-second mocked regression tests in the proposed CI ordering.

---

## 10. CI readiness (tooling only — no workflow added)

Per the task brief, no CI workflow file was added in this pass. The tooling
is now shaped for one, in this order:

1. `lake build` — must exit 0 before anything below is meaningful (the
   axiom-inspection step imports compiled `.olean` outputs).
2. `python3 scripts/generate_inventory.py --check` — fails closed on any
   staleness, process failure, missing/ambiguous declaration, unexpected
   axiom dependency, or `sorryAx`, per this pass's hardening.
3. `python -m pytest scripts/test_generate_inventory.py -m "not slow"` —
   regression-tests the tooling itself in well under a second; does not
   require step 1.
4. `bash scripts/check_doc_consistency.sh` — the pre-existing documentation
   drift checks (unchanged by this pass).
5. Optionally, `python -m pytest scripts/test_generate_inventory.py -m slow`
   and/or the parser harness, if CI minutes allow a ~1-3 minute Lean
   invocation on every run rather than only on a schedule or a `.lean`-file-
   touching diff.

This ordering, and the fact that step 2 now cannot silently pass on a broken
inspection, is what "prepare the assurance tooling for reliable CI
enforcement" (Objective 4) means in concrete terms for this repository.
Wiring an actual workflow file remains a separate, explicitly deferred task.
