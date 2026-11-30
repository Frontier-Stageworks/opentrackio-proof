# Demo Script — battery-tester

## Demo Goal
Prove that a field-by-field differential harness catches real divergences between the Python, C++, and Lean OpenTrackIO parser implementations on identical input — and that it currently finds full agreement, with the one historical divergence it once found now fixed and independently re-verified.

## Before You Start

- **Working directory:** `battery-tester/` — all commands run from here
- **Setup:** run `python preflight.py --with-lean` first — it checks Python packages, both sibling checkouts (and their commit against `PINNED_REVISIONS.json`), the C++ binary, and the Lean toolchain, and tells you exactly what's missing if anything is.
- **Python deps:** `pip install -r requirements.txt` (into a virtualenv if your system Python is PEP 668-protected)
- **Build the Mo-Sys C++ adapter:** see README.md — one `cmake --build` command. The binary must exist at `../opentrackio-cpp/build/tools/dump_sample/dump_sample`.
- **Lean:** `lake build` from `opentrackio-proof/` at least once.
- **Starting state:** no `battery-tester-*.txt`/`*.json` files in the directory. Delete any that exist before starting — they affect the sequential file numbering.

---

## Demo Steps

### Step 1 — Run the harness on a single fixture, three-way

**Action**
```
python run.py --fixture complete_static_example --with-lean
```

**What Happens**
The harness runs preflight first (printed only on failure), then invokes three adapters — the Python parser (`opentrackio_lib.py` from camdkit), the Mo-Sys C++ binary (`dump_sample`), and the Lean proof-backed oracle — against the same JSON fixture file (`fixtures/complete_static_example.json`). Each adapter reads the fixture independently and reports a structured outcome (success or a specific failure category — see `result_types.py`). The harness compares the outputs field by field and writes both a text report and a machine-readable JSON report with the same data.

**Expected Terminal Output**
```
Writing report to: battery-tester-2026-11-30-1.txt and battery-tester-2026-11-30-1.json
Done. 18 pass, 0 diverge, 0 missing, 0 uncomparable across 1 fixture(s).
Exit code: 0
```

**Open the `.txt` report file.** It contains a column-aligned table with 18 rows — one per comparison field. The columns are `FIELD`, `python`, `cpp-mosys`, `lean`, and `VERDICT`.

Each row shows:
- The field path (e.g. `timing.sampleRate`, `transforms.Camera.translation.x`)
- The value each adapter extracted from the fixture
- A verdict: `PASS` (agree within tolerance), `DIVERGE` (disagree), `MISSING` (every adapter explicitly reports JSON null), or `UNCOMPARABLE` (at least one adapter failed to run — see Step 2a)

**What This Proves**
All three independently-authored implementations agree on all 18 fields for this fixture. The harness is working and currently finds no divergence — re-verified 2026-11-30 against the pinned sibling commits in `PINNED_REVISIONS.json`.

**Failure Signal**
Exit code 3 and no report written → preflight failed (read its output — a specific check will say what's missing). Every field shows `UNCOMPARABLE` for one adapter column → that adapter failed to run; check its `diagnostic` in the `.json` report.

---

### Step 2a — See a real adapter failure classified correctly (optional)

**Action** — from a shell where `cbor2` is *not* installed (e.g. the bare system Python, not your venv):
```
/usr/bin/python3 adapters/python_adapter.py fixtures/complete_static_example.json
```

**Expected Output**
```
{"status": "error", "category": "DEPENDENCY_UNAVAILABLE", "diagnostic": "ModuleNotFoundError: No module named 'cbor2'"}
```

**What to Explain**
This is the fix for a real historical defect: before this hardening pass, a missing `cbor2` caused every field to silently resolve to `null`, which rendered as "massive implementation divergence" in the report — indistinguishable from a genuine bug. Now the adapter names its own failure category in a structured envelope, and `run.py` reports every field from that invocation as `UNCOMPARABLE`, never `DIVERGE` or `MISSING`.

---

### Step 2b — Reproduce the historical `lens.pinholeFocalLength` divergence (optional, historical)

This bug no longer reproduces against the pinned camdkit commit. To see it as it was:

**Action**
```sh
git -C ../../ris-osvp-metadata-camdkit worktree add --detach /tmp/camdkit-prefix b7d4fadf4
# Temporarily point python_adapter.py's sys.path at /tmp/camdkit-prefix/src/test/python/parser
# instead of the real sibling checkout, then:
python adapters/python_adapter.py fixtures/complete_static_example.json
git -C ../../ris-osvp-metadata-camdkit worktree remove /tmp/camdkit-prefix
```

**Expected Row (at the pre-fix commit only)**
```
lens.pinholeFocalLength                     null                24.305              24.305              DIVERGE
```

**What to Explain**
At commit `b7d4fadf4` (parent of the fix), the Python adapter's `get_focal_length()` read the key `lens.focalLength`, which does not exist in the v1.0.1 schema, instead of `lens.pinholeFocalLength`. The C++ and Lean adapters both correctly read `24.305`. This defect was found automatically by running three independent parsers on the same input, and fixed upstream: [SMPTE/ris-osvp-metadata-camdkit#210](https://github.com/SMPTE/ris-osvp-metadata-camdkit/pull/210) (commit `8ffe4d5`). The currently pinned commit (`dc56404`) is a confirmed descendant of that fix — this is why Step 1 shows `PASS`, not `DIVERGE`, for this row today.

**Do not** leave the sibling checkout pointed at the old commit — always `git worktree remove` it when done, per the operating constraint against modifying external repositories.

---

### Step 3 — Run all fixtures and check the aggregate

**Action**
```
python run.py --with-lean
```

**What Happens**
The harness runs all three adapters against all four canonical fixtures:
- `complete_static_example` — full static metadata
- `complete_dynamic_example` — full dynamic metadata (per-frame transforms, timing)
- `recommended_static_example` — minimal static metadata (many fields intentionally absent)
- `recommended_dynamic_example` — minimal dynamic metadata

**Expected Terminal Output**
```
Writing report to: battery-tester-2026-11-30-2.txt and battery-tester-2026-11-30-2.json
Done. 59 pass, 0 diverge, 13 missing, 0 uncomparable across 4 fixture(s).
Exit code: 0
```

**Open the second report file.** It contains four fixture tables followed by an `AGGREGATE` section. Look for:

1. **Every field in every "complete" fixture shows `PASS`** — the historical divergence is fixed and does not reappear.
2. **`lens.pinholeFocalLength` and other optional fields appear as `MISSING` in the "recommended" fixtures** — those fixtures omit the field entirely, so every adapter explicitly reports it absent/null. `MISSING` is expected here, not a bug.
3. **The `AGGREGATE` section** tallies totals across all fixtures: `59 pass, 0 diverge, 13 missing, 0 uncomparable`.

**What This Proves**
All three independent implementations agree on every exercised field across every canonical fixture. `MISSING` reflects intentional fixture coverage choices, not a parser bug; `0 uncomparable` confirms every adapter actually ran successfully (not merely that no divergence was found while something silently failed).

**Failure Signal**
Aggregate counts don't add up to `fixtures × 18 fields`. A fixture table is absent. `diverge` or `uncomparable` is nonzero (a new disagreement or infrastructure failure appeared — check the `.json` report's `diagnostic` fields).

---

## Reset / Recovery

Delete any `battery-tester-*.txt`/`*.json` files to reset sequential numbering. No other state to clear.

## Demo Completion Criteria

- Step 1: report file pair created, 18-row three-way comparison table visible, `18 pass 0 diverge 0 uncomparable` summary shown ✓
- Step 2a: a real `DEPENDENCY_UNAVAILABLE` classification observed, distinct from a semantic divergence ✓
- Step 2b (optional, historical): `lens.pinholeFocalLength` DIVERGE row reproduced at the pre-fix commit via a disposable worktree, root cause explained, upstream PR referenced, worktree removed afterward ✓
- Step 3: all-fixture aggregate shown, `0 diverge, 0 uncomparable`, `MISSING` distinction explained ✓
