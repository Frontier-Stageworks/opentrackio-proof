#!/usr/bin/env python3
"""
adapters/lean_adapter.py
Lean proof-backed oracle adapter for battery-tester.

Converts a JSON fixture to a Lean JsonValue literal, writes a temporary runner
that imports HarnessAdapter, and executes:

  lake env lean --run <runner>.lean

from the opentrackio-proof project root. Parses TSV output into a normalized
JSON envelope and prints it to stdout (see ../result_types.py for the
envelope contract).

Boundaries:
- Python parses fixture JSON bytes (json.load).
- Lean operates on the JsonValue AST, not raw JSON bytes.
- Lean does not verify byte-level JSON parsing.
- Numeric literal spelling preservation is not guaranteed (json.load may alter it).
- Native lake exe is not used; lake env lean --run is the execution path.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # battery-tester/
from result_types import Outcome  # noqa: E402

_LEAN_ROOT = Path(__file__).resolve().parents[2]   # opentrackio-proof/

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


def _emit_error(category: Outcome, diagnostic: str) -> None:
    print(json.dumps({"status": "error", "category": category.value, "diagnostic": diagnostic}))


def _emit_ok(raw: dict) -> None:
    fields = {}
    for name in COMPARISON_FIELDS:
        if name in raw:
            fields[name] = {"present": True, "value": raw[name]}
        else:
            fields[name] = {"present": False, "value": None}
    print(json.dumps({"status": "ok", "fields": fields}))


# ---------------------------------------------------------------------------
# Python JSON -> Lean JsonValue literal
# ---------------------------------------------------------------------------

def _escape_lean_str(s: str) -> str:
    """Escape a Python string for embedding in a Lean string literal."""
    return (
        s.replace("\\", "\\\\")
         .replace('"', '\\"')
         .replace("\n", "\\n")
         .replace("\r", "\\r")
         .replace("\t", "\\t")
    )


def _py_to_lean(v) -> str:
    """Recursively convert a Python JSON value to a Lean JsonValue literal."""
    if v is None:
        return ".null"
    if isinstance(v, bool):
        return ".bool true" if v else ".bool false"
    if isinstance(v, str):
        return f'.string "{_escape_lean_str(v)}"'
    if isinstance(v, int):
        return f'.number "{v}"'
    if isinstance(v, float):
        return f'.number "{v!r}"'
    if isinstance(v, list):
        items = ", ".join(_py_to_lean(item) for item in v)
        return f".array [{items}]"
    if isinstance(v, dict):
        pairs = ", ".join(
            f'("{_escape_lean_str(k)}", {_py_to_lean(val)})'
            for k, val in v.items()
        )
        return f".object [{pairs}]"
    return ".null"


# ---------------------------------------------------------------------------
# TSV output -> Python dict
# ---------------------------------------------------------------------------

def _parse_tsv(output: str) -> dict:
    """
    Parse HarnessAdapter TSV output (field<TAB>value lines) into a dict.

    Type coercions:
      "null"       -> None
      "num/den"    -> float (rational)
      "<integer>"  -> int
      "<float>"    -> float
      otherwise    -> str
    """
    result = {}
    for line in output.strip().splitlines():
        if "\t" not in line:
            continue
        field, _, value = line.partition("\t")
        field = field.strip()
        value = value.strip()

        if value == "null":
            result[field] = None
        elif "/" in value:
            try:
                num_s, den_s = value.split("/", 1)
                result[field] = int(num_s) / int(den_s)
            except (ValueError, ZeroDivisionError):
                result[field] = value
        else:
            try:
                result[field] = int(value)
            except ValueError:
                try:
                    result[field] = float(value)
                except ValueError:
                    result[field] = value

    return result


def main():
    if len(sys.argv) < 2:
        _emit_error(Outcome.ADAPTER_EXEC_FAILURE, "Usage: lean_adapter.py <fixture.json>")
        sys.exit(1)

    fixture_path = Path(sys.argv[1])
    if not fixture_path.exists():
        _emit_error(Outcome.INVALID_FIXTURE, f"Fixture not found: {fixture_path}")
        sys.exit(1)

    try:
        with open(fixture_path) as fh:
            fixture_data = json.load(fh)
    except (json.JSONDecodeError, OSError) as exc:
        _emit_error(Outcome.INVALID_FIXTURE, f"Failed to load fixture: {exc}")
        sys.exit(1)

    if shutil.which("lake") is None:
        _emit_error(Outcome.ADAPTER_INIT_FAILURE, "`lake` not found in PATH")
        sys.exit(1)

    lean_literal = _py_to_lean(fixture_data)

    runner_src = (
        "import HarnessAdapter\n\n"
        f"def fixture : JsonValue :=\n  {lean_literal}\n\n"
        "def main : IO Unit :=\n"
        "  IO.println (renderComparisonFields fixture)\n"
    )

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            suffix=".lean", mode="w", delete=False
        ) as tmp:
            tmp.write(runner_src)
            tmp_path = Path(tmp.name)

        result = subprocess.run(
            ["lake", "env", "lean", "--run", str(tmp_path)],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=_LEAN_ROOT,
        )
    except FileNotFoundError:
        _emit_error(Outcome.ADAPTER_INIT_FAILURE, "`lake` not found in PATH")
        sys.exit(1)
    except subprocess.TimeoutExpired:
        _emit_error(Outcome.TIMEOUT, "Lean runner timed out after 120s")
        sys.exit(1)
    finally:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except Exception:
                pass

    if result.returncode != 0:
        _emit_error(
            Outcome.ADAPTER_EXEC_FAILURE,
            f"Lean runner failed (exit {result.returncode}): {result.stderr.strip()[-500:]}",
        )
        sys.exit(1)

    try:
        out = _parse_tsv(result.stdout)
    except Exception as exc:  # noqa: BLE001 — deliberate catch-all, TSV parsing is ad hoc
        _emit_error(Outcome.MALFORMED_OUTPUT, f"Could not parse Lean TSV output: {exc}")
        sys.exit(1)

    if not out:
        _emit_error(Outcome.MALFORMED_OUTPUT, "Lean runner produced no parseable TSV fields")
        sys.exit(1)

    _emit_ok(out)


if __name__ == "__main__":
    main()
