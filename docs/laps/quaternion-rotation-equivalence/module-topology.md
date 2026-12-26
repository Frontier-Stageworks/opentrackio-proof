# Module Topology — Quaternion ↔ Rotation-Matrix Equivalence

Slug: `quaternion-rotation-equivalence`. Date: 2026-12-23.

```
MODULE TOPOLOGY CHECK:
- Existing relevant files: camera_pose/RigidTransform.lean (ProperRotation3,
  reused not redefined), camera_pose/TransformChain.lean (Group instance
  pattern this objective's UnitQuaternion closure work will mirror)
- Proposed files touched: none existing edited
- Proposed new files: camera_pose/Quaternion.lean (Slices A+B: UnitQuaternion
  type, closure, conjAction, sign-equivalence, single-axis then general-axis
  correspondence+homomorphism); camera_pose/QuaternionInjectivity.lean
  (Slice C, not authorized yet); camera_pose/QuaternionSurjectivity.lean
  (Slice D, not authorized yet, may never be needed per statement-audit.md)
- Public declarations by file: Quaternion.lean — UnitQuaternion, conjAction,
  conjAction_sign_invariant, zRotQuat, correspondence/homomorphism theorems
  (Slice A concrete instances now; Slice B general versions later, same
  file, additive)
- Import DAG: Quaternion.lean imports RigidTransform.lean only (for
  ProperRotation3); no import of TransformChain.lean needed (this objective
  doesn't touch chains); QuaternionInjectivity/Surjectivity.lean (if ever
  built) would import Quaternion.lean
- Compatibility/re-export file needed: no
- Does each new file have a stable semantic responsibility: yes — "the
  quaternion representation and its correspondence to the matrix one,"
  distinct from "chain folding" (TransformChain.lean) and "the matrix
  representation itself" (RigidTransform.lean)
- Is any file merely a slice/session bucket: no — Quaternion.lean holds
  both Slice A and Slice B (same semantic topic, additive), not named
  after either slice
- Is any file becoming a monolith: not yet — if Slice C/D are later
  authorized and prove substantial, their own files are already planned
  separately rather than appended to Quaternion.lean
- Smallest acceptable topology: one file (Quaternion.lean) is sufficient
  for the slice being authorized now (Slice A)
- Rejected alternatives: a single file for the whole objective including
  injectivity/surjectivity (rejected — those are harder, separable proof
  domains that may not even be built; keeping them in separate,
  not-yet-created files means Slice A's file stays small and reviewable
  regardless of whether Slice C/D ever happen)
```

## File policy for the slice being authorized (Slice A)

- Create new file: yes — `camera_pose/Quaternion.lean`.
- Edit existing file: `lakefile.toml` only (new target).
- Forbidden files: `RigidTransform.lean`, `TransformChain.lean`, any of
  the four existing proof projects, `QuaternionInjectivity.lean`/
  `QuaternionSurjectivity.lean` (not yet authorized to exist).
