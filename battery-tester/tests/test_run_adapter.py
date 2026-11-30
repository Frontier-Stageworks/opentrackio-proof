"""
tests/test_run_adapter.py
Regression tests for run.run_adapter()'s outcome classification and
report_schema's comparison/NaN-Inf logic. Mocks subprocess.run directly
(mirrors scripts/test_generate_inventory.py's house style) — no real
adapter subprocesses are spawned here; see test_integration_real_adapters.py
for the one real-integration test.
"""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # battery-tester/

from result_types import Outcome, FieldVerdict, AdapterResult, FieldValue
from report_schema import compare_field_values, _values_agree
from run import run_adapter, compare_values, _ADAPTERS_BASE, _LEAN_ADAPTER


def _completed(stdout="", stderr="", returncode=0):
    return subprocess.CompletedProcess(args=["x"], returncode=returncode, stdout=stdout, stderr=stderr)


_ENVELOPE_ADAPTER = _ADAPTERS_BASE[0]  # python, envelope=True
_LEGACY_ADAPTER = _ADAPTERS_BASE[1]    # cpp-mosys, envelope=False


# ── Envelope-adapter (python/lean) classification ────────────────────────────

def test_success_envelope_parsed():
    payload = {"status": "ok", "fields": {"protocol.name": {"present": True, "value": "OpenTrackIO"}}}
    with patch("run.subprocess.run", return_value=_completed(stdout=json.dumps(payload))):
        result = run_adapter(_ENVELOPE_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.SUCCESS
    assert result.fields["protocol.name"].present is True
    assert result.fields["protocol.name"].value == "OpenTrackIO"


def test_dependency_unavailable_envelope():
    payload = {"status": "error", "category": "DEPENDENCY_UNAVAILABLE", "diagnostic": "no cbor2"}
    with patch("run.subprocess.run", return_value=_completed(stdout=json.dumps(payload), returncode=1)):
        result = run_adapter(_ENVELOPE_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.DEPENDENCY_UNAVAILABLE
    assert result.diagnostic == "no cbor2"


def test_invalid_fixture_envelope():
    payload = {"status": "error", "category": "INVALID_FIXTURE", "diagnostic": "bad json"}
    with patch("run.subprocess.run", return_value=_completed(stdout=json.dumps(payload), returncode=1)):
        result = run_adapter(_ENVELOPE_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.INVALID_FIXTURE


def test_adapter_exec_failure_envelope():
    payload = {"status": "error", "category": "ADAPTER_EXEC_FAILURE", "diagnostic": "boom"}
    with patch("run.subprocess.run", return_value=_completed(stdout=json.dumps(payload), returncode=1)):
        result = run_adapter(_ENVELOPE_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.ADAPTER_EXEC_FAILURE


def test_malformed_output_not_json():
    with patch("run.subprocess.run", return_value=_completed(stdout="not json at all")):
        result = run_adapter(_ENVELOPE_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.MALFORMED_OUTPUT


def test_malformed_output_missing_envelope_keys():
    with patch("run.subprocess.run", return_value=_completed(stdout=json.dumps({"unexpected": 1}))):
        result = run_adapter(_ENVELOPE_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.MALFORMED_OUTPUT


def test_unknown_category_in_envelope_is_malformed_output():
    payload = {"status": "error", "category": "NOT_A_REAL_CATEGORY", "diagnostic": "x"}
    with patch("run.subprocess.run", return_value=_completed(stdout=json.dumps(payload), returncode=1)):
        result = run_adapter(_ENVELOPE_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.MALFORMED_OUTPUT


# ── Process-level failures (apply to both adapter kinds) ─────────────────────

def test_adapter_init_failure_binary_missing():
    with patch("run.subprocess.run", side_effect=FileNotFoundError("no such file")):
        result = run_adapter(_LEGACY_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.ADAPTER_INIT_FAILURE


def test_timeout_classified():
    with patch(
        "run.subprocess.run",
        side_effect=subprocess.TimeoutExpired(cmd="x", timeout=30),
    ):
        result = run_adapter(_ENVELOPE_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.TIMEOUT


# ── Legacy (non-envelope, cpp-mosys-style) adapter classification ────────────

def test_cpp_adapter_legacy_success_shape_still_works():
    bare_dict = {"protocol.name": "OpenTrackIO", "lens.pinholeFocalLength": 24.305}
    with patch("run.subprocess.run", return_value=_completed(stdout=json.dumps(bare_dict))):
        result = run_adapter(_LEGACY_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.SUCCESS
    assert result.fields["protocol.name"].present is True
    assert result.fields["protocol.name"].value == "OpenTrackIO"
    # A field cpp never populates in this bare dict is "present=False", not an error.
    assert result.fields["tracker.slate"].present is False


def test_legacy_adapter_nonzero_exit_invalid_stdout_is_exec_failure():
    with patch("run.subprocess.run", return_value=_completed(stdout="garbage", returncode=1)):
        result = run_adapter(_LEGACY_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.ADAPTER_EXEC_FAILURE


def test_legacy_adapter_exit_zero_invalid_json_is_malformed_output():
    with patch("run.subprocess.run", return_value=_completed(stdout="garbage", returncode=0)):
        result = run_adapter(_LEGACY_ADAPTER, Path("fixture.json"))
    assert result.outcome == Outcome.MALFORMED_OUTPUT


# ── Field-comparison verdicts: the core fix for adapter-failure conflation ───

def test_present_false_distinguished_from_explicit_null():
    a = AdapterResult("a", Outcome.SUCCESS, fields={"f": FieldValue(present=False, value=None)})
    b = AdapterResult("b", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=None)})
    fc = compare_field_values("f", {"a": a, "b": b}, 1e-9)
    # Still folds to DIVERGE today (no pass/fail rule needs the distinction
    # yet), but the raw present flags must be preserved in the output.
    assert fc.verdict == FieldVerdict.DIVERGE.value
    assert fc.values["a"]["present"] is False
    assert fc.values["b"]["present"] is True


def test_both_explicit_null_is_missing():
    a = AdapterResult("a", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=None)})
    b = AdapterResult("b", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=None)})
    fc = compare_field_values("f", {"a": a, "b": b}, 1e-9)
    assert fc.verdict == FieldVerdict.MISSING.value


def test_one_adapter_failed_is_uncomparable_not_diverge_or_missing():
    """The central fix: an adapter that failed to run must never be reported
    the same way as a field both adapters agree is absent."""
    a = AdapterResult("a", Outcome.DEPENDENCY_UNAVAILABLE, fields={})
    b = AdapterResult("b", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=42)})
    fc = compare_field_values("f", {"a": a, "b": b}, 1e-9)
    assert fc.verdict == FieldVerdict.UNCOMPARABLE.value


def test_both_adapters_failed_is_uncomparable():
    a = AdapterResult("a", Outcome.ADAPTER_INIT_FAILURE, fields={})
    b = AdapterResult("b", Outcome.TIMEOUT, fields={})
    fc = compare_field_values("f", {"a": a, "b": b}, 1e-9)
    assert fc.verdict == FieldVerdict.UNCOMPARABLE.value


def test_explicitly_skipped_adapter_excluded_from_comparison():
    """Lean, when --with-lean is absent, must not drag every field to
    UNCOMPARABLE merely because it was never invoked."""
    a = AdapterResult("a", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=42)})
    b = AdapterResult("b", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=42)})
    skipped = AdapterResult("lean", Outcome.EXPLICITLY_SKIPPED, fields={})
    fc = compare_field_values("f", {"a": a, "b": b, "lean": skipped}, 1e-9)
    assert fc.verdict == FieldVerdict.PASS.value
    assert "lean" not in fc.values


def test_agreeing_values_pass():
    a = AdapterResult("a", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=42)})
    b = AdapterResult("b", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=42)})
    fc = compare_field_values("f", {"a": a, "b": b}, 1e-9)
    assert fc.verdict == FieldVerdict.PASS.value


def test_disagreeing_values_diverge():
    a = AdapterResult("a", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=42)})
    b = AdapterResult("b", Outcome.SUCCESS, fields={"f": FieldValue(present=True, value=43)})
    fc = compare_field_values("f", {"a": a, "b": b}, 1e-9)
    assert fc.verdict == FieldVerdict.DIVERGE.value


# ── NaN / Inf handling (task item 4) ──────────────────────────────────────────

def test_nan_compares_equal_to_nan():
    assert compare_values(float("nan"), float("nan")) is True


def test_nan_compares_unequal_to_finite():
    assert compare_values(float("nan"), 1.0) is False


def test_inf_compares_equal_to_same_sign_inf():
    assert compare_values(float("inf"), float("inf")) is True
    assert compare_values(float("-inf"), float("-inf")) is True


def test_inf_compares_unequal_to_opposite_sign_inf():
    assert compare_values(float("inf"), float("-inf")) is False


def test_inf_compares_unequal_to_finite():
    assert compare_values(float("inf"), 1e300) is False


# ── Real integration test (not mocked) ───────────────────────────────────────

@pytest.mark.slow
def test_real_three_adapters_against_complete_static_example():
    """The positive 'a normal, valid run passes cleanly' case: actually
    invokes all three real adapters (requires the C++ binary built and
    `lake build` already run — see preflight.py) against the canonical
    complete_static_example fixture and asserts a clean exit code.

    Mirrors scripts/test_generate_inventory.py::test_real_repository_state_passes.
    """
    here = Path(__file__).resolve().parents[1]  # battery-tester/
    result = subprocess.run(
        [sys.executable, str(here / "run.py"), "--fixture", "complete_static_example", "--with-lean"],
        capture_output=True,
        text=True,
        cwd=here,
        timeout=180,
    )
    assert result.returncode == 0, (
        f"Expected a clean exit (0) for the canonical fixture against real "
        f"adapters; got {result.returncode}.\nstdout: {result.stdout}\nstderr: {result.stderr}"
    )
