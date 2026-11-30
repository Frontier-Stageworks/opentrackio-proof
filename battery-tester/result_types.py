"""
battery-tester/result_types.py
Shared outcome vocabulary for adapter execution and field comparison.

Imported by run.py and by both Python-based adapters (python_adapter.py,
lean_adapter.py). The C++ adapter (dump_sample, from the external
opentrackio-cpp repository) cannot import this module — it participates via
the exit-code + stdout-shape convention documented below, which run.py's
run_adapter() translates into the same Outcome vocabulary on the Python side.

This module exists to close one specific defect: before it existed, every
adapter failure mode (missing dependency, missing binary, malformed fixture,
a crash mid-parse, a timeout, invalid output) collapsed to the same bare
`None`, which render() then treated identically to "every field is null" or
"the implementations disagree" — an infrastructure failure was indistinguishable
from a semantic finding. See audit/DIFFERENTIAL_TESTING_HARDENING.md.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Outcome(Enum):
    """Per-adapter-invocation outcome. Exactly one per (adapter, fixture) pair."""

    SUCCESS = "SUCCESS"
    # Adapter process could not even start parsing because a required package
    # or module was missing (ImportError/ModuleNotFoundError at startup).
    DEPENDENCY_UNAVAILABLE = "DEPENDENCY_UNAVAILABLE"
    # Adapter process itself could not be launched or initialized at all
    # (binary not built/not found, toolchain missing).
    ADAPTER_INIT_FAILURE = "ADAPTER_INIT_FAILURE"
    # The fixture file was missing or not valid JSON.
    INVALID_FIXTURE = "INVALID_FIXTURE"
    # Adapter started, had its dependencies and a valid fixture, but crashed
    # while parsing/extracting fields.
    ADAPTER_EXEC_FAILURE = "ADAPTER_EXEC_FAILURE"
    # Subprocess exceeded its timeout.
    TIMEOUT = "TIMEOUT"
    # Adapter exited 0 but stdout was not valid JSON, or valid JSON missing
    # the expected envelope shape.
    MALFORMED_OUTPUT = "MALFORMED_OUTPUT"
    # Adapter was deliberately not invoked for this run (e.g. the Lean
    # adapter when --with-lean was not passed). Not a failure.
    EXPLICITLY_SKIPPED = "EXPLICITLY_SKIPPED"
    # A failure in run.py's own comparison/report-writing logic, not
    # attributable to any one adapter (e.g. the report file could not be
    # written). Reserved for future use; no current code path raises this
    # from within an adapter invocation.
    COMPARISON_INFRA_FAILURE = "COMPARISON_INFRA_FAILURE"


# Outcomes that mean "this adapter produced no usable field data for this
# fixture" — any of these on any contributing adapter makes every field for
# that (adapter, fixture) pair UNCOMPARABLE rather than DIVERGE/MISSING.
NON_SUCCESS_OUTCOMES = frozenset(Outcome) - {Outcome.SUCCESS}


class FieldVerdict(Enum):
    """Per-field comparison verdict across all adapters contributing to a fixture."""

    PASS = "PASS"
    DIVERGE = "DIVERGE"
    # Every contributing adapter reached SUCCESS and explicitly reported this
    # field as JSON null (present=True, value=None).
    MISSING = "MISSING"
    # At least one contributing adapter did not reach SUCCESS (and was not
    # EXPLICITLY_SKIPPED) for this fixture — the field cannot be judged at all.
    UNCOMPARABLE = "UNCOMPARABLE"
    # Reserved: an adapter reached SUCCESS but is known not to implement this
    # field at all. No adapter currently uses this category.
    UNSUPPORTED_FEATURE = "UNSUPPORTED_FEATURE"


@dataclass
class FieldValue:
    """
    A single adapter's reported value for one field, with explicit JSON null
    distinguished from the field key being absent from the adapter's output.
    """

    present: bool
    value: Optional[object] = None


@dataclass
class AdapterResult:
    """Everything run_adapter() produces for one (adapter, fixture) invocation."""

    adapter_name: str
    outcome: Outcome
    fields: dict = field(default_factory=dict)  # field_name -> FieldValue
    exit_code: Optional[int] = None
    duration_s: Optional[float] = None
    stdout_tail: str = ""
    stderr_tail: str = ""
    diagnostic: str = ""

    @property
    def is_success(self) -> bool:
        return self.outcome == Outcome.SUCCESS


# ---------------------------------------------------------------------------
# Adapter-side envelope convention
# ---------------------------------------------------------------------------
# Contract for python_adapter.py and lean_adapter.py:
#
#   - On success: exit 0, stdout is exactly one line of
#       json.dumps({"status": "ok", "fields": {<field>: {"present": bool,
#       "value": <json-value-or-null>}, ...}})
#     "fields" must map every COMPARISON_FIELDS entry explicitly. A field the
#     adapter's parser never populates must still appear with
#     {"present": false, "value": null} rather than being omitted — omission
#     vs. explicit JSON null is exactly the ambiguity this contract removes.
#
#   - On failure: exit 1, stdout is exactly one line of
#       json.dumps({"status": "error", "category": "<Outcome name>",
#       "diagnostic": "<one-line human-readable message>"})
#     category must be one of: DEPENDENCY_UNAVAILABLE, ADAPTER_INIT_FAILURE,
#     INVALID_FIXTURE, ADAPTER_EXEC_FAILURE, MALFORMED_OUTPUT.
#     A single exit code (1) is sufficient for all failure categories because
#     the category is carried in the JSON envelope itself — run.py never needs
#     to infer category from exit code alone for either Python adapter.
#
#   - Exceptions are caught at the top of main() by a blanket try/except that
#     classifies ImportError/ModuleNotFoundError -> DEPENDENCY_UNAVAILABLE,
#     a missing/unparseable fixture file -> INVALID_FIXTURE, and anything else
#     -> ADAPTER_EXEC_FAILURE, then emits the failure envelope and exits 1.
#     Nothing may propagate as a bare uncaught traceback with no envelope on
#     stdout.
#
# cpp-mosys (dump_sample, from the external opentrackio-cpp repository) cannot
# be retrofitted to this envelope without modifying that repository, which is
# out of scope. Its participation is via the unchanged plain exit-code + bare
# JSON contract, with run.py's run_adapter() applying this classification:
#
#   - FileNotFoundError on exec            -> ADAPTER_INIT_FAILURE (binary not built)
#   - TimeoutExpired                       -> TIMEOUT
#   - nonzero exit, stdout not valid JSON  -> ADAPTER_EXEC_FAILURE
#   - exit 0, stdout not valid JSON        -> MALFORMED_OUTPUT
#   - exit 0, valid JSON                   -> SUCCESS, with each field's
#       "present" inferred as `field in parsed_dict` and "value" as
#       `parsed_dict.get(field)`. This is the best classification possible for
#       a black-box external binary; it is a documented, permanent asymmetry
#       versus the two Python adapters' explicit envelope, not an oversight.
