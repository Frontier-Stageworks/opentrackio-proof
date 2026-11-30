# Differential Testing Infrastructure Hardening — opentrackio-proof

Hardening pass on `battery-tester/`'s differential-testing infrastructure, performed
after the 2026-11-29 documentation audit/reconciliation/remediation pass and the
2026-11-29 assurance-infrastructure-hardening pass on `scripts/generate_inventory.py`
(`audit/ASSURANCE_INFRASTRUCTURE_HARDENING.md`). Those passes disclosed, but did not
fix, three real gaps in `battery-tester/`: adapter failures could silently render as a
"mass implementation divergence," sibling-repository revisions were never pinned or
recorded, and the headline differential claim ("camdkit, opentrackio-cpp, and the Lean
oracle agree on 18 comparison fields") rested on a stale 2026-05-19 run that found only
17 of 18, with the fixing upstream commit landing two days after that run and never
re-verified (`audit/documentation/ENGINEERING_FOLLOWUP.md` items 3–5;
`audit/documentation/CONSOLIDATED_AUDIT_REGISTER.md`'s `AIH-005`, `AIH-009`, `DOC-006`,
and "battery-tester reproducibility" rows).

This document is the record of that pass: what was found, what changed, and what was
verified. **The acceptance criterion repeated here because it is what every change below
serves:** a failure of the differential-testing infrastructure must never be silently
interpreted as a semantic conformance result, in either direction.

**Scope boundary:** no `.lean` file, no external repository (`ris-osvp-metadata-camdkit`,
`opentrackio-cpp`), and no CI workflow file was modified or added. Changes are confined to
`battery-tester/` (new modules, rewritten `run.py`/adapters/`generate_fixtures.py`, new
tests), `battery-tester/.gitignore`, and documentation (`docs/maps/*.md`,
`audit/documentation/CONSOLIDATED_AUDIT_REGISTER.md`,
`audit/documentation/ENGINEERING_FOLLOWUP.md`, this file). Nothing was committed or
pushed.

---

## 1. Baseline: what was found by actually running things

Before writing any code, the actual current state was established by running commands,
not by re-reading prior audit prose:

- The local `ris-osvp-metadata-camdkit` checkout is on branch `main` at commit
  `dc56404c573209ee0dd2c3bd0829625f79f0eef5` (2026-10-10). `git merge-base --is-ancestor
  8ffe4d5240515580ed83d0e6fbb5e0441c7a9cf6 HEAD` confirmed this is a descendant of the
  `lens.pinholeFocalLength` key-name fix (`8ffe4d5`, PR#210, 2026-05-21) — a commit that
  landed *after* the last executed, documented differential run (2026-05-19).
- The local `opentrackio-cpp` checkout (Mark's fork, `origin=rocketmark`,
  `upstream=mosys`) is on `main` at commit `2dda75759252f6adbe66c672228a19b80c02d8e3`
  (2026-05-16, "edits to support battery tester"), with the `dump_sample` binary already
  built. Both sibling repositories had a clean `git status --short` throughout this
  entire pass.
- `cbor2`, `jsonschema`, `hypothesis` were not installed system-wide (`pytest` was).
  `requirements.txt` was confirmed sufficient to run `run.py`/the adapters/the tests
  after installing it into a fresh venv — but **not** sufficient for
  `generate_fixtures.py`, which additionally needs `pydantic`, `jsonref`, `ntplib`
  (each hit as a sequential `ModuleNotFoundError` after installing the previous one).
- camdkit's own `pyproject.toml` declares `requires-python = "==3.11.*"`; the interpreter
  actually used throughout this pass is 3.15.0 — a real, previously undisclosed
  interpreter-version mismatch. The adapters were observed to work correctly under this
  mismatch (confirmed by every differential run in this document), but that is an
  observed-to-work combination, not a verified-compatible one.
- `generate_fixtures.py` was **broken** against the checked-out camdkit `main`:
  ```
  ImportError: cannot import name '_unwrap_clip_to_pseudo_frame' from 'camdkit.examples'
  ```
  Confirmed by reading current camdkit source: `camdkit/clip.py:306-307` now defines
  `Clip.to_pseudo_frame_json(self, i)`, which internally calls the renamed
  `camdkit.utils.unwrap_clip_to_pseudo_frame()`. The free function
  `_unwrap_clip_to_pseudo_frame` no longer exists in `camdkit.examples` — `git log` on
  that file shows it was replaced by commit `f9f9480` ("Add to_pseudo_frame_json in clip
  (#204)"). `generate_fixtures.py` had never been updated to track this.
- `fixtures/generated/` is gitignored; the 76 `.json` files present on disk before this
  pass were stale leftovers from an earlier, now-incompatible camdkit revision, with no
  recorded provenance anywhere (no generator commit, no camdkit commit, no generation
  timestamp).
- The Lean toolchain was already consistent: `lean-toolchain` pins `leanprover/lean4:v4.29.0`;
  installed `lake`/`lean` report exactly `4.29.0`.

---

## 2. The historical finding, reproduced in both directions

**Reproduced the pre-fix behavior** via a disposable `git worktree` (created and removed;
the real camdkit checkout's `git status` was confirmed clean both before and after —
the real checkout was never touched):

```
$ git -C ris-osvp-metadata-camdkit worktree add --detach <tmp-path> b7d4fadf4   # parent of 8ffe4d5
$ python3 -c "... sys.path.insert(0, '<tmp-path>/src/test/python/parser') ... proto.get_focal_length() ..."
get_focal_length() at pre-fix commit b7d4fadf4: None
$ git -C ris-osvp-metadata-camdkit worktree remove <tmp-path>
```

**Reproduced the fixed behavior** against the actual, currently-pinned commit (no
worktree needed — this is simply the checkout as it stands):

```
$ python3 adapters/python_adapter.py fixtures/complete_static_example.json
... "lens.pinholeFocalLength": {"present": true, "value": 24.305} ...
```

This directly confirms: the historical 17/18 finding is real and was correctly diagnosed
by every prior audit pass, *and* it no longer applies to the sibling commit actually
checked out today. Neither half of that sentence was true by assumption — both were
executed and observed in this pass.

---

## 3. Full differential re-run: 18/18, three ways, two corpora

With a fresh venv (`battery-tester/.venv`, `pip install -r requirements.txt`) and `lake
build` (exit 0, 8409 jobs):

```
$ python run.py --with-lean
Writing report to: battery-tester-2026-11-30-1.txt and battery-tester-2026-11-30-1.json
Done. 59 pass, 0 diverge, 13 missing, 0 uncomparable across 4 fixture(s).
Exit code: 0
```

All 18 fields `PASS` for every "complete" fixture, including
`lens.pinholeFocalLength = 24.305` agreeing across python/cpp-mosys/lean. The 13
`MISSING` entries are the expected absent-optional-field cases in the two "recommended"
fixtures.

After fixing `generate_fixtures.py` (§ 5) and regenerating the 76-fixture corpus against
the current camdkit commit:

```
$ python generate_fixtures.py
Generated 76 fixtures → fixtures/generated
$ python run.py --generated --with-lean
Writing report to: battery-tester-2026-11-30-2.txt and battery-tester-2026-11-30-2.json
Done. 1362 pass, 0 diverge, 6 missing, 0 uncomparable across 76 fixture(s).
Exit code: 0
```

(An earlier attempt at this specific command, before `MANIFEST.json`'s provenance file
was excluded from the fixture glob in `run.py`, reported 77 fixtures and 18
`uncomparable` — `MANIFEST.json` itself was being parsed as a 77th fixture and correctly
failing every field. This is recorded here because it is a real bug this pass's own
validation caught in its own new code, not swept past: fixed by excluding
`MANIFEST.json` by name from both `run.py`'s and `preflight.py`'s fixture-counting
globs.)

Both results are freshly reproduced, not inferred: 18/18 field agreement across three
independent implementations, over both the canonical and the full generated corpus,
against the exact sibling commits recorded in `battery-tester/PINNED_REVISIONS.json`.

---

## 4. Fail-closed adapter execution (`result_types.py`)

New `battery-tester/result_types.py` defines `Outcome` (`SUCCESS`,
`DEPENDENCY_UNAVAILABLE`, `ADAPTER_INIT_FAILURE`, `INVALID_FIXTURE`,
`ADAPTER_EXEC_FAILURE`, `TIMEOUT`, `MALFORMED_OUTPUT`, `EXPLICITLY_SKIPPED`,
`COMPARISON_INFRA_FAILURE`) and `FieldVerdict` (`PASS`, `DIVERGE`, `MISSING`,
`UNCOMPARABLE`, `UNSUPPORTED_FEATURE`), plus `FieldValue` (`present: bool, value`) —
the absent-vs-explicit-null distinction the task required — and `AdapterResult`.

`python_adapter.py` and `lean_adapter.py` now emit a one-line JSON envelope on stdout:
`{"status":"ok","fields":{...}}` on success (every comparison field present explicitly,
`{"present": false}` for one the parser never populates) or
`{"status":"error","category":"<Outcome>","diagnostic":"..."}` on failure, with a
blanket `try/except` at the top of `main()` classifying
`ImportError`/`ModuleNotFoundError` → `DEPENDENCY_UNAVAILABLE`, bad JSON → confirmed
independently via `json.loads()` before calling into `opentrackio_lib.parse_json()`
(which, as of the pinned camdkit commit, re-raises malformed JSON as a bare
`AttributeError` rather than a clean `JSONDecodeError` — classifying from that
`AttributeError` alone would have been guesswork, so it is caught first), and anything
else → `ADAPTER_EXEC_FAILURE`. Verified directly:

```
$ /usr/bin/python3 adapters/python_adapter.py fixtures/complete_static_example.json
{"status": "error", "category": "DEPENDENCY_UNAVAILABLE", "diagnostic": "ModuleNotFoundError: No module named 'cbor2'"}
```
(no bare traceback — the pre-hardening behavior was every field silently resolving to
`null`.)

The C++ adapter (`dump_sample`) cannot be retrofitted — external repository, no
modification permitted. `run.py`'s `run_adapter()` classifies it by exit code and stdout
shape instead: `FileNotFoundError` on exec → `ADAPTER_INIT_FAILURE`;
`TimeoutExpired` → `TIMEOUT`; nonzero exit with invalid stdout → `ADAPTER_EXEC_FAILURE`;
exit 0 with invalid JSON → `MALFORMED_OUTPUT`; exit 0 with valid (bare, non-envelope)
JSON → `SUCCESS`, inferring each field's `present` as `field in parsed_dict`. This is a
documented, permanent asymmetry versus the two Python adapters, not an oversight.

`compare_field_values()` (`report_schema.py`) implements the corrected verdict rule: if
any contributing adapter's outcome is not `SUCCESS` (and not `EXPLICITLY_SKIPPED`, e.g.
Lean when `--with-lean` is absent), every field from that fixture/adapter pair is
`UNCOMPARABLE` — never `DIVERGE`, never `MISSING`. `MISSING` is now reserved for fields
every successfully-run adapter explicitly reports as JSON `null`. This is the direct fix
for the defect `ENGINEERING_FOLLOWUP.md` items 4–5 described: an adapter crash and a
field adapters genuinely agree is absent used to render identically.

NaN/Inf handling was added to the float-comparison logic (`_values_agree()`): NaN
compares equal to NaN (both-NaN is agreement, not a silent always-false divergence);
same-signed infinities compare equal; infinity never compares equal to a finite value.
No existing finite-value tolerance (`1e-9`, absolute) changed.

---

## 5. `generate_fixtures.py` fix

Two-line fix, confirmed against the actual current camdkit source
(`camdkit/clip.py:306-307`, `camdkit/utils.py:46`): removed the dead
`from camdkit.examples import _unwrap_clip_to_pseudo_frame` import; changed
`return _unwrap_clip_to_pseudo_frame(clip.to_json(0))` to
`return clip.to_pseudo_frame_json(0)`. Same semantics (unwrap a single-frame clip to
pseudo-frame JSON), current public API — an infrastructure fix tracking an upstream
rename, not a change to fixture value semantics. Re-run confirmed: `Generated 76
fixtures`, no error (§ 3).

Each generation run now also writes `fixtures/generated/MANIFEST.json` (gitignored, like
the fixtures themselves), recording the generator script's own commit, the camdkit
commit used, fixture count, variant labels, a generation timestamp, and an explicit note
that fixture *selection* is deterministic (`VARIANTS` is a hand-authored list, no RNG)
but each fixture's `sample_id`/`source_id` is a fresh `uuid4()` per generation run — so a
raw-byte corpus hash would differ run-to-run even though every compared field does not.
`report_schema.fixture_corpus_hash()` hashes only the comparison-relevant fields
extracted from each fixture for exactly this reason.

---

## 6. Dependency and revision pinning

New `battery-tester/PINNED_REVISIONS.json` (hand-maintained, never auto-rewritten by any
script) records: camdkit `dc56404c57...`, opentrackio-cpp `2dda75759...`, the Lean
toolchain version (`4.29.0`), and the camdkit-declared-vs-actual Python interpreter
mismatch. `preflight.py` and `report_schema.py` both read it; a live checkout that drifts
from the recorded commit is reported (`WARN`) with both hashes shown, never silently
accepted or auto-corrected, and never silently used to rewrite the manifest.

`requirements.txt` is now explicitly scoped (by comment) to `run.py`/the
adapters/`tests/`. New `requirements-fixtures.txt` (`-r requirements.txt` plus
`pydantic`, `jsonref`, `ntplib`) covers `generate_fixtures.py`'s additional,
previously-undocumented dependencies.

---

## 7. Preflight validation (`preflight.py`, `run.py --preflight`)

New `battery-tester/preflight.py`: `run_preflight(with_lean, with_generated)` runs a
fixed sequence of independent checks (Python interpreter vs. camdkit's declared
`3.11.*`; `cbor2`/`jsonschema` importable, required; `hypothesis`/`pytest`, optional;
`pydantic`/`jsonref`/`ntplib`, required only when `--generated`; both sibling
directories present and their `git rev-parse HEAD` checked against
`PINNED_REVISIONS.json`; dirty-tree detection; the C++ binary built; the Lean
toolchain and `.lake/build` populated, when `--with-lean`; canonical and generated
fixture presence), each independently reporting `OK`/`WARN`/`FAIL` so one invocation
surfaces everything wrong at once. `run.py` always calls this first; any `FAIL` prints
diagnostics to stderr and exits `3` **before** opening a report file — a failed
preflight cannot produce a normal conformance report. Verified directly against this
machine's actual state:

```
$ python preflight.py --with-lean --generated
[WARN] python_interpreter_version   Running Python 3.15.0; camdkit declares requires-python '==3.11.*'. ...
[OK  ] package:cbor2                cbor2 is importable.
... (14 more OK/WARN lines) ...
Preflight passed with warnings.
EXIT=0
```

No bypass flag was added — a wrong preflight check should be fixed, not skipped.

---

## 8. Machine-readable result schema (`report_schema.py`, schema version 1)

New `battery-tester/report_schema.py` defines `RunResult` (schema_version, run_date,
this repo's commit, per-sibling `{expected, actual, match}` commit info, per-sibling
dirty-tree flags, dependency versions, adapters run, float tolerance, fixture-corpus
identity — kind/count/a comparison-fields-only SHA-256 — per-fixture results, totals,
and the exit code) and `FixtureResult`/`FieldComparison`. `run.py` was restructured so
`render_text_report()` renders the `.txt` report **from** the same `RunResult` object
serialized to the `.json` report — not a second, independently-computed pass.
Confirmed by inspection of a real run's paired output (§ 3): both files describe the
same 18-field, 4-fixture result, including the sibling-commit match status and the
preflight warnings carried through into the JSON.

---

## 9. Exit-code semantics

Implemented in `run.py main()`:

| Code | Meaning | Condition |
|---|---|---|
| 0 | Clean success | Preflight OK/WARN, run completed, 0 DIVERGE and 0 UNCOMPARABLE |
| 1 | Invalid CLI config | Bad arguments, nonexistent `--fixture` stem, empty `--generated` corpus |
| 2 | Unexpected divergence | Run completed but found DIVERGE and/or UNCOMPARABLE fields |
| 3 | Infra/setup failure | Preflight FAILed — no fixtures were run, no report was written |
| 4 | Incomplete run | A requested fixture file was missing mid-run |

Verified: a nonexistent `--fixture` stem exits 1 with no report written; a clean
three-way run exits 0; the one deliberately-induced spurious-`MANIFEST.json`-as-fixture
bug (§ 3) was caught by this very exit-code discipline (exit 2, 18 UNCOMPARABLE) before
being diagnosed and fixed.

---

## 10. Regression tests

`battery-tester/tests/test_run_adapter.py` (new, 25 tests): mocked-`subprocess.run`
tests for every `Outcome` category (success envelope, each failure category, legacy
C++-style success and failure shapes, `FileNotFoundError`, `TimeoutExpired`), every
`FieldVerdict` rule (present-vs-null distinguished, both-null `MISSING`, one-or-both
adapters failed → `UNCOMPARABLE`, `EXPLICITLY_SKIPPED` excluded from comparison
entirely, agree/disagree → `PASS`/`DIVERGE`), and NaN/Inf comparison semantics. One
`@pytest.mark.slow` test actually invokes all three real adapters against
`complete_static_example` and asserts a clean exit code — mirroring
`scripts/test_generate_inventory.py`'s `test_real_repository_state_passes`.

`tests/test_properties.py` was mechanically updated (4-way pass/diverge/missing/
uncomparable counting throughout) with two tests given a deliberate, commented behavior
change: `test_one_adapter_unavailable_all_uncomparable` and
`test_both_adapters_unavailable_all_uncomparable` (renamed from
`test_one_null_adapter_all_diverge` / `test_both_null_adapters_all_missing`) now assert
`UNCOMPARABLE`, not `DIVERGE`/`MISSING` — encoding the corrected behavior this pass
exists to deliver, with the old assertion's defect explained inline.

```
$ python -m pytest tests/ -v -m "not slow"
======================= 42 passed, 1 deselected in 1.57s =======================
$ python -m pytest tests/ -v -m slow
======================= 1 passed, 42 deselected in 2.95s =======================
```

---

## 11. Assurance documentation corrections

Each correction below replaced wording that direct re-verification in this pass
contradicted; no historical audit document was edited.

| Document | Old claim | New claim |
|---|---|---|
| `docs/maps/correctness-assurance.md` §3.1 | "Not current evidence of full 18-field agreement... 17 of 18... has not been re-run since" | 18/18, re-run 2026-11-30 against pinned commits, both corpora, worktree-confirmed historical finding |
| `docs/maps/correctness-assurance.md` §6.8 | "Differential evidence is not reproduced against pinned sibling-repository revisions" | Resolved: `PINNED_REVISIONS.json` + `preflight.py` + embedded commits in every JSON report |
| `docs/maps/correctness-assurance.md` §8 | "...17 of 18... that fix has not itself been confirmed..." | 18/18, re-run 2026-11-30, confirmed not inferred |
| `docs/maps/assurance-case.md` PROP-001 | "Not current evidence... 17 of 18... Freshness: verified as of 2026-05-19" | 18/18, pinned commits cited, "Freshness: verified as of 2026-11-30" |
| `docs/maps/evidence-matrix.md` EVID-001 | "Passing: 17/18... Fresh: as of 2026-05-19" | "Passing: 18/18 (59 PASS, 0 DIVERGE, 13 MISSING)... Fresh: as of 2026-11-30" |
| `docs/maps/evidence-matrix.md` EVID-002 | "current (regenerated on demand)" (generator was actually broken) | generator breakage found+fixed this pass; re-run confirmed 1362 PASS, 0 DIVERGE, 6 MISSING, 0 UNCOMPARABLE, dated 2026-11-30 |
| `battery-tester/README.md` | "Python and C++ agree on 17 of 18..."; live-bug framing; cbor2-missing-silently-nulls | 18/18 three-way current result; historical-bug framing with worktree repro; `DEPENDENCY_UNAVAILABLE` envelope documented; new Preflight/Exit-codes/Fail-closed sections |
| `battery-tester/docs/demo-script.md` | Entire script scripted around the live 17/18 divergence, old report-file format | Rewritten: Step 1 shows current 18/18 three-way result; Step 2 split into "see a real adapter failure" (new) and "reproduce the historical bug via a disposable worktree" (optional, explicitly historical); Step 3 aggregate updated to 0 diverge/0 uncomparable |

---

## 12. Commands run and results

All commands below were actually run from the repository root or `battery-tester/`, as
noted, during this pass (2026-11-30):

```
$ git -C ris-osvp-metadata-camdkit rev-parse HEAD
dc56404c573209ee0dd2c3bd0829625f79f0eef5
$ git -C ris-osvp-metadata-camdkit merge-base --is-ancestor 8ffe4d5240515580ed83d0e6fbb5e0441c7a9cf6 HEAD && echo ancestor
ancestor
$ git -C opentrackio-cpp rev-parse HEAD
2dda75759252f6adbe66c672228a19b80c02d8e3
$ git -C ris-osvp-metadata-camdkit status --short   # before and after worktree use
(clean)
$ git -C opentrackio-cpp status --short
(clean)

# Historical reproduction (disposable worktree, removed after use)
$ git -C ris-osvp-metadata-camdkit worktree add --detach <tmp> b7d4fadf4
$ python3 -c "...get_focal_length()..."  →  None
$ git -C ris-osvp-metadata-camdkit worktree remove <tmp>

cd battery-tester
$ python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
(success)
$ python adapters/python_adapter.py fixtures/complete_static_example.json
{"status": "ok", "fields": {..., "lens.pinholeFocalLength": {"present": true, "value": 24.305}}}
$ /usr/bin/python3 adapters/python_adapter.py fixtures/complete_static_example.json
{"status": "error", "category": "DEPENDENCY_UNAVAILABLE", "diagnostic": "ModuleNotFoundError: No module named 'cbor2'"}
EXIT=1

cd ..  # opentrackio-proof root
$ lake build
Build completed successfully (8409 jobs).
EXIT=0

cd battery-tester
$ python run.py
Done. 59 pass, 0 diverge, 13 missing, 0 uncomparable across 4 fixture(s).  EXIT=0
$ python run.py --with-lean
Done. 59 pass, 0 diverge, 13 missing, 0 uncomparable across 4 fixture(s).  EXIT=0
$ python preflight.py --with-lean --generated
Preflight passed with warnings.  EXIT=0
$ python run.py --fixture nope_doesnt_exist
ERROR: fixture not found: .../fixtures/nope_doesnt_exist.json  EXIT=1
$ pip install pydantic jsonref ntplib
(success, after sequentially hitting ModuleNotFoundError for each — confirms
requirements-fixtures.txt's contents are exactly what's needed, not more)
$ python generate_fixtures.py
Generated 76 fixtures → fixtures/generated   EXIT=0
$ python run.py --generated --with-lean
Done. 1362 pass, 0 diverge, 6 missing, 0 uncomparable across 76 fixture(s).  EXIT=0
$ python -m pytest tests/ -v -m "not slow"
42 passed, 1 deselected in 1.57s
$ python -m pytest tests/ -v -m slow
1 passed, 42 deselected in 2.95s

cd ..  # opentrackio-proof root
$ python3 scripts/generate_inventory.py --check
OK: docs/generated/theorem-inventory.md is current.  EXIT=0
$ bash scripts/check_doc_consistency.sh
(see § 13 below — run as part of this pass's final validation sweep)
$ git -C ris-osvp-metadata-camdkit status --short   # final check, end of pass
(clean)
$ git -C opentrackio-cpp status --short
(clean)
```

**One genuine bug this pass found in its own new code, not swept past:** the first
attempt at `python run.py --generated --with-lean` (before the `MANIFEST.json`-exclusion
fix landed) reported `77 fixtures` and `18 uncomparable` — `MANIFEST.json`, written by
the same `generate_fixtures.py` run, matched `run.py`'s `*.json` fixture glob and was
parsed as a 77th (invalid) fixture, correctly failing every field via the new
fail-closed logic. Fixed by excluding `MANIFEST.json` by name from the glob in both
`run.py` and `preflight.py`; re-run confirmed `76 fixtures`, `0 uncomparable` (§ 3).

---

## 13. CI readiness (tooling only — no workflow added)

Per the task's operating constraints, no CI workflow file was added. The tooling is
shaped for one, mirroring the ordering `ASSURANCE_INFRASTRUCTURE_HARDENING.md` §10
established for `scripts/generate_inventory.py`:

1. `python battery-tester/preflight.py --with-lean` — fails closed on any missing
   dependency, sibling checkout, binary, or toolchain.
2. `python -m pytest battery-tester/tests/ -m "not slow"` — sub-second mocked regression
   tests, no subprocesses, no built binaries required.
3. `python battery-tester/run.py --with-lean` — the real three-way differential run
   against the 4 canonical fixtures (seconds).
4. Optionally, `python -m pytest battery-tester/tests/ -m slow` and/or
   `python battery-tester/run.py --generated --with-lean` (the full 76-fixture corpus,
   ~3 minutes) on a schedule or for a `.py`-file-touching diff rather than every commit.

Wiring an actual workflow file remains a separate, explicitly deferred task.

---

## 14. Known limitations and residual gaps

- **Interpreter-version mismatch unresolved.** camdkit declares `requires-python ==
  3.11.*`; this pass ran everything under 3.15.0 and observed correct results, but did
  not pin or test under 3.11 specifically. `preflight.py` discloses this every run
  (`WARN`); deciding whether to pin a second interpreter for the adapter subprocess is
  deferred (`audit/documentation/ENGINEERING_FOLLOWUP.md` new item 9).
- **C++-adapter envelope asymmetry is permanent, not a gap to close.** `dump_sample`
  cannot emit the structured `Outcome` envelope without modifying the external
  `opentrackio-cpp` repository; its classification is inferred from exit code/stdout
  shape, documented in `result_types.py` and `README.md`.
- **No hermetic/sandboxed rebuild was attempted.** `PINNED_REVISIONS.json` plus
  `preflight.py` record and check what was actually used; they do not reproduce it from
  nothing (no Nix/container pinning of the C++ toolchain, nlohmann-json, or the Lean
  toolchain download was introduced — out of scope for this pass).
- **Fixture-selection determinism vs. byte-level non-determinism.** `generate_fixtures.py`'s
  `VARIANTS` list is fully deterministic (no RNG); each fixture's `sample_id`/`source_id`
  UUIDs are not. `MANIFEST.json` and `report_schema.fixture_corpus_hash()` both disclose
  and work around this; a byte-identical corpus across regenerations was never claimed
  and is not provided.
- **No encode-side/full-roundtrip differential coverage.** Unchanged from before this
  pass — `docs/maps/evidence-matrix.md`'s EVID-004 (planned) covers this gap; it was not
  in scope here.
- **Dependency resolution is still by relative sibling-directory path, not a package
  manager.** `PINNED_REVISIONS.json` records and checks the commit at that path; it does
  not change how the path itself is resolved. A move to a proper package/vendoring
  mechanism (if ever wanted) is a separate, larger change.
