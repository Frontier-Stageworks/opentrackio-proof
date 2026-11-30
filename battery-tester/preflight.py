#!/usr/bin/env python3
"""
battery-tester/preflight.py
Validates the environment before a battery-tester run.

run.py always calls run_preflight() before opening a report file; any FAIL
blocks a normal run (sys.exit(3)) so an infrastructure problem can never be
silently reported as a conformance result. Run directly for a human-readable
report: `python preflight.py [--with-lean] [--generated]`.
"""

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import List, Optional

_HERE = Path(__file__).resolve().parent               # battery-tester/
_REPO_ROOT = _HERE.parent                              # opentrackio-proof/
_CAMDKIT = _HERE.parents[1] / "ris-osvp-metadata-camdkit"
_CPP_FORK = _HERE.parents[1] / "opentrackio-cpp"
_PINNED_REVISIONS_PATH = _HERE / "PINNED_REVISIONS.json"
_CANONICAL_FIXTURES_DIR = _HERE / "fixtures"
_CANONICAL_FIXTURES = [
    "complete_static_example.json",
    "complete_dynamic_example.json",
    "recommended_static_example.json",
    "recommended_dynamic_example.json",
]
_CPP_BINARY = _CPP_FORK / "build/tools/dump_sample/dump_sample"
_LEAN_BUILD_DIR = _REPO_ROOT / ".lake" / "build"


class CheckStatus(Enum):
    OK = "OK"
    WARN = "WARN"
    FAIL = "FAIL"


@dataclass
class CheckResult:
    name: str
    status: CheckStatus
    detail: str


@dataclass
class PreflightReport:
    checks: List[CheckResult]

    @property
    def ok(self) -> bool:
        """True iff no check FAILed. WARNs do not block a run."""
        return not any(c.status == CheckStatus.FAIL for c in self.checks)

    @property
    def has_warnings(self) -> bool:
        return any(c.status == CheckStatus.WARN for c in self.checks)


def _load_pinned_revisions() -> Optional[dict]:
    try:
        return json.loads(_PINNED_REVISIONS_PATH.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def _check_python_interpreter(pinned: Optional[dict]) -> CheckResult:
    actual = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    expected = None
    if pinned:
        expected = pinned.get("toolchain", {}).get("python_interpreter", {}).get(
            "camdkit_declared_requirement"
        )
    if expected and sys.version_info[0:2] != (3, 11):
        return CheckResult(
            "python_interpreter_version",
            CheckStatus.WARN,
            f"Running Python {actual}; camdkit declares requires-python "
            f"{expected!r}. Observed to work under this mismatch as of the "
            f"last recorded differential run, but not a verified-compatible "
            f"combination. See PINNED_REVISIONS.json.",
        )
    return CheckResult(
        "python_interpreter_version", CheckStatus.OK, f"Running Python {actual}."
    )


def _check_importable(name: str, required: bool) -> CheckResult:
    spec = importlib.util.find_spec(name)
    if spec is not None:
        return CheckResult(f"package:{name}", CheckStatus.OK, f"{name} is importable.")
    status = CheckStatus.FAIL if required else CheckStatus.WARN
    return CheckResult(
        f"package:{name}", status, f"{name} is not importable (pip install {name})."
    )


def _check_sibling_present(label: str, path: Path) -> CheckResult:
    if path.is_dir():
        return CheckResult(f"{label}_present", CheckStatus.OK, f"{path} exists.")
    return CheckResult(
        f"{label}_present",
        CheckStatus.FAIL,
        f"{path} does not exist — the {label} sibling checkout is required.",
    )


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


def _check_sibling_commit(label: str, path: Path, pinned: Optional[dict]) -> CheckResult:
    if not path.is_dir():
        return CheckResult(
            f"{label}_commit", CheckStatus.FAIL, f"{path} does not exist; cannot check commit."
        )
    expected = None
    if pinned:
        expected = pinned.get("siblings", {}).get(label, {}).get("expected_commit")
    actual = _git_head(path)
    if actual is None:
        return CheckResult(
            f"{label}_commit", CheckStatus.WARN, f"Could not determine HEAD commit for {path}."
        )
    dirty = _git_dirty(path)
    if dirty:
        return CheckResult(
            f"{label}_commit",
            CheckStatus.WARN,
            f"{label} checkout at {actual[:12]} has uncommitted changes "
            f"(git status --short is nonempty) — PINNED_REVISIONS.json comparison may not reflect "
            f"what will actually run.",
        )
    if expected is None:
        return CheckResult(
            f"{label}_commit", CheckStatus.WARN, f"No expected_commit recorded for {label}; actual HEAD is {actual[:12]}."
        )
    if actual != expected:
        return CheckResult(
            f"{label}_commit",
            CheckStatus.WARN,
            f"{label} checkout HEAD ({actual[:12]}) does not match PINNED_REVISIONS.json's "
            f"expected_commit ({expected[:12]}). Results may not match the last recorded "
            f"differential run. Not auto-corrected — update PINNED_REVISIONS.json deliberately "
            f"if this drift is intentional, after re-verifying the battery.",
        )
    return CheckResult(
        f"{label}_commit", CheckStatus.OK, f"{label} HEAD matches pinned commit {actual[:12]}."
    )


def _check_cpp_binary_built() -> CheckResult:
    if _CPP_BINARY.exists() and _CPP_BINARY.is_file():
        return CheckResult("cpp_binary_built", CheckStatus.OK, f"{_CPP_BINARY} exists.")
    return CheckResult(
        "cpp_binary_built",
        CheckStatus.FAIL,
        f"{_CPP_BINARY} not found. Build it from opentrackio-cpp/: "
        f"cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DOPENTRACKIO_BUILD_TOOLS=ON && "
        f"cmake --build build --target dump_sample --config Release",
    )


def _check_lean_toolchain(pinned: Optional[dict]) -> CheckResult:
    lake = shutil.which("lake")
    if lake is None:
        return CheckResult(
            "lean_toolchain", CheckStatus.FAIL, "`lake` not found in PATH; required for --with-lean."
        )
    try:
        result = subprocess.run(["lake", "--version"], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return CheckResult("lean_toolchain", CheckStatus.FAIL, f"`lake --version` failed: {exc}")
    expected_version = None
    if pinned:
        expected_version = pinned.get("toolchain", {}).get("lean", {}).get("expected_version")
    if expected_version and expected_version not in result.stdout:
        return CheckResult(
            "lean_toolchain",
            CheckStatus.WARN,
            f"`lake --version` output does not mention expected Lean version "
            f"{expected_version!r}: {result.stdout.strip()!r}",
        )
    return CheckResult("lean_toolchain", CheckStatus.OK, result.stdout.strip() or "lake is available.")


def _check_lean_project_built() -> CheckResult:
    if _LEAN_BUILD_DIR.is_dir():
        return CheckResult(
            "lean_project_built", CheckStatus.OK, f"{_LEAN_BUILD_DIR} exists (lake build has run)."
        )
    return CheckResult(
        "lean_project_built",
        CheckStatus.WARN,
        f"{_LEAN_BUILD_DIR} not found — run `lake build` from {_REPO_ROOT} first; "
        f"`lake env lean --run` may still work but will be slower / may fail unexpectedly.",
    )


def _check_canonical_fixtures() -> CheckResult:
    missing = [f for f in _CANONICAL_FIXTURES if not (_CANONICAL_FIXTURES_DIR / f).exists()]
    if missing:
        return CheckResult(
            "canonical_fixtures_present",
            CheckStatus.FAIL,
            f"Missing canonical fixtures: {', '.join(missing)}",
        )
    return CheckResult(
        "canonical_fixtures_present", CheckStatus.OK, f"All {len(_CANONICAL_FIXTURES)} canonical fixtures present."
    )


def _check_generated_fixtures() -> CheckResult:
    generated_dir = _CANONICAL_FIXTURES_DIR / "generated"
    count = (
        sum(1 for p in generated_dir.glob("*.json") if p.name != "MANIFEST.json")
        if generated_dir.is_dir()
        else 0
    )
    if count == 0:
        return CheckResult(
            "generated_fixtures_present",
            CheckStatus.FAIL,
            f"{generated_dir} has no fixtures. Run generate_fixtures.py first "
            f"(requires requirements-fixtures.txt).",
        )
    return CheckResult(
        "generated_fixtures_present", CheckStatus.OK, f"{count} generated fixtures present."
    )


def run_preflight(with_lean: bool = False, with_generated: bool = False) -> PreflightReport:
    pinned = _load_pinned_revisions()
    checks: List[CheckResult] = []

    checks.append(_check_python_interpreter(pinned))
    checks.append(_check_importable("cbor2", required=True))
    checks.append(_check_importable("jsonschema", required=True))
    checks.append(_check_importable("hypothesis", required=False))
    checks.append(_check_importable("pytest", required=False))

    if with_generated:
        checks.append(_check_importable("pydantic", required=True))
        checks.append(_check_importable("jsonref", required=True))
        checks.append(_check_importable("ntplib", required=True))

    checks.append(_check_sibling_present("camdkit", _CAMDKIT))
    checks.append(_check_sibling_commit("camdkit", _CAMDKIT, pinned))
    checks.append(_check_sibling_present("opentrackio-cpp", _CPP_FORK))
    checks.append(_check_sibling_commit("opentrackio-cpp", _CPP_FORK, pinned))
    checks.append(_check_cpp_binary_built())

    if with_lean:
        checks.append(_check_lean_toolchain(pinned))
        checks.append(_check_lean_project_built())

    checks.append(_check_canonical_fixtures())
    if with_generated:
        checks.append(_check_generated_fixtures())

    return PreflightReport(checks=checks)


def print_report(report: PreflightReport, stream=sys.stdout) -> None:
    for c in report.checks:
        print(f"[{c.status.value:4s}] {c.name:28s} {c.detail}", file=stream)


def main() -> int:
    parser = argparse.ArgumentParser(description="battery-tester environment preflight")
    parser.add_argument("--with-lean", action="store_true")
    parser.add_argument("--generated", action="store_true")
    args = parser.parse_args()

    report = run_preflight(with_lean=args.with_lean, with_generated=args.generated)
    print_report(report)

    if not report.ok:
        print("\nPREFLIGHT FAILED: one or more required checks failed.", file=sys.stderr)
        return 3
    if report.has_warnings:
        print("\nPreflight passed with warnings.")
    else:
        print("\nPreflight OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
