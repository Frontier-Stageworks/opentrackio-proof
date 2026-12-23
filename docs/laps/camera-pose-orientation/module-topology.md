# Module Topology — Camera Pose & Spatial Transformation Semantics

Discovery-pass proposal only. No Lean files are created by this document.
This sketches the smallest topology that satisfies the user's architectural
request ("a new `camera_pose/` Lean project... prefer reusable mathematical
definitions... independent of OpenTrackIO-specific data structures, with a
separate integration layer for protocol semantics") and this repository's
existing precedent of separating generic math (`openlensio_semantics/`) from
protocol-specific decoding (`opentrackio_parser/`). It must be re-checked
(and may change) at the first `/laps-start` MODULE TOPOLOGY CHECK once an
objective and a modeling style (AMB-CP-03/04) are actually chosen — this is a
proposal to react to, not a committed layout.

## MODULE TOPOLOGY CHECK (preliminary — to be re-run at `/laps-start`)

```
MODULE TOPOLOGY CHECK:
- Existing relevant files: openlensio_semantics/CoordinateTypes.lean (plain-
  structure precedent), opentrackio_parser/TransformModel.lean (protocol-level
  transform record this work must eventually connect to, not redefine)
- Proposed files touched: none yet (orientation only)
- Proposed new files: see "Proposed Topology" below — all new, under a new
  top-level `camera_pose/` directory plus one new `[[lean_lib]]` target group
  in lakefile.toml, analogous to how `openlensio_semantics/` was added
- Public declarations by file: see table below
- Private/local declarations by file: TBD at /laps-start (depends on AMB-CP-03/04)
- Import DAG: Core (no OpenTrackIO imports) → Integration (imports Core +
  opentrackio_parser's TransformModel) — strictly one-directional, Core must
  never import Integration or opentrackio_parser
- Compatibility/re-export file needed: no (new project, nothing to preserve)
- Does each new file have a stable semantic responsibility: yes, by design —
  see rationale below
- Is any file merely a slice/session bucket: no — deliberately named by
  mathematical content (RigidTransform, RotationMatrix, Quaternion...), not
  by slice number, per the Oversplit Stop guidance
- Is any file becoming a monolith: no — rotation representations, group laws,
  Euler composition, and chain-folding are each separable semantic units
- Smallest acceptable topology: could in principle be 2 files (one Core, one
  Integration) for a small first slice; proposed topology below is sized for
  the full phased plan, not the first slice alone — the first slice (OBJ-001)
  only needs `RigidTransform.lean` (or equivalent) to exist
- Rejected alternatives: a single `CameraPose.lean` monolith (rejected: would
  mix reusable rigid-transform algebra with OpenTrackIO-specific Euler/
  entrance-pupil conventions, violating the user's explicit separation
  request and this repo's own precedent); per-slice files named `Slice01.lean`
  etc. (rejected per Oversplit Stop — slice numbers are not semantic boundaries)
```

## Proposed Topology

### Core layer — `camera_pose/` (new top-level directory, OpenTrackIO-independent)

Reusable rigid-body transformation mathematics. Must not import anything
from `opentrackio_parser/` or reference OpenTrackIO field names, JSON, or
protocol semantics. This is the layer that could, in principle, be extracted
into its own Lean package later (the user's "reusable... independent" request).

| Proposed file | Scope | Depends on |
|---|---|---|
| `RigidTransform.lean` | The affine/rigid-transform type itself (whichever AMB-CP-03/04 resolves to), `compose`, `inverted`, `transform` (point application), and the group-law theorems: associativity of `compose`, `inverted` as two-sided inverse, identity transform as neutral element | Mathlib only |
| `RotationRepresentation.lean` | Rotation-matrix (`SO(3)`-predicate or subtype) and unit-quaternion representations as *separate* definitions, each with their own compose/invert | `RigidTransform.lean` or standalone, depending on whether rotation is factored out of the general affine type |
| `QuaternionRotationEquivalence.lean` | The quaternion↔rotation-matrix correspondence theorem(s) — the user's explicitly named objective, and the largest Mathlib gap identified in the orientation pass | `RotationRepresentation.lean` |
| `EulerComposition.lean` | Pan/tilt/roll as a specific named composition order (`rot_z(ψ)·rot_x(θ)·rot_y(φ)`), proved to land in `SO(3)`/unit-quaternion, and whatever composition-order theorems the manuscript's specific convention needs | `RotationRepresentation.lean` |
| `TransformChain.lean` | Arbitrary-length (`List RigidTransform` or similar) composition/folding, well-definedness, and the generalized `n`-fold group-law consequences | `RigidTransform.lean` |

### Integration layer — `camera_pose/OpenTrackIO/` or a new `camera_pose_otio/` sibling (protocol semantics)

Connects the Core layer to OpenTrackIO-specific conventions: the manuscript's
particular Euler order and sign conventions as *the* convention OpenTrackIO
uses (not just *a* possible one), the `-90°` realignment and entrance-pupil
constants, and eventually a bridge to `opentrackio_parser/TransformModel.lean`'s
already-decoded protocol record.

| Proposed file | Scope | Depends on |
|---|---|---|
| `CameraPoseManuscript.lean` | `M1`/`M1⁻¹` as specifically defined by the manuscript: the fixed `-90°` realignment, entrance-pupil translation, and their composition order relative to the user-supplied transform chain | Core layer |
| `MountingOffset.lean` (only if AMB-CP-06 later finds a genuine protocol-level distinction — otherwise fold into `CameraPoseManuscript.lean` or `TransformChain.lean` and skip this file) | Tracker-to-camera mounting offset, if and only if it turns out to be more than "one more chain entry" | Core layer, `TransformChain.lean` |
| `TransformModelBridge.lean` (later, not first-slice) | Connects `opentrackio_parser/TransformModel.lean`'s decoded record to the Core `RigidTransform`/chain types — the eventual "parsed sample → semantically correct pose" link this repo's `docs/limitations.md` already names as a known cross-cutting gap | Core layer, `opentrackio_parser/TransformModel.lean` |

### Lakefile placement

New `[[lean_lib]]` targets (exact names TBD at `/laps-start`, following this
repo's existing one-target-per-file-group convention), added to
`defaultTargets` in the same change that introduces them — per the existing
`lakefile.toml` header comment's explicit warning about targets silently
excluded from `lake build` if forgotten.

## File-creation rule check (per slice, re-stated at `/laps-start`)

Per LAPS's "create a new Lean file only when at least two of the eight
criteria hold" — for `RigidTransform.lean` specifically: (1) separates
definitions from the eventual Euler/manuscript-specific proof family — yes;
(2) isolates a reusable helper/API layer — yes, this is the explicit design
goal; (4) creates a clean import boundary (Core must never depend on
Integration) — yes. Three of eight criteria satisfied; file creation is
justified once the first slice begins.
