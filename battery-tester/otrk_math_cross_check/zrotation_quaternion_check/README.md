# Z-Rotation Quaternion/Matrix Correspondence — Numeric Cross-Check

Numeric evidence supporting `docs/laps/quaternion-rotation-equivalence/`
(OBJ-003, Slice A), run directly against the real, unmodified
`reference/opentrackio/algebra.h` — not a reimplementation.

## What it checks

`camera_pose/Quaternion.lean`'s `zRotQuat_conjAction_eq` proves, for
*all* real `θ` and *all* vectors `v` (exact reals, machine-checked), that
the z-axis rotation quaternion's conjugation action equals the closed-form
matrix `(cos θ·x − sin θ·y, sin θ·x + cos θ·y, z)`. That proof is about the
mathematical object as defined in this repository — it does not, by
itself, confirm this is the *same* convention `algebra.h` actually
implements (angle units, sign, axis direction). This driver checks that
specific question numerically, at concrete points — it is **differential/
numeric evidence, not a proof**, and does not establish (and makes no
claim to establish) the universally-quantified fact the Lean theorem does.
See `docs/laps/quaternion-rotation-equivalence/statement-audit.md`'s
"Mandatory Compatibility Check" and `semantic-contract.md`.

Six angle/vector cases (positive and negative angles, a right angle, two
nontrivial angles, and two near-straight angles) compare `algebra.h`'s
`rotate(rotation_quaternion(angle_deg, z_axis), v)` against the closed
form the Lean proof establishes, evaluated at the same point. A seventh
case checks sign equivalence (`conjAction_sign_invariant`'s content)
numerically: constructing `-q` directly from `q`'s negated components and
confirming `rotate(q,v) == rotate(-q,v)`.

`algebra.h`'s `rotation_quaternion` takes degrees; the Lean proof and this
driver's "expected" computation both use radians (the conversion is
explicit in `check_zrotation.cpp`).

## Result

All 7 cases `MATCH` to float precision — see `zrotation_expected_output.txt`
for the full recorded run. No discrepancy found; no follow-up action.

## Running

```sh
./run.sh
```

Requires `reference/opentrackio/` to be vendored (see
`../../../reference/README.md`) and a C++11 compiler.
