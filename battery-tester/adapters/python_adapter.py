#!/usr/bin/env python3
"""
adapters/python_adapter.py
Wraps opentrackio_lib.py from camdkit and emits a normalized JSON envelope to
stdout. All values are raw from the JSON fixture (default unit multipliers
are 1.0).

Envelope contract (see ../result_types.py):
  success -> exit 0, stdout: {"status": "ok", "fields": {<field>: {"present":
             bool, "value": ...}, ...}} covering every COMPARISON_FIELDS entry.
  failure -> exit 1, stdout: {"status": "error", "category": "<Outcome name>",
             "diagnostic": "<message>"}
Nothing may propagate as a bare uncaught traceback with no envelope on stdout.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # battery-tester/
from result_types import Outcome  # noqa: E402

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


def _run(fixture_path: Path) -> dict:
    """Parses the fixture and returns the raw field->value dict. May raise."""
    _PARSER_DIR = Path(__file__).resolve().parents[3] / "ris-osvp-metadata-camdkit/src/test/python/parser"
    sys.path.insert(0, str(_PARSER_DIR))
    from opentrackio_lib import OpenTrackIOProtocol, Translation, Rotation

    proto = OpenTrackIOProtocol()
    proto.parse_json(fixture_path.read_text())

    out = {}
    out["protocol.name"] = proto.get_protocol_name()
    out["protocol.version"] = proto.get_protocol_version()
    out["tracker.slate"] = proto.get_slate()
    out["tracker.serialNumber"] = proto.get_tracking_device_serial_number()
    out["timing.timecode"] = proto.get_timecode()

    if proto.validate_dict_elements(proto.pd, ["timing", "sampleTimestamp", "seconds"]):
        out["timing.sampleTimestamp.seconds"] = int(proto.pd["timing"]["sampleTimestamp"]["seconds"])
        out["timing.sampleTimestamp.nanoseconds"] = int(proto.pd["timing"]["sampleTimestamp"]["nanoseconds"])
    else:
        out["timing.sampleTimestamp.seconds"] = None
        out["timing.sampleTimestamp.nanoseconds"] = None

    out["timing.sampleRate"] = proto.get_timecode_framerate()
    out["camera.activeSensorResolution.width"] = proto.get_sensor_dimension_width()
    out["camera.activeSensorResolution.height"] = proto.get_sensor_dimension_height()

    out["transforms.Camera.translation.x"] = proto.get_camera_translation(Translation.X)
    out["transforms.Camera.translation.y"] = proto.get_camera_translation(Translation.Y)
    out["transforms.Camera.translation.z"] = proto.get_camera_translation(Translation.Z)
    out["transforms.Camera.rotation.pan"] = proto.get_camera_rotation(Rotation.PAN)
    out["transforms.Camera.rotation.tilt"] = proto.get_camera_rotation(Rotation.TILT)
    out["transforms.Camera.rotation.roll"] = proto.get_camera_rotation(Rotation.ROLL)

    out["lens.focusDistance"] = proto.get_focus_distance()
    out["lens.pinholeFocalLength"] = proto.get_focal_length()

    return out


def main():
    if len(sys.argv) < 2:
        _emit_error(Outcome.ADAPTER_EXEC_FAILURE, "Usage: python_adapter.py <fixture.json>")
        sys.exit(1)

    fixture_path = Path(sys.argv[1])
    if not fixture_path.exists():
        _emit_error(Outcome.INVALID_FIXTURE, f"Fixture not found: {fixture_path}")
        sys.exit(1)

    try:
        raw_text = fixture_path.read_text()
    except OSError as exc:
        _emit_error(Outcome.INVALID_FIXTURE, f"Could not read fixture: {exc}")
        sys.exit(1)

    try:
        json.loads(raw_text)
    except json.JSONDecodeError as exc:
        # Validated independently of opentrackio_lib.parse_json(), which (as of
        # the camdkit revision pinned in ../PINNED_REVISIONS.json) re-raises a
        # malformed-JSON condition as AttributeError rather than propagating
        # JSONDecodeError cleanly — classifying from that AttributeError alone
        # would be guesswork, so malformed JSON is caught here first instead.
        _emit_error(Outcome.INVALID_FIXTURE, f"Fixture is not valid JSON: {exc}")
        sys.exit(1)

    try:
        raw = _run(fixture_path)
    except (ImportError, ModuleNotFoundError) as exc:
        _emit_error(Outcome.DEPENDENCY_UNAVAILABLE, f"{type(exc).__name__}: {exc}")
        sys.exit(1)
    except (ValueError, KeyError, TypeError) as exc:
        # parse_json / opentrackio_lib raises these on malformed fixture content
        _emit_error(Outcome.INVALID_FIXTURE, f"{type(exc).__name__}: {exc}")
        sys.exit(1)
    except Exception as exc:  # noqa: BLE001 — deliberate catch-all, see module docstring
        _emit_error(Outcome.ADAPTER_EXEC_FAILURE, f"{type(exc).__name__}: {exc}")
        sys.exit(1)

    _emit_ok(raw)


if __name__ == "__main__":
    main()
