#!/usr/bin/env python3
"""
battery-tester/run.py
Differential test harness for OpenTrackIO parser implementations.

Runs preflight validation, then all configured adapters on each fixture,
compares field-by-field, writes a machine-readable JSON report and a
human-readable text report derived from the same structure.

Exit codes (see README.md "Exit codes" section):
  0  clean success           — preflight OK/WARN, run completed, 0 diverge, 0 uncomparable
  1  invalid CLI config      — bad arguments, --fixture names a nonexistent stem, empty --generated corpus
  2  unexpected divergence   — run completed but found DIVERGE and/or UNCOMPARABLE fields
  3  infra/setup failure     — preflight FAILed; no fixtures were run
  4  incomplete run          — a requested fixture file was missing mid-run
"""

import argparse
import json
import subprocess
import sys
import time
from datetime import date
from pathlib import Path
from typing import Dict, Optional

from preflight import run_preflight, print_report, _load_pinned_revisions
from report_schema import (
    RunResult,
    FixtureResult,
    collect_environment_metadata,
    compare_field_values,
    fixture_corpus_hash,
    render_text_report,
    write_json_report,
    RESULT_SCHEMA_VERSION,
)
from result_types import AdapterResult, FieldValue, Outcome
from report_schema import _values_agree

FLOAT_TOLERANCE = 1e-9


def compare_values(a, b) -> bool:
    """Thin, stable wrapper over report_schema._values_agree (NaN/Inf-aware,
    see report_schema.py), kept as a public name for tests/test_properties.py."""
    return _values_agree(a, b, FLOAT_TOLERANCE)

_HERE = Path(__file__).resolve().parent        # battery-tester/
_REPO_ROOT = _HERE.parent
_CAMDKIT = _HERE.parents[1] / "ris-osvp-metadata-camdkit"  # github/ris-osvp-metadata-camdkit
_CPP_FORK = _HERE.parents[1] / "opentrackio-cpp"           # github/opentrackio-cpp

FIXTURES_DIR = _HERE / "fixtures"
FIXTURES = [
    "complete_static_example.json",
    "complete_dynamic_example.json",
    "recommended_static_example.json",
    "recommended_dynamic_example.json",
]

# Each adapter: name, command list ("{fixture}" is replaced with the path),
# whether it speaks the structured JSON envelope (see result_types.py).
_ADAPTERS_BASE = [
    {
        "name": "python",
        "cmd": [sys.executable, str(_HERE / "adapters/python_adapter.py"), "{fixture}"],
        "envelope": True,
    },
    {
        "name": "cpp-mosys",
        "cmd": [
            str(_CPP_FORK / "build/tools/dump_sample/dump_sample"),
            "{fixture}",
        ],
        "envelope": False,
    },
]

_LEAN_ADAPTER = {
    "name": "lean",
    "cmd": [sys.executable, str(_HERE / "adapters/lean_adapter.py"), "{fixture}"],
    "envelope": True,
}

COMPARISON_FIELDS = [
    "protocol.name",
    "protocol.version",
    "tracker.slate",
    "tracker.serialNumber",
    "timing.timecode",
    "timing.sampleTimestamp.seconds",
    "timing.sampleTimestamp.nanoseconds",
    "timing.sampleRate",
    "camera.activeSensorResolution.width",
    "camera.activeSensorResolution.height",
    "transforms.Camera.translation.x",
    "transforms.Camera.translation.y",
    "transforms.Camera.translation.z",
    "transforms.Camera.rotation.pan",
    "transforms.Camera.rotation.tilt",
    "transforms.Camera.rotation.roll",
    "lens.focusDistance",
    "lens.pinholeFocalLength",
]

_TAIL_CHARS = 2000


def resolve_report_path(ext: str) -> Path:
    today = date.today().isoformat()
    n = 1
    while True:
        p = Path(f"battery-tester-{today}-{n}.{ext}")
        if not p.exists() and not Path(f"battery-tester-{today}-{n}.txt").exists() and not Path(f"battery-tester-{today}-{n}.json").exists():
            return p
        n += 1


def run_adapter(adapter: dict, fixture_path: Path, timeout: float = 30.0) -> AdapterResult:
    """Runs one adapter against one fixture and classifies the outcome.

    For an envelope-speaking adapter (python, lean), the adapter itself names
    its own failure category in the JSON envelope on stdout. For a non-
    envelope adapter (cpp-mosys, an external binary we cannot modify), the
    category is inferred from exit code / stdout shape — a documented,
    permanent asymmetry (see result_types.py).
    """
    name = adapter["name"]
    cmd = [c.replace("{fixture}", str(fixture_path)) for c in adapter["cmd"]]
    start = time.monotonic()

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError as exc:
        return AdapterResult(
            adapter_name=name,
            outcome=Outcome.ADAPTER_INIT_FAILURE,
            diagnostic=f"Adapter executable not found: {exc}",
            duration_s=time.monotonic() - start,
        )
    except subprocess.TimeoutExpired as exc:
        return AdapterResult(
            adapter_name=name,
            outcome=Outcome.TIMEOUT,
            diagnostic=f"Adapter exceeded {timeout}s timeout",
            stdout_tail=(exc.stdout or "")[-_TAIL_CHARS:] if isinstance(exc.stdout, str) else "",
            stderr_tail=(exc.stderr or "")[-_TAIL_CHARS:] if isinstance(exc.stderr, str) else "",
            duration_s=time.monotonic() - start,
        )

    duration = time.monotonic() - start
    stdout_tail = result.stdout[-_TAIL_CHARS:]
    stderr_tail = result.stderr[-_TAIL_CHARS:]

    if adapter["envelope"]:
        return _classify_envelope_adapter(name, result, duration, stdout_tail, stderr_tail)
    return _classify_legacy_adapter(name, result, duration, stdout_tail, stderr_tail)


def _classify_envelope_adapter(name, result, duration, stdout_tail, stderr_tail) -> AdapterResult:
    try:
        payload = json.loads(result.stdout.strip())
    except json.JSONDecodeError:
        return AdapterResult(
            adapter_name=name,
            outcome=Outcome.MALFORMED_OUTPUT,
            exit_code=result.returncode,
            diagnostic="stdout is not valid JSON",
            stdout_tail=stdout_tail,
            stderr_tail=stderr_tail,
            duration_s=duration,
        )

    status = payload.get("status")
    if status == "ok" and "fields" in payload:
        fields = {
            fname: FieldValue(present=fv.get("present", False), value=fv.get("value"))
            for fname, fv in payload["fields"].items()
        }
        return AdapterResult(
            adapter_name=name,
            outcome=Outcome.SUCCESS,
            fields=fields,
            exit_code=result.returncode,
            stdout_tail=stdout_tail,
            stderr_tail=stderr_tail,
            duration_s=duration,
        )
    if status == "error" and "category" in payload:
        try:
            outcome = Outcome[payload["category"]]
        except KeyError:
            outcome = Outcome.MALFORMED_OUTPUT
        return AdapterResult(
            adapter_name=name,
            outcome=outcome,
            exit_code=result.returncode,
            diagnostic=payload.get("diagnostic", ""),
            stdout_tail=stdout_tail,
            stderr_tail=stderr_tail,
            duration_s=duration,
        )

    return AdapterResult(
        adapter_name=name,
        outcome=Outcome.MALFORMED_OUTPUT,
        exit_code=result.returncode,
        diagnostic="stdout JSON missing expected envelope shape (status/fields or status/category)",
        stdout_tail=stdout_tail,
        stderr_tail=stderr_tail,
        duration_s=duration,
    )


def _classify_legacy_adapter(name, result, duration, stdout_tail, stderr_tail) -> AdapterResult:
    """cpp-mosys: an external binary with no envelope contract (see result_types.py)."""
    try:
        parsed = json.loads(result.stdout.strip())
    except json.JSONDecodeError:
        if result.returncode != 0:
            return AdapterResult(
                adapter_name=name,
                outcome=Outcome.ADAPTER_EXEC_FAILURE,
                exit_code=result.returncode,
                diagnostic=f"Nonzero exit, no valid JSON on stdout. stderr tail: {stderr_tail[-300:]}",
                stdout_tail=stdout_tail,
                stderr_tail=stderr_tail,
                duration_s=duration,
            )
        return AdapterResult(
            adapter_name=name,
            outcome=Outcome.MALFORMED_OUTPUT,
            exit_code=result.returncode,
            diagnostic="Exit 0 but stdout is not valid JSON",
            stdout_tail=stdout_tail,
            stderr_tail=stderr_tail,
            duration_s=duration,
        )

    if result.returncode != 0:
        return AdapterResult(
            adapter_name=name,
            outcome=Outcome.ADAPTER_EXEC_FAILURE,
            exit_code=result.returncode,
            diagnostic=f"Nonzero exit despite valid JSON on stdout. stderr tail: {stderr_tail[-300:]}",
            stdout_tail=stdout_tail,
            stderr_tail=stderr_tail,
            duration_s=duration,
        )

    if not isinstance(parsed, dict):
        return AdapterResult(
            adapter_name=name,
            outcome=Outcome.MALFORMED_OUTPUT,
            exit_code=result.returncode,
            diagnostic="stdout JSON is not an object",
            stdout_tail=stdout_tail,
            stderr_tail=stderr_tail,
            duration_s=duration,
        )

    fields = {
        fname: FieldValue(present=fname in parsed, value=parsed.get(fname))
        for fname in COMPARISON_FIELDS
    }
    return AdapterResult(
        adapter_name=name,
        outcome=Outcome.SUCCESS,
        fields=fields,
        exit_code=result.returncode,
        stdout_tail=stdout_tail,
        stderr_tail=stderr_tail,
        duration_s=duration,
    )


def compare_samples(adapter_results: Dict[str, AdapterResult]) -> list:
    comparisons = []
    for field_name in COMPARISON_FIELDS:
        fc = compare_field_values(field_name, adapter_results, FLOAT_TOLERANCE)
        comparisons.append(
            {"field": fc.field, "values": fc.values, "verdict": fc.verdict}
        )
    return comparisons


def _count_verdicts(comparisons: list):
    from result_types import FieldVerdict

    counts = {v.value: 0 for v in FieldVerdict}
    for c in comparisons:
        counts[c["verdict"]] += 1
    return (
        counts[FieldVerdict.PASS.value],
        counts[FieldVerdict.DIVERGE.value],
        counts[FieldVerdict.MISSING.value],
        counts[FieldVerdict.UNCOMPARABLE.value],
    )


def main():
    parser = argparse.ArgumentParser(description="OpenTrackIO differential test harness")
    parser.add_argument(
        "--fixture",
        help="Run a single fixture by name stem (e.g. complete_static_example)",
    )
    parser.add_argument(
        "--generated",
        action="store_true",
        help="Run against all fixtures in fixtures/generated/ (produced by generate_fixtures.py)",
    )
    parser.add_argument(
        "--with-lean",
        action="store_true",
        help="Include the Lean proof-backed oracle adapter (requires lake env lean --run)",
    )
    parser.add_argument(
        "--preflight",
        action="store_true",
        help="Run preflight checks only, print the report, and exit (no report file written)",
    )
    args = parser.parse_args()

    preflight_report = run_preflight(with_lean=args.with_lean, with_generated=args.generated)

    if args.preflight:
        print_report(preflight_report)
        sys.exit(0 if preflight_report.ok else 3)

    if not preflight_report.ok:
        print_report(preflight_report, stream=sys.stderr)
        print(
            "\nPREFLIGHT FAILED: refusing to run and produce a report. "
            "Fix the FAILed checks above, or run `python preflight.py` for details.",
            file=sys.stderr,
        )
        sys.exit(3)

    if args.generated:
        fixture_paths = sorted(
            p for p in (FIXTURES_DIR / "generated").glob("*.json") if p.name != "MANIFEST.json"
        )
        if not fixture_paths:
            print("ERROR: fixtures/generated/ is empty. Run generate_fixtures.py first.", file=sys.stderr)
            sys.exit(1)
    elif args.fixture:
        stem = args.fixture
        if not stem.endswith(".json"):
            stem += ".json"
        candidate = FIXTURES_DIR / stem
        if not candidate.exists():
            print(f"ERROR: fixture not found: {candidate}", file=sys.stderr)
            sys.exit(1)
        fixture_paths = [candidate]
    else:
        fixture_paths = [FIXTURES_DIR / f for f in FIXTURES]

    ADAPTERS = list(_ADAPTERS_BASE)
    if args.with_lean:
        ADAPTERS.append(_LEAN_ADAPTER)

    adapter_names = [a["name"] for a in ADAPTERS]

    env_metadata = collect_environment_metadata(_REPO_ROOT, _load_pinned_revisions())

    totals = {"fixtures": 0, "total": 0, "pass": 0, "diverge": 0, "missing": 0, "uncomparable": 0}
    fixtures_out = []
    incomplete = False

    for fixture_path in fixture_paths:
        if not fixture_path.exists():
            print(f"WARNING: fixture not found: {fixture_path}", file=sys.stderr)
            incomplete = True
            continue

        adapter_results: Dict[str, AdapterResult] = {}
        for adapter in ADAPTERS:
            adapter_results[adapter["name"]] = run_adapter(adapter, fixture_path)

        comparisons = compare_samples(adapter_results)
        p, d, m, u = _count_verdicts(comparisons)

        fixtures_out.append(
            FixtureResult(
                fixture_name=fixture_path.stem,
                fixture_path=str(fixture_path),
                adapter_outcomes={
                    name: {
                        "outcome": ar.outcome.value,
                        "exit_code": ar.exit_code,
                        "duration_s": ar.duration_s,
                        "diagnostic": ar.diagnostic,
                    }
                    for name, ar in adapter_results.items()
                },
                comparisons=comparisons,
                pass_count=p,
                diverge_count=d,
                missing_count=m,
                uncomparable_count=u,
            ).__dict__
        )

        totals["fixtures"] += 1
        totals["total"] += len(comparisons)
        totals["pass"] += p
        totals["diverge"] += d
        totals["missing"] += m
        totals["uncomparable"] += u

    if totals["fixtures"] == 0:
        print("ERROR: no fixtures were run.", file=sys.stderr)
        sys.exit(1)

    if incomplete:
        exit_code = 4
    elif totals["diverge"] > 0 or totals["uncomparable"] > 0:
        exit_code = 2
    else:
        exit_code = 0

    corpus_kind = "generated" if args.generated else ("single" if args.fixture else "canonical")
    corpus_hash = fixture_corpus_hash(fixture_paths, COMPARISON_FIELDS)

    run_result = RunResult(
        schema_version=RESULT_SCHEMA_VERSION,
        run_date=date.today().isoformat(),
        repo_commit=env_metadata["repo_commit"],
        sibling_commits=env_metadata["sibling_commits"],
        sibling_dirty=env_metadata["sibling_dirty"],
        dependency_versions=env_metadata["dependency_versions"],
        adapters_run=adapter_names,
        float_tolerance=FLOAT_TOLERANCE,
        fixture_corpus={
            "kind": corpus_kind,
            "count": totals["fixtures"],
            "comparison_fields_sha256": corpus_hash,
        },
        fixtures=fixtures_out,
        totals=totals,
        exit_code=exit_code,
        preflight_warnings=[c.detail for c in preflight_report.checks if c.status.value == "WARN"],
    )

    txt_path = resolve_report_path("txt")
    json_path = txt_path.with_suffix(".json")

    write_json_report(run_result, json_path)
    txt_path.write_text(render_text_report(run_result))

    print(f"Writing report to: {txt_path} and {json_path}")
    print(
        f"Done. {totals['pass']} pass, {totals['diverge']} diverge, "
        f"{totals['missing']} missing, {totals['uncomparable']} uncomparable "
        f"across {totals['fixtures']} fixture(s)."
    )
    print(f"Exit code: {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
