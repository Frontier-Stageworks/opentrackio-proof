# Semantic Contract — Rigid-Transform Group Laws

Slug: `rigid-transform-group-laws`. Date: 2026-12-22.

## Semantic Signatures

### `ProperRotation3` (`Matrix.specialOrthogonalGroup (Fin 3) ℝ`)

- Semantic role: a proper (orientation-preserving) rotation of 3D space —
  the rotation component of a rigid-body pose.
- Domain / codomain: ℝ³ → ℝ³ (via `mulVec`).
- Coordinate space / frame: **frame-agnostic by design**. This type does not
  name "world," "camera," or any specific frame — it is the mathematical
  object, reusable across any two frames related by a proper rotation. Frame
  assignment happens only at the integration layer (future
  `camera_pose/CameraPoseManuscript.lean`, per
  `docs/laps/camera-pose-orientation/module-topology.md`), never here.
- Units / dimensions: dimensionless (rotation has no physical units).
- Mapping direction: n/a at this layer — direction (world→camera vs.
  camera→world) is assigned by which `RigidTransform` value a caller
  constructs, not by the type itself.
- Exact vs. approximate: exact (`ℝ`, not `Float`).
- Function vs. inverse: `compose`/`inverted` are both defined generically;
  neither is privileged as "the forward one" at this layer.
- Source / provenance: `doc/OpenTrackIO_Mathematics.tex:100-226` (rotation
  matrix `R ∈ SO(3)`, stated directly, L104); cross-checked structurally
  against `algebra.h`'s `pose::transform`/`compose`/`inverted` (which
  implement the same group operations via quaternions, not yet connected
  here — that connection is OBJ-003).
- Normative vs. inferred convention: normative — `SO(3)` membership (proper
  rotation) is exactly what the manuscript's text states for `R` (L104:
  "`R ∈ SO(3)`"), not an inferred strengthening.

### `RigidTransform` (`{rot : ProperRotation3, trans : Fin 3 → ℝ}`)

- Semantic role: a rigid-body affine transform, `A(R,t): v ↦ R·v + t`.
- Domain / codomain: ℝ³ → ℝ³ (via `apply`).
- Coordinate space / frame: frame-agnostic (see above).
- Units / dimensions: `trans` carries whatever physical length unit the
  caller intends (the manuscript uses meters for world/camera positions,
  L74) — not encoded in the type; a unit-tagging layer, if ever needed, is
  explicitly deferred (consistent with this repo's existing float/exact-ℝ
  boundary conventions elsewhere).
- Mapping direction: n/a at this layer, same reasoning as `ProperRotation3`.
- Exact vs. approximate: exact.
- Function vs. inverse: `inverted` is the manuscript's own stated two-sided
  inverse operation (L121), proved as such by this slice's theorems — not
  an approximation.
- Source / provenance: `doc/OpenTrackIO_Mathematics.tex:100-133, 121`.
- Normative vs. inferred: normative, direct transcription of the stated
  composition/inversion formulas.

## Mandatory Compatibility Check

This slice introduces no cross-API or cross-representation equating —
`RigidTransform` is defined and used entirely within this one file, against
one representation (matrices), with no quaternion, OpenTrackIO-protocol, or
external-library value substituted into it. The compatibility check that
*would* matter — equating `RigidTransform`'s rotation action with
`algebra.h`'s quaternion-based `rotate()` — is explicitly deferred to OBJ-003
and is not performed here. No `DIAGNOSTIC STOP` trigger is present in this
slice's scope.
