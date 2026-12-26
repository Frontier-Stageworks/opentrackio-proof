# Proof Capsule — Quaternion ↔ Rotation-Matrix Equivalence (OBJ-003)

Slug: `quaternion-rotation-equivalence`. Parent: `camera-pose-orientation`
(OBJ-003). Date: 2026-12-23. Builds on `rigid-transform-group-laws`
(`6dc0a70`) and `transform-chain-composition` (`cee841f`) without
modifying either.

**This is a large task** (multiple theorem families, staged per the
Algorithm Validation Ladder — see `work-queue.md`). This capsule freezes
the *overall* objective's intent and scope boundary; `first-slice-
contract.md` freezes the one slice authorized for implementation.

## Source Claim (plain English, full objective)

The manuscript's quaternion form of a rigid transform
(`Ã(q,t): v ↦ Im(q·ṽ·q̄)+t`, L227-234) and its matrix form
(`A(R,t): v ↦ R·v+t`, already formalized in OBJ-001) represent the *same*
family of rigid transforms, with the rotation parts related by: every unit
quaternion's conjugation action is some proper rotation matrix (§1); this
correspondence is a homomorphism matching composition on both sides (§2);
quaternions double-cover rotations, so `q` and `-q` give the identical
rotation (§3). Per `statement-audit.md`'s evaluation, a rotation-preserving
*homomorphism* (§1-§3) — not the literal quotient-group isomorphism, and
not surjectivity — suffices for this repository's stated interoperability
goals and is the target for the active work in this capsule; injectivity-
up-to-sign, surjectivity, and the literal `Quotient`/`MulEquiv` packaging
are named but explicitly deferred (see `work-queue.md`).

## Scope Boundary (binding for this capsule)

**In scope** (across the slices in `work-queue.md`):
- §1 Correspondence: unit-quaternion conjugation action lands in
  `ProperRotation3`.
- §2 Homomorphism: composition preservation, and (as a free corollary)
  inversion preservation.
- §3 Sign equivalence: `ρ(-q) = ρ(q)`.
- Numeric/differential cross-check against `algebra.h`.
- Nontrivial witnesses and mutation tests (wrong-sign-convention,
  wrong-composition-order, wrong-axis variants).

**Explicitly out of scope for this capsule** (named, not silently
dropped — see `statement-audit.md` for the justification):
- Injectivity up to sign (`ρ(q1)=ρ(q2) → q1=±q2`).
- Surjectivity (every rotation has a quaternion preimage).
- The literal `UnitQuaternion / {±1} ≅ SO(3)` `Quotient`/`MulEquiv` object.
- OBJ-004 (Euler pan/tilt/roll composition order) — a downstream consumer
  of this objective, not part of it.

## Formal Statement (target shape, full objective — slice-specific detail in first-slice-contract.md)

```lean
abbrev UnitQuaternion := {q : Quaternion ℝ // ‖q‖ = 1}

def conjAction (q : UnitQuaternion) (v : Fin 3 → ℝ) : Fin 3 → ℝ := ...
  -- Im(q · ṽ · q̄), the manuscript's L234 formula

theorem conjAction_sign_invariant (q : UnitQuaternion) (v : Fin 3 → ℝ) :
    conjAction (-q) v = conjAction q v   -- §3, general, Slice A

-- §1/§2, staged per the Ladder:
theorem conjAction_mem_properRotation (q : UnitQuaternion) :
    ∃ R : ProperRotation3, ∀ v, conjAction q v = (R : Matrix (Fin 3) (Fin 3) ℝ).mulVec v
  -- general-axis form targeted at Stage 2; Slice A proves the single-axis instance concretely

theorem conjAction_hom (q1 q2 : UnitQuaternion) :
    conjAction (q1 * q2 : UnitQuaternion) = conjAction q1 ∘ conjAction q2
  -- general form targeted at Stage 2; Slice A proves the single-axis (z-rotation) instance
```

## Objects and Parameters

- `UnitQuaternion := {q : Quaternion ℝ // ‖q‖ = 1}` — Mathlib-native
  quaternion ring, type-level unit-norm invariant.
- `ProperRotation3` — reused from `RigidTransform.lean` (not redefined).
- No new structure beyond `UnitQuaternion`.

## Hypotheses

None beyond typing for §1/§2/§3's main statements (type-carried validity,
continuing the established pattern).

## Load-Bearing Definitions

| Definition | Source | Intended meaning | Invariants |
|---|---|---|---|
| `UnitQuaternion` | new, Mathlib-backed | double-cover representation of a rotation | `‖q‖=1`, type-carried |
| `conjAction` | new | the manuscript's L234 conjugation formula | none — a plain function |

## Allowed Changes (whole objective)

- New file(s) under `camera_pose/` for quaternion definitions and theorems
  (exact file plan in `module-topology.md` below).
- Citing Mathlib's `Quaternion ℝ` ring/norm API directly.
- New `lakefile.toml` target(s), added to `defaultTargets`.

## Forbidden Changes

- Editing `camera_pose/RigidTransform.lean` or `camera_pose/
  TransformChain.lean` (both reviewed milestones) or any of the four
  existing proof projects.
- Beginning OBJ-004/006/007 work.
- Attempting §4 (injectivity)/§5 (surjectivity)/§6 (quotient) without a
  new, explicitly authorized slice.
- `sorry`, `admit`, unauthorized `axiom`, `unsafe`, `partial`.

## Anti-Vacuity Audit (whole objective; re-stated per slice in each slice's own ledger)

1. Concrete witnesses required throughout: at minimum, one nonzero-angle
   single-axis quaternion (Slice A) and, eventually, one genuinely
   off-axis quaternion (Slice B) — never the identity alone.
2. No hypothesis implies `False` (none present).
3. No conclusion trivially `True`: every target is a specific equality
   between distinct computed values (the correspondence formula, the
   composition identity, the sign-invariance identity).
4. Not applicable: no positivity/nonzero side conditions beyond the
   existing `‖q‖=1` type invariant.

## Task Size

**Large.** See `work-queue.md` for the full decomposition and
`first-slice-contract.md` for the one authorized slice.
