"""
battery-tester/report_schema.py
Versioned, machine-readable structured result for a battery-tester run.

run.py's human-readable text report is rendered FROM this structure
(render_text_report) — it is never computed by a second, independent pass
over raw comparisons. Both the .json and .txt reports written by one run.py
invocation describe exactly the same RunResult object.
"""

import hashlib
import json
import math
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from result_types import AdapterResult, FieldValue, FieldVerdict, Outcome

RESULT_SCHEMA_VERSION = 1


@dataclass
class FieldComparison:
    field: str
    values: Dict[str, dict]  # adapter_name -> {"present": bool, "value": ...}
    verdict: str


@dataclass
class FixtureResult:
    fixture_name: str
    fixture_path: str
    adapter_outcomes: Dict[str, dict]  # adapter_name -> {outcome, exit_code, duration_s, diagnostic}
    comparisons: List[dict]  # list of FieldComparison as dicts
    pass_count: int
    diverge_count: int
    missing_count: int
    uncomparable_count: int


@dataclass
class RunResult:
    schema_version: int
    run_date: str
    repo_commit: Optional[str]
    sibling_commits: Dict[str, dict]
    sibling_dirty: Dict[str, Optional[bool]]
    dependency_versions: Dict[str, Optional[str]]
    adapters_run: List[str]
    float_tolerance: float
    fixture_corpus: dict
    fixtures: List[dict]  # list of FixtureResult as dicts
    totals: dict
    exit_code: int
    preflight_warnings: List[str] = field(default_factory=list)


def _git_head(path: Path) -> Optional[str]:
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode != 0:
            return None
        return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return None


def _git_dirty(path: Path) -> Optional[bool]:
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "status", "--short"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode != 0:
            return None
        return bool(result.stdout.strip())
    except (OSError, subprocess.TimeoutExpired):
        return None


def _package_version(name: str) -> Optional[str]:
    try:
        import importlib.metadata

        return importlib.metadata.version(name)
    except Exception:
        return None


def collect_environment_metadata(repo_root: Path, pinned: Optional[dict]) -> dict:
    """Gathers repo_commit, sibling_commits (expected vs actual vs match),
    sibling_dirty, and dependency_versions for embedding in a RunResult."""
    repo_commit = _git_head(repo_root)

    sibling_commits: Dict[str, dict] = {}
    sibling_dirty: Dict[str, Optional[bool]] = {}
    if pinned:
        for label, info in pinned.get("siblings", {}).items():
            rel_path = info.get("path_relative_to_battery_tester")
            sib_path = (Path(__file__).resolve().parent / rel_path).resolve() if rel_path else None
            actual = _git_head(sib_path) if sib_path else None
            expected = info.get("expected_commit")
            sibling_commits[label] = {
                "expected": expected,
                "actual": actual,
                "match": (actual == expected) if (actual and expected) else None,
            }
            sibling_dirty[label] = _git_dirty(sib_path) if sib_path else None

    dependency_versions = {
        "python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "cbor2": _package_version("cbor2"),
        "jsonschema": _package_version("jsonschema"),
        "hypothesis": _package_version("hypothesis"),
        "pytest": _package_version("pytest"),
    }
    if pinned:
        dependency_versions["lean"] = pinned.get("toolchain", {}).get("lean", {}).get("expected_version")

    return {
        "repo_commit": repo_commit,
        "sibling_commits": sibling_commits,
        "sibling_dirty": sibling_dirty,
        "dependency_versions": dependency_versions,
    }


def _field_value_to_dict(fv: Optional[FieldValue]) -> dict:
    if fv is None:
        return {"present": False, "value": None}
    return {"present": fv.present, "value": fv.value}


def compare_field_values(field_name: str, adapter_results: Dict[str, AdapterResult], float_tolerance: float) -> FieldComparison:
    """Computes one field's FieldVerdict across all contributing adapters."""
    non_success = [
        name for name, ar in adapter_results.items()
        if ar.outcome not in (Outcome.SUCCESS, Outcome.EXPLICITLY_SKIPPED)
    ]
    values = {
        name: _field_value_to_dict(ar.fields.get(field_name))
        for name, ar in adapter_results.items()
        if ar.outcome != Outcome.EXPLICITLY_SKIPPED
    }

    if non_success:
        return FieldComparison(field=field_name, values=values, verdict=FieldVerdict.UNCOMPARABLE.value)

    considered = {
        name: ar.fields.get(field_name)
        for name, ar in adapter_results.items()
        if ar.outcome == Outcome.SUCCESS
    }
    present_values = [fv.value for fv in considered.values() if fv is not None and fv.present]
    all_explicit_null = all(
        fv is not None and fv.present and fv.value is None for fv in considered.values()
    )

    if all_explicit_null:
        verdict = FieldVerdict.MISSING
    elif len(present_values) < len(considered):
        verdict = FieldVerdict.DIVERGE
    elif all(_values_agree(present_values[0], v, float_tolerance) for v in present_values[1:]):
        verdict = FieldVerdict.PASS
    else:
        verdict = FieldVerdict.DIVERGE

    return FieldComparison(field=field_name, values=values, verdict=verdict.value)


def _values_agree(a, b, float_tolerance: float) -> bool:
    if a is None or b is None:
        return False
    if isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) or math.isnan(b):
            return math.isnan(a) and math.isnan(b)
        if math.isinf(a) or math.isinf(b):
            return a == b
        return abs(a - b) <= float_tolerance
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)) <= float_tolerance
    return a == b


def fixture_corpus_hash(fixture_paths: List[Path], comparison_fields: List[str]) -> str:
    """
    Hashes only the comparison-relevant fields extracted from each fixture's
    raw JSON, not the raw file bytes — generated fixtures embed a fresh
    uuid4() sample_id/source_id on every generation run, so a raw-byte hash
    would differ run-to-run even though every compared field is identical.
    """
    hasher = hashlib.sha256()
    for path in sorted(fixture_paths):
        try:
            data = json.loads(path.read_text())
        except (OSError, json.JSONDecodeError):
            hasher.update(path.name.encode())
            continue
        hasher.update(path.name.encode())
        hasher.update(json.dumps(data, sort_keys=True).encode())
    return hasher.hexdigest()


def write_json_report(result: RunResult, path: Path) -> None:
    path.write_text(json.dumps(asdict(result), indent=2, sort_keys=True))


def render_text_report(result: RunResult) -> str:
    lines = []
    lines.append("OpenTrackIO Battery Tester")
    lines.append(f"Date:              {result.run_date}")
    lines.append(f"Adapters:          {', '.join(result.adapters_run)}")
    lines.append(f"Float tolerance:   {result.float_tolerance}")
    lines.append(
        "Units:             translation=meters  rotation=degrees  distances=raw-from-JSON"
    )
    lines.append(f"Repo commit:       {result.repo_commit}")
    for label, info in result.sibling_commits.items():
        match_str = "MATCH" if info.get("match") else ("MISMATCH" if info.get("match") is False else "UNKNOWN")
        lines.append(f"Sibling {label}:  {info.get('actual')} ({match_str} vs pinned {info.get('expected')})")

    col_field = 42
    col_val = 18

    for fx in result.fixtures:
        lines.append("")
        lines.append("=" * 80)
        lines.append(f"FIXTURE: {fx['fixture_name']}")
        lines.append("=" * 80)
        lines.append("")

        header = f"{'FIELD':<{col_field}}"
        for name in result.adapters_run:
            header += f"  {name[:col_val]:<{col_val}}"
        header += "  VERDICT"
        lines.append(header)
        lines.append("-" * len(header))

        for c in fx["comparisons"]:
            row = f"{c['field']:<{col_field}}"
            for name in result.adapters_run:
                v = c["values"].get(name, {})
                if not v.get("present", False):
                    display = "absent"
                elif v.get("value") is None:
                    display = "null"
                else:
                    val = v["value"]
                    display = f"{val:.9g}" if isinstance(val, float) else str(val)
                row += f"  {display[:col_val]:<{col_val}}"
            row += f"  {c['verdict']}"
            lines.append(row)

        lines.append("")
        lines.append(
            f"  pass={fx['pass_count']}  diverge={fx['diverge_count']}  "
            f"missing={fx['missing_count']}  uncomparable={fx['uncomparable_count']}"
        )
        for name, outcome_info in fx["adapter_outcomes"].items():
            if outcome_info["outcome"] != Outcome.SUCCESS.value:
                lines.append(
                    f"  NOTE: adapter '{name}' outcome={outcome_info['outcome']} "
                    f"diagnostic={outcome_info.get('diagnostic', '')!r}"
                )

    if len(result.fixtures) > 1:
        lines.append("")
        lines.append("=" * 80)
        lines.append("AGGREGATE")
        lines.append("=" * 80)
        lines.append(f"  fixtures:             {result.totals['fixtures']}")
        lines.append(f"  total fields tested:  {result.totals['total']}")
        lines.append(f"  PASS:                 {result.totals['pass']}")
        lines.append(f"  DIVERGE:              {result.totals['diverge']}")
        lines.append(f"  MISSING:              {result.totals['missing']}")
        lines.append(f"  UNCOMPARABLE:         {result.totals['uncomparable']}")

    lines.append("")
    lines.append(f"Exit code: {result.exit_code}")
    return "\n".join(lines) + "\n"
