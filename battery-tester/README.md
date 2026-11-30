# battery-tester

Differential test harness for OpenTrackIO parser implementations.

Runs up to three adapters — Python, C++, and optionally a proof-backed Lean oracle — against the same canonical JSON fixtures and compares their output field-by-field. Divergences indicate real defects: implementations disagree on what the same input means.

## What it demonstrates

- Python, C++, and the Lean oracle agree on all 18 comparison fields — re-verified
  2026-11-30 against the pinned sibling commits recorded in `PINNED_REVISIONS.json`
  (camdkit `dc56404`, opentrackio-cpp `2dda757`). See
  `audit/DIFFERENTIAL_TESTING_HARDENING.md` for the full command transcript.
- **Historical finding (resolved):** the Python parser (`opentrackio_lib.py`) once read
  `lens.focalLength` instead of `lens.pinholeFocalLength` — a real key-name bug this
  harness found and attributed unambiguously (the Lean oracle, independently verified
  correct against the schema, confirmed the normative key name). Fixed upstream in
  camdkit [PR#210](https://github.com/SMPTE/ris-osvp-metadata-camdkit/pull/210) (commit
  `8ffe4d5`, 2026-05-21). The currently pinned camdkit commit (`dc56404`) is a descendant
  of that fix and no longer exhibits it. To reproduce the historical divergence for
  demonstration purposes, check out camdkit at `b7d4fadf4` (the parent of the fix) in a
  disposable `git worktree` — **do not** modify the real sibling checkout to do this:
  ```sh
  git -C ../../ris-osvp-metadata-camdkit worktree add --detach /tmp/camdkit-prefix b7d4fadf4
  # point python_adapter.py's sys.path at /tmp/camdkit-prefix instead, or run it directly
  git -C ../../ris-osvp-metadata-camdkit worktree remove /tmp/camdkit-prefix
  ```
- The harness fails closed when the C++ binary, Lean toolchain, or a required Python
  package is unavailable: `preflight.py` blocks a run before a report is written, and an
  adapter that still fails mid-run reports a specific `Outcome` category (see "Fail-closed
  adapter execution" below) rather than resolving fields to a bare `null`.

## What it does not do

- CBOR or UDP input (JSON fixtures only)
- Full schema field coverage (18 comparison fields from the intersection)
- CI integration (workflow files are explicitly out of scope — see
  `audit/documentation/ENGINEERING_FOLLOWUP.md` item 6)
- Unit conversion (all values are raw from the JSON fixture)
- A verified-compatible Python interpreter: camdkit's `pyproject.toml` declares
  `requires-python = "==3.11.*"`; this harness has been run successfully under 3.15.0, but
  that is an observed-to-work combination, not a verified one (`preflight.py` WARNs on
  this; see `PINNED_REVISIONS.json`)

## Setup

### Preflight (run this first)

```sh
python preflight.py --with-lean --generated
```

Checks Python interpreter version, required packages, both sibling repo
checkouts (presence, commit match against `PINNED_REVISIONS.json`, dirty-tree
warnings), the C++ binary, the Lean toolchain, and fixture presence — printing
`[OK|WARN|FAIL]` per check. `run.py` always runs this first automatically and
refuses to produce a report if any check `FAIL`s (see "Exit codes" below). Run
it standalone for diagnostics without generating a report.

### Python dependencies

```sh
pip install -r requirements.txt
```

(equivalently, `pip install cbor2 jsonschema hypothesis pytest`). This covers
`run.py`, both adapters, and `tests/` — **not** `generate_fixtures.py`, which
needs the full camdkit package and a few more transitive dependencies; use
`pip install -r requirements-fixtures.txt` for that instead (adds `pydantic`,
`jsonref`, `ntplib`).

On a system Python with PEP 668 externally-managed-environment protection,
install into a virtualenv first (`python3 -m venv .venv && source
.venv/bin/activate`) rather than passing `--break-system-packages`.

If `cbor2` (or any adapter dependency) is missing, `python_adapter.py` now
emits a `{"status": "error", "category": "DEPENDENCY_UNAVAILABLE", ...}`
envelope on stdout and exits 1, rather than silently resolving every field to
`null`. `run.py` surfaces this as every field for that fixture being
`UNCOMPARABLE`, distinctly from a genuine semantic `DIVERGE` — see
`audit/DIFFERENTIAL_TESTING_HARDENING.md` and
`audit/documentation/ENGINEERING_FOLLOWUP.md` item 4 (resolved).

### Build — Mo-Sys C++ adapter (dump_sample)

Requires CMake ≥ 3.15 and nlohmann-json. On macOS:

```sh
brew install nlohmann-json
```

From `opentrackio-cpp/`:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DOPENTRACKIO_BUILD_TOOLS=ON
cmake --build build --target dump_sample --config Release
```

Binary lands at: `build/tools/dump_sample/dump_sample`

## Run

From `battery-tester/`:

```sh
# Single canonical fixture — Python + C++
python run.py --fixture complete_static_example

# All four canonical fixtures — Python + C++
python run.py
```

Each run writes a dated sequential pair of report files:
`battery-tester-YYYY-MM-DD-N.txt` (human-readable) and
`battery-tester-YYYY-MM-DD-N.json` (machine-readable; schema version 1 — see
`report_schema.py`). The text report is rendered from the same structure
written to the JSON report, not computed independently.

### Exit codes

| Code | Meaning | Condition |
|---|---|---|
| 0 | Clean success | Preflight OK/WARN, run completed, 0 DIVERGE and 0 UNCOMPARABLE |
| 1 | Invalid CLI config | Bad arguments, `--fixture` names a nonexistent stem, or empty `--generated` corpus |
| 2 | Unexpected divergence | Run completed but found DIVERGE and/or UNCOMPARABLE fields |
| 3 | Infra/setup failure | Preflight FAILed — no fixtures were run, no report was written |
| 4 | Incomplete run | A requested fixture file was missing mid-run |

A nonzero exit never means "the harness found a bug" and "the harness couldn't
run" are the same thing — codes 2 and 3/4 are deliberately distinct.

### With the Lean oracle

Pass `--with-lean` to add the proof-backed Lean adapter as a third column:

```sh
# Single fixture — Python + C++ + Lean
python run.py --fixture complete_static_example --with-lean

# All four canonical fixtures — Python + C++ + Lean
python run.py --with-lean

# Generated corpus — Python + C++ + Lean
python run.py --generated --with-lean
```

Requires Lean 4 and Lake to be installed and `lake` in `PATH`. The Lean project must
be built at least once from `opentrackio-proof/`:

```sh
lake build
```

The Lean adapter runs `lake env lean --run` for each fixture. This takes a few seconds
per fixture. If Lean is unavailable or fails, it reports a specific `Outcome` (e.g.
`ADAPTER_INIT_FAILURE`, `TIMEOUT`) rather than crashing the harness — see "Fail-closed
adapter execution" below.

## Generated corpus

A parametric corpus of 76 fixtures can be generated to exercise the full value space of all 18 comparison fields — boundary values, mid-range values, and optional-field presence/absence combinations:

```sh
# Requires requirements-fixtures.txt, not just requirements.txt (see Setup)
pip install -r requirements-fixtures.txt

# Generate fixtures (writes to fixtures/generated/, not committed to git)
python generate_fixtures.py

# Run all three adapters against the full corpus
python run.py --generated --with-lean
```

The generated corpus covers: translation ±100 m, rotation ±179.999°, 5 sample rates, all timecode boundary values, epoch 0 through realistic timestamps, 4 sensor resolutions, 6 focal lengths, and one fixture each where `sampleTimestamp`, `activeSensorResolution`, `serialNumber`, and `pinholeFocalLength` are absent.

Each generation run writes `fixtures/generated/MANIFEST.json` recording the
generator and camdkit commits used, fixture count, variant labels, and a
generation timestamp (gitignored, like the fixtures themselves — see
`generate_fixtures.py`). **Non-determinism caveat:** fixture *selection* is a
fully deterministic, hand-authored list (no RNG) — but each fixture's
`sample_id`/`source_id` is a freshly generated UUID on every run, so the raw
fixture JSON bytes are not byte-identical across regenerations even though
every compared field is. `report_schema.fixture_corpus_hash()` hashes only the
18 comparison-relevant fields extracted from each fixture, not raw file bytes,
for exactly this reason.

## Fail-closed adapter execution

Every adapter invocation is classified into one of the `Outcome` categories
defined in `result_types.py` — `SUCCESS`, `DEPENDENCY_UNAVAILABLE`,
`ADAPTER_INIT_FAILURE`, `INVALID_FIXTURE`, `ADAPTER_EXEC_FAILURE`, `TIMEOUT`,
`MALFORMED_OUTPUT`, `EXPLICITLY_SKIPPED`, `COMPARISON_INFRA_FAILURE` — never
collapsed to a bare `None`/`null`. The two Python-based adapters
(`python_adapter.py`, `lean_adapter.py`) emit a one-line JSON envelope on
stdout naming their own category on failure; the C++ adapter (an external
binary we cannot modify) is classified by `run.py` from its exit code and
stdout shape instead — a documented, permanent asymmetry.

Field verdicts (`FieldVerdict` in `result_types.py`) follow from this: if any
contributing adapter did not reach `SUCCESS` for a fixture, every field from
that fixture is `UNCOMPARABLE` — not `DIVERGE`, not `MISSING`. `MISSING` is
reserved for fields every successfully-run adapter explicitly reports as JSON
`null`. This is the fix for the original defect: an adapter crash (e.g. a
missing `cbor2`) and a field adapters genuinely agree is absent used to render
identically; they no longer do.

## Property tests

Hypothesis property tests verify the comparison logic invariants
(PASS/DIVERGE/MISSING/UNCOMPARABLE verdict rules, NaN/Inf handling, aggregate
count correctness) without subprocesses, plus mocked-subprocess regression
tests for every `Outcome` category and one real-integration test:

```sh
python -m pytest tests/ -v -m "not slow"   # fast, mocked — no real subprocesses
python -m pytest tests/ -v -m slow         # real adapters against complete_static_example
```

## Demo walkthrough

**Flow 1 — single fixture table**
```
python run.py --fixture complete_static_example --with-lean
```
Open the report file. See all 18 fields agree (`PASS`) across all three adapters,
including `lens.pinholeFocalLength`:
```
lens.pinholeFocalLength    24.305    24.305    24.305    PASS
```

**Flow 2 — the historical divergence (for demonstration only)**
This no longer occurs against the pinned camdkit commit. To see it, check out camdkit
at the pre-fix commit `b7d4fadf4` in a disposable worktree (see "What it demonstrates"
above), point an adapter invocation at that checkout instead of the real one, and
compare:
```
lens.pinholeFocalLength    null    24.305    24.305    DIVERGE
```
Python returned `null` because `opentrackio_lib.py:get_focal_length()` read
`lens.focalLength`, which is not a key in the v1.0.1 schema. The C++ and Lean adapters
correctly read `lens.pinholeFocalLength`; the Lean decoder is formally verified, so the
normative key name is not a judgment call.

**Flow 3 — aggregate**
```
python run.py --with-lean
```
Four fixture tables plus an aggregate: `59 pass, 0 diverge, 13 missing, 0 uncomparable`
(Python+C++) or the three-way equivalent with `--with-lean`. `MISSING` entries are
expected for the "recommended" fixtures, which intentionally omit many fields.

**Flow 4 — the full generated corpus**
```sh
pip install -r requirements-fixtures.txt
python generate_fixtures.py
python run.py --generated --with-lean
```
76 generated fixtures, three-way: `1362 pass, 0 diverge, 6 missing, 0 uncomparable`
(re-confirmed 2026-11-30 against the pinned sibling commits — see
`audit/DIFFERENTIAL_TESTING_HARDENING.md`).

## Lean adapter

The Lean adapter is a proof-backed semantic oracle. It is not another parser implementation —
it is the formally verified OpenTrackIO data model from `opentrackio-proof/`, exercised
against the same 18 comparison fields.

**What it adds:**

- A third independent column in the comparison table, derived from the verified Lean decoder
- Confirmation that key names are normative: the Lean decoder was proved correct against the
  schema, so if it reads `lens.pinholeFocalLength` and Python reads `lens.focalLength`, the
  harness can attribute the divergence unambiguously
- Catches key-name bugs, missing-field bugs, and field-path bugs that are invisible to
  implementation-vs-implementation testing when both implementations share the same defect

**What it does not do:**

- It does not verify byte-level JSON parsing — Python's `json.load` converts the fixture
  before the Lean model sees it
- It does not replace the C++ or Python adapters
- It does not add new protocol semantics decisions; it reflects the verified model exactly

**Architecture:**

```
fixture.json
    └── json.load (Python)
            └── _py_to_lean(): Python JSON value → Lean JsonValue AST literal
                    └── lake env lean --run <generated runner>
                            └── decodeSample → Sample → 18 fields (TSV)
                                    └── parsed by Python → JSON dict
```

The Lean adapter is in `adapters/lean_adapter.py`. The Lean-side field extraction is
in `opentrackio_parser/HarnessAdapter.lean` (part of the `opentrackio-proof` project).

## Fixtures

Generated from camdkit at v1.0.1 and stored in `fixtures/`. They are not the "classic" examples
from the camdkit test resources (which are v0.9.3 and rejected by the Mo-Sys library).

## Comparison fields

| Field | Notes |
|---|---|
| `protocol.name` | String equality |
| `protocol.version` | String equality (`"1.0.1"`) |
| `tracker.slate` | String equality |
| `tracker.serialNumber` | Read from `static.tracker` by Python; from merged `sample.tracker` by C++ |
| `timing.timecode` | Zero-padded `HH:MM:SS:FF` |
| `timing.sampleTimestamp.seconds` | Epoch seconds (integer) |
| `timing.sampleTimestamp.nanoseconds` | Integer |
| `timing.sampleRate` | Float, tolerance 1e-9 |
| `camera.activeSensorResolution.width` | Integer pixels |
| `camera.activeSensorResolution.height` | Integer pixels |
| `transforms.Camera.translation.{x,y,z}` | Meters, float tolerance 1e-9 |
| `transforms.Camera.rotation.{pan,tilt,roll}` | Degrees, float tolerance 1e-9 |
| `lens.focusDistance` | Raw from JSON |
| `lens.pinholeFocalLength` | Agrees (18/18, re-verified 2026-11-30). Historically diverged — Python read the wrong key — until camdkit [PR#210](https://github.com/SMPTE/ris-osvp-metadata-camdkit/pull/210) (commit `8ffe4d5`, 2026-05-21); the pinned commit (`dc56404`, see `PINNED_REVISIONS.json`) is a descendant of that fix |

## Pinned revisions and reproducibility

`PINNED_REVISIONS.json` records the exact sibling-repository commits (camdkit,
opentrackio-cpp) and toolchain versions used to produce the "What it
demonstrates" results above. It is hand-maintained and never auto-rewritten;
`preflight.py` compares the live checkouts against it on every run and WARNs
(does not silently accept or auto-correct) on drift. See
`audit/DIFFERENTIAL_TESTING_HARDENING.md` for the full reproduction
transcript, including how the historical 17/18 finding was independently
re-confirmed via a disposable `git worktree` before concluding it no longer
applies to the pinned commit.
