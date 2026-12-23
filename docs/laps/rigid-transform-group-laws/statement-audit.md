# Statement Audit — Rigid-Transform Group Laws

Slug: `rigid-transform-group-laws`. Date: 2026-12-22.

## Resolution of AMB-CP-03 (invariant placement) and AMB-CP-04 (Mathlib vs. project-local types)

Both carried forward from `docs/laps/camera-pose-orientation/ambiguity-register.md`
as blocking this slice. Resolved as follows, per the Lean-Way Model Pass
emitted at `/laps-start`:

- **AMB-CP-03 (type-level vs. predicate-level)**: **type-level**, for the
  rotation component. `RigidTransform.rot : Matrix.specialOrthogonalGroup
  (Fin 3) ℝ`. Justification (per the Invariant Placement Rule): encoding in
  the type is practical here because Mathlib already provides the subtype
  and its full group structure — there is no "complex dependent types" cost
  that would normally favor the predicate alternative. The translation
  component (`Fin 3 → ℝ`) has no invariant to encode and is left as a plain
  function type.
- **AMB-CP-04 (Mathlib-native vs. project-local)**: **Mathlib-native**
  (`Matrix.specialOrthogonalGroup (Fin 3) ℝ`), not a project-local
  `RotationMatrix` structure. Justification: `specialOrthogonalGroup` comes
  with a free `Group` instance (`inferInstance` in
  `Mathlib/LinearAlgebra/UnitaryGroup.lean:320`) and `Inv := star =
  transpose` for real matrices — reusing this avoids reproving orthogonal
  closure and the matrix/transpose inverse relationship from scratch, which
  this repo's existing plain-`ℝ`-tuple style (chosen for *polynomial*
  identities in the distortion proofs) would otherwise require. This
  directly follows the user's stated preference, adopted here on the
  strength of concrete Mathlib evidence, not merely because it was
  requested — see `proof-capsule.md`'s Lean-Way Model Pass gate for the
  specific lemma names found.

Both decisions are recorded here per the Invariant Placement Rule's
requirement that undocumented placement decisions are unacceptable.

## New ambiguity surfaced during this pass: AMB-CP-07 (proper rotation vs. coordinate-basis conversion)

Not present in the original camera-pose-orientation register — added here
per the user's explicit instruction to "explicitly distinguish proper
physical rotations from coordinate-basis conversions that may involve
reflections," and propagated back to the parent register below.

**Finding**: Mathlib already names this exact distinction —
`Matrix.orthogonalGroup n R` (O(3), `A·Aᵀ=1`, det = ±1) versus
`Matrix.specialOrthogonalGroup n R` (SO(3), additionally det = 1) — with
`specialOrthogonalGroup ≤ orthogonalGroup` as submonoids. This slice's
`RigidTransform.rot` uses only `specialOrthogonalGroup`, matching the
physical fact that a rigid body's orientation cannot flip handedness
through continuous motion. `orthogonalGroup` is deliberately *not*
introduced as a definition in this slice; it is named here as the reserved
future type for a distinct "coordinate-basis conversion" concept (e.g.
reconciling a differently-handed convention from another tracking system —
relevant to the user's Stagehand/libsurvive interoperability goal, but not
part of this slice's scope). No statement change is needed; this is a
forward-looking scope note, not a defect in the current statement.

## Theorem-statement readability check

Each theorem in `proof-capsule.md`'s formal statement reads, in plain
English, as exactly the source claim it targets (compose matches sequential
application; associativity; two-sided inverse; composed rotation stays
proper). No theorem proves a proxy property, and none carries an
unnecessary or over-strong hypothesis (there are no hypotheses at all,
by design — see Anti-Vacuity Audit in `proof-capsule.md`).

## Comment/formal alignment rule check

`ProperRotation3`'s name promises exactly what `Matrix.specialOrthogonalGroup`
encodes (proper rotation = orthogonal + det 1) — no overclaim.
`RigidTransform`'s name promises a rigid (distance- and orientation-
preserving) transform; its fields (`ProperRotation3` rotation + unconstrained
translation) match this exactly, with no additional unstated invariant.

## Carry-forward status of camera-pose-orientation's other ambiguities

- AMB-CP-01 (quaternion typo, resolved): not touched by this slice (no
  quaternion code yet); remains resolved.
- AMB-CP-02 (pan/tilt/roll physical sign convention): not touched; this
  slice contains no Euler-angle code.
- AMB-CP-05 (entrance-pupil frame of application): not touched; deferred to
  OBJ-006.
- AMB-CP-06 (mounting offset = chain entry): not touched; deferred to
  OBJ-005.
