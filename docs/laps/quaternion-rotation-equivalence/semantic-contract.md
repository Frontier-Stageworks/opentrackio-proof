# Semantic Contract — Quaternion ↔ Rotation-Matrix Equivalence

Slug: `quaternion-rotation-equivalence`. Date: 2026-12-23.

## Semantic Signatures

### `UnitQuaternion` (`{q : Quaternion ℝ // ‖q‖ = 1}`)

- Semantic role: the double-cover representation of a proper rotation of
  ℝ³ — **not itself a rotation**; a rotation together with an arbitrary,
  physically-meaningless sign choice.
- Mapping direction: n/a (an algebraic object, not a mapping).
- Exact vs. approximate: exact.
- Source / provenance: `doc/OpenTrackIO_Mathematics.tex:227-234`.
- Normative convention: `Re(q)=cos(α/2)`, `Im(q)=sin(α/2)·a` — the
  code-correct convention (`algebra.h:444-449`), **not** the manuscript's
  literal L230-232 text (documented typo, AMB-CP-01, carried forward).

### `ρ : UnitQuaternion → Matrix (Fin 3) (Fin 3) ℝ` (conjugation action)

- Semantic role: maps a unit quaternion to the 3×3 rotation matrix of its
  conjugation action `v ↦ Im(q·ṽ·q̄)`.
- Domain: `UnitQuaternion`. Codomain (claimed, to be proved not assumed):
  `ProperRotation3` (OBJ-001's SO(3) subtype) — stated as the
  correspondence theorem's conclusion, not baked into `ρ`'s own type
  signature at first (so the "lands in SO(3)" claim remains a checkable
  theorem, not a vacuous type-level given).
- Mapping direction: forward only (quaternion → matrix). The inverse
  direction (matrix → quaternion, needed for surjectivity) is explicitly
  **not** part of this slice's scope (statement-audit.md).
- Exact vs. approximate: exact.
- Function vs. inverse vs. approximate inverse: `ρ` itself; not claimed
  injective (double cover — `ρ(q) = ρ(-q)`), not claimed surjective in
  this slice.
- Source / provenance: manuscript's quaternion-form affine map, restricted
  to the rotation part (`Ã(q,t)`'s linear part, L234).
- Normative vs. inferred: the *formula* is normative (direct transcription
  of standard conjugation-action-as-rotation, the same construction
  `algebra.h`'s `rotate()` implements); the specific 9-entry closed-form
  matrix expression in terms of `q`'s four components is **not** stated
  explicitly in the manuscript or in `algebra.h` (which computes it via
  quaternion multiplication at runtime, not a precomputed matrix formula)
  — this slice must derive/state that explicit formula itself, sourced
  from standard quaternion-rotation literature, and cross-check it
  numerically against `algebra.h`'s actual `rotate()` output before
  trusting it (Mandatory Compatibility Check below).

## Mandatory Compatibility Check

Before equating `ρ`'s conjugation-action output with any closed-form 3×3
matrix formula, that formula must be checked against `algebra.h`'s actual
`rotate()`/`rotation_quaternion()` output on at least one concrete,
non-trivial numeric example (e.g. the single-axis Stage-1 case's own
witness) — not trusted from a textbook in isolation, per Semantic Contract
Discipline's explicit warning against assuming an external convention
matches the source's own. This check is a required part of the first
slice's completion condition (`first-slice-contract.md`), not optional
polish.

## Composition-order compatibility (checked at Stop 1, see statement-audit.md)

`ρ`'s target homomorphism direction (`ρ(q2*q1) = ρ(q2)*ρ(q1)`) was checked
against the manuscript's own quaternion composition formula
(`Ã(q2,t2)∘Ã(q1,t1) = Ã(q2·q1,...)`) before this capsule was frozen —
confirmed matching OBJ-001/005's existing `Mul`/`compose` convention, no
order-flip. See `statement-audit.md` for the full comparison.
