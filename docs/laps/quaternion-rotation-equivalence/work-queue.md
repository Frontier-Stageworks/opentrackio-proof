# Work Queue — Quaternion ↔ Rotation-Matrix Equivalence (OBJ-003)

Slug: `quaternion-rotation-equivalence`. Date: 2026-12-23.

## Task

- Slug: `quaternion-rotation-equivalence`.
- Source plan: `docs/laps/camera-pose-orientation/objective-register.md`
  OBJ-003, refined by this `/laps-start` pass per the user's explicit
  priorities and the homomorphism-vs-quotient evaluation
  (`statement-audit.md`).
- Lean files likely involved: `camera_pose/Quaternion.lean` (new),
  possibly `camera_pose/QuaternionInjectivity.lean`/
  `QuaternionSurjectivity.lean` (new, later, not yet authorized).
- Task size: **large**.

## Reason for classification

Multiple theorem families (correspondence, homomorphism, sign-equivalence,
injectivity, surjectivity), explicitly staged per the Algorithm Validation
Ladder (single-axis → general-axis → production/differential), with the
hardest families (injectivity, surjectivity) deliberately scoped as
separate, possibly-deferred-indefinitely slices per `statement-audit.md`'s
evaluation. This is exactly LAPS's "roadmap... multi-layer proof strategy"
large-task criterion.

## Global Objective

Establish that the manuscript's quaternion-form rigid transform and the
already-formalized matrix-form (`RigidTransform`) agree on rotations: every
unit quaternion's conjugation action is a genuine proper rotation,
composition is preserved in both directions consistently, and the two
signs of a quaternion represent the identical rotation — sufficient to
trust `algebra.h`'s quaternion-based pose math against the matrix model
already proved correct, without needing the full double-cover isomorphism
machinery unless a concrete future need for it (beyond what's currently
stated) arises.

## Non-Goals

- Injectivity up to sign, surjectivity, and the literal quotient-group
  `MulEquiv` object (named, explicitly deferred — `statement-audit.md`).
- OBJ-004 (Euler composition order) — downstream consumer, separate slice.
- Any change to `RigidTransform.lean`/`TransformChain.lean`.
- Protocol-level quaternion decoding (OpenTrackIO doesn't use quaternions
  in its wire format — `opentrackio_parser/TransformModel.lean`'s `A9`).

## Theorem / Implementation Families

| Family | Purpose | Proof domain | Main risk | Status |
|---|---|---|---|---|
| `UnitQuaternion` closure | `*`/`⁻¹` stay unit-norm | normed-division-ring algebra | low (norm_mul/norm_inv) | pending (Slice A) |
| Sign equivalence (§3) | `ρ(-q)=ρ(q)`, general | quaternion algebra (negation) | low | pending (Slice A) |
| Single-axis correspondence+homomorphism (§1/§2, Stage 1) | z-rotation quaternion matches `rot_z`, composes by angle addition | trig identities | medium (double-angle expansion) | pending (Slice A) |
| General-axis correspondence+homomorphism (§1/§2, Stage 2) | full claim, any unit quaternion/axis | dense trig/algebra, likely `algebra-plan.md` needed | high | deferred (Slice B) |
| Injectivity up to sign (§4) | `ρ(q1)=ρ(q2)→q1=±q2` | case analysis / trace argument | high | deferred (Slice C), not yet authorized |
| Surjectivity + quotient packaging (§5/§6) | every rotation has a quaternion; literal `Quotient`/`MulEquiv` | construction + Mathlib `QuotientGroup` API | high | deferred (Slice D), may not be needed — see statement-audit.md |

## Slices

| Slice | Purpose | Likely files | Definitions expected | Theorems expected | Main ambiguity risk | Status |
|---|---|---|---|---|---|---|
| A | Single-axis (z) correspondence, homomorphism instance, general sign-equivalence, differential cross-check | `camera_pose/Quaternion.lean` | `UnitQuaternion`, `conjAction`, `zRotQuat` | closure (2), `conjAction_sign_invariant`, z-axis correspondence, z-axis composition identity, numeric cross-check witness | double-angle trig expansion size | **complete** |
| B | General-axis correspondence + homomorphism + inversion-preservation | `camera_pose/Quaternion.lean` (same file, additive) | explicit 9-entry quaternion-to-matrix formula | general `conjAction_mem_properRotation`, general `conjAction_hom` | formula convention (active vs. passive, handedness) — must cross-check against Slice A's confirmed single-axis instance as a sanity specialization | pending — not started |
| C | Injectivity up to sign | `camera_pose/QuaternionInjectivity.lean` | none beyond Slice A/B | `ρ(q1)=ρ(q2)→q1=±q2` | genuine new proof content, case-theoretic | pending — not authorized |
| D | Surjectivity + literal quotient isomorphism | `camera_pose/QuaternionSurjectivity.lean` | quaternion-from-matrix inverse construction | existence + `MulEquiv` packaging | whether this is needed at all | pending — not authorized, may be dropped |

## Slice Details

### Slice A (selected)

- Purpose: prove the correspondence/homomorphism/sign-equivalence claims
  concretely for the single-parameter family of z-axis rotations, plus
  the fully general sign-equivalence lemma, plus one numeric cross-check
  against `algebra.h` — the Ladder's Stage 1.
- Likely files: `camera_pose/Quaternion.lean` (new).
- Definitions expected: `UnitQuaternion`, `conjAction`, `zRotQuat (θ : ℝ)`.
- Theorems expected: `unitQuaternion_mul_mem`, `unitQuaternion_inv_mem`
  (or a bundled closure lemma), `conjAction_sign_invariant` (general),
  `zRotQuat_mem` (unit-norm witness), `zRotQuat_conjAction_eq_rotZ`
  (correspondence), `zRotQuat_add` (angle-addition / composition
  instance), plus a cross-check `example`/theorem comparing to a concrete
  `algebra.h` numeric output.
- Forbidden scope: general-axis formula, injectivity, surjectivity,
  quotient construction, any edit to `RigidTransform.lean`/
  `TransformChain.lean`.
- Main ambiguity risk: the double-angle trigonometric expansion inside
  `zRotQuat_conjAction_eq_rotZ` could be larger than expected — budgeted
  for an `algebra-plan.md` if the two-failure/two-rewrite tripwires fire,
  per ordinary Algebra Anti-Spiral discipline, not pre-emptively created.
- Completion condition: all listed theorems compile, no excluded work
  touched, the explicit 2-entry (not yet 9-entry — that's Slice B) formula
  used matches `algebra.h`'s numeric output for at least one concrete
  angle, proof review accepts, artifacts updated.
- Stop condition: discovering that the single-axis case itself needs the
  general 9-entry formula (would indicate Slice A is not actually
  separable from Slice B as planned) — if this happens, emit `CONCEPTUAL
  STOP`, not silently absorb Slice B's scope.

### Slice B (deferred)

Not detailed further per the Efficiency Rule for large tasks — to be
planned at its own `/laps-start` continuation once Slice A completes and
is authorized.

### Slice C (deferred, not authorized)

Not detailed further. Explicitly named so it is not forgotten, not
because it is imminent.

### Slice D (deferred, not authorized, may be dropped)

Not detailed further. Its necessity is itself an open question per
`statement-audit.md` — revisit only if a concrete future need for
surjectivity or the literal quotient object arises.

## Selected First Slice

**Slice A.** Why first: it is the Ladder's mandatory Stage 1, it directly
answers the user's explicit priority list (conjugation/norm preservation,
correspondence, composition, sign equivalence, agreement with `algebra.h`,
witnesses) at the smallest proof-risk scale, and it is the slice whose
outcome (how large the trig expansion actually turns out to be) determines
how Slice B should be planned — exactly the "hardest-risk-first" and
"high-value" classification the Next-Slice Uncertainty Check calls for.

```
Principal unresolved uncertainty: how large/tractable the quaternion-
conjugation-to-rotation-matrix trigonometric expansion actually is in
Lean, and whether the chosen explicit formula matches algebra.h's real
convention.

Expected information gained by this slice: a concrete, kernel-checked
answer to both — either validating the Stage 1→2 escalation plan as-is,
or surfacing a convention mismatch (DIAGNOSTIC STOP territory) before
Slice B's larger, more expensive general-axis attempt.

Classification: high-value.
```

## Next-Slice Contract

The agent may only work on Slice A. It must not plan, discuss, theorem-
search, or implement Slice B/C/D until Slice A compiles, passes proof
review, artifacts are updated, this work queue is updated, and the next
slice is explicitly selected or authorized by the user.

## Slice A — Completion Record (2026-12-23)

Complete. `camera_pose/Quaternion.lean`, 9 theorems + 2 anti-vacuity
examples, kernel-checked, Mathlib-only axioms. Numeric cross-check against
the real `algebra.h` (`battery-tester/otrk_math_cross_check/
zrotation_quaternion_check/`) — 7/7 MATCH. Proof review: accepted
(`proof-review.md`). Per the user's explicit instruction, the agent stops
here for review; Slice B is **not** authorized and must not be started,
planned in tactic-level detail, or have any Lean code written for it until
the user explicitly authorizes it.
