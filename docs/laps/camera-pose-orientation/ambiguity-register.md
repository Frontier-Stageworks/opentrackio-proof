# Ambiguity Register — Camera Pose & Spatial Transformation Semantics

Discovery pass date: 2026-12-22. Produced during `/laps-orient`, before any
objective is authorized or any theorem statement is frozen. This register
exists ahead of a Stop-1 proof capsule because the orientation pass itself
surfaced several semantic-interface-risk items (Semantic Contract Discipline
applies: coordinate frames, forward/inverse mappings, exact-vs-approximate
quaternion representations). Whichever objective is authorized next must
carry these forward into its own `statement-audit.md`/`proof-capsule.md`
rather than re-discovering them.

---

## AMB-CP-01: Quaternion `Re/Im` convention — carried forward, already resolved

**Status: resolved (carried forward from prior investigation, not reopened)**

`doc/OpenTrackIO_Mathematics.tex:230-232` states a rotation-by-`α`-around-
unit-axis-`a` quaternion has `Re(q) = sin(α/2)`, `Im(q) = cos(α/2)·a` — the
reverse of the standard convention. `algebra.h:444-449`'s `rotation_quaternion`
uses the standard convention (`Re = cos(α/2)`, `Im = sin(α/2)·a`).

**Disposition** (from `docs/otrk-math-remaining-findings.md` §1, confirmed
numerically on four independent checks — right-hand rule, norm preservation,
composition homomorphism, and literal-manuscript-convention-produces-wrong-angle):
documentation-only typo. The code is correct, standard, and self-consistent.

**Carry-forward instruction**: any Lean definition of `rotation_quaternion`
(or equivalent) must use the **standard, code-correct convention**
(`Re = cos(α/2)`, `Im = sin(α/2)·a`), not the manuscript's literal L230-232
text. Cite this entry and the prior investigation doc in the definition's
doc-comment, the same way `PrincipalPointIdentity.lean` cites its own
investigation. This is not an open blocker — no `STATEMENT CHANGE STOP` or
`DIAGNOSTIC STOP` is warranted here; it is simply a modeling-source note to
prevent re-deriving or second-guessing the convention from the manuscript
text alone.

---

## AMB-CP-02: Pan/tilt/roll sign conventions — stated once, not independently corroborated

**Status: open (deferred — informational, not blocking the mathematical objective)**

The manuscript states, in prose only (tex:78-96): positive pan = left,
positive tilt = up/toward sky, positive roll = clockwise as seen by the
operator. No independent source in this repository corroborates these signs
(they are not cross-checked against OpenTrackIO's own protocol spec text, nor
against `libsurvive`/Stagehand conventions). The user's broader interest in
`libsurvive`/Stagehand camera-position solving makes this worth flagging,
but per the user's own scoping ("mathematical pose transformation correctness"
vs. "physical pose estimation... outside the initial scope"), resolving the
sign convention's *physical* correctness against an external tracking system
is explicitly out of scope for this research arc. What *is* in scope: proving
that the Lean model's composition faithfully reproduces whatever signs the
manuscript/code state, consistently, for arbitrary inputs — a question about
internal consistency, not physical correctness.

**Disposition**: not blocking. Record the convention as asserted-by-source
(`source-faithful`, per Semantic Reopening's classification) in whichever
theorem states it; do not attempt to independently verify the physical sign
convention against libsurvive as part of this objective.

---

## AMB-CP-03: Type-level vs. predicate-level invariant placement for `SO(3)`/unit quaternions

**Status: resolved at `/laps-start` for the rotation-matrix representation — see `docs/laps/rigid-transform-group-laws/statement-audit.md`**

Resolved: type-level, via Mathlib's `Matrix.specialOrthogonalGroup (Fin 3) ℝ`.
Not yet resolved for the quaternion representation (deferred to OBJ-003).

Original entry preserved below for context.

Per the LAPS Invariant Placement Rule, this must be decided and justified
before modeling begins, not discovered mid-proof. Two live options:

- **Type-level**: `RotationMatrix` as a subtype of `Matrix (Fin 3) (Fin 3) ℝ`
  carrying `IsOrthogonal ∧ det = 1` as a field/proof obligation at
  construction; `UnitQuaternion` as a subtype of `Quaternion ℝ` (or a
  project-local `ℝ⁴`) carrying `normSq = 1`. Pro: illegal (non-rotation)
  values become unrepresentable, matching this repo's general invariant
  preference. Con: every operation (`compose`, `inverted`, Euler-angle
  construction) must then carry a proof obligation that the result stays in
  the subtype — non-trivial for quaternion products (closure under
  multiplication is easy; closure under the *specific* `rotation_quaternion`
  construction needs `cos²+sin²=1`, straightforward but must be threaded
  through every constructor).
- **Predicate-level**: plain structures (`Vec3`, `Pose{r : Quaternion ℝ, t :
  Vec3}` or `{R : Matrix (Fin 3) (Fin 3) ℝ, t : Vec3}`) with a separate
  `IsUnitQuaternion q` / `IsRotationMatrix R` predicate supplied as a
  hypothesis where needed — mirrors this repo's existing, explicitly-justified
  `AMB-OL-004` precedent (`SensorPoint` as a plain structure, invariants
  deferred). Pro: consistent with established repo style, faster to state
  group-law theorems without subtype coercion noise. Con: nothing stops
  constructing a `Pose` with a non-unit `r` and silently getting physically
  meaningless results from `transform`/`compose`.

**Not decided in this orientation pass** — this is exactly the kind of model
design decision the Human Project Manager Rule reserves for explicit
authorization, and the Invariant Placement Rule requires it be recorded with
justification in `statement-audit.md` or `proof-review.md` once chosen, not
silently defaulted. Flagged here so the first `/laps-start` opens with this
question already surfaced rather than re-discovering it.

---

## AMB-CP-04: Reuse Mathlib's `Quaternion`/`Matrix` types vs. project-local plain structures

**Status: resolved for the matrix/rotation representation at `/laps-start` (`rigid-transform-group-laws`) — Mathlib-native (`Matrix.specialOrthogonalGroup`), with concrete lemma-name evidence (free `Group` instance, `Inv = star = transpose`) rather than a style default. Still open for the quaternion representation, deferred to OBJ-003.**

Original entry preserved below for context.

See `project-orientation.md`'s "Mathlib Infrastructure Assessment" for the
full comparison. Summary: Mathlib's `QuaternionAlgebra`/`Matrix` give ring and
group structure for free but depart from this repo's established plain-`ℝ`-
tuple style (chosen for the *polynomial-identity* distortion proofs, a
different proof-technique regime than the group-theoretic pose domain). No
Mathlib theorem connects quaternion conjugation action to `SO(3)` membership
or proves it is a (double-cover) group homomorphism — that correspondence, if
pursued, is substantially new project-local work either way, so the choice
mainly affects how much *ring/group boilerplate* is free vs. reproved, not
whether the headline correspondence theorem itself is available off-the-shelf.

**Not decided in this orientation pass.** The Lean-Way Model Pass block
(SKILL.md) must be run explicitly at the start of the first `/laps-start`
session that touches rigid-transform definitions, with both options on the
table rather than silently defaulting to either.

---

## AMB-CP-05: "Entrance pupil" translation sign and point-of-application — single worked direction only

**Status: open — low risk, resolvable by inspection before proof work, not requiring external input**

The manuscript (tex:170-177) and code (`main.cpp:456-459`) both translate by
`(0,0,d)` along the *camera*-frame optical axis as part of building
`M1⁻¹ : C→W` (i.e., applied in body/camera coordinates before the body-to-world
rotation), with `d > 0` meaning the entrance pupil is *in front of* the
flange. This is unambiguous as stated and cross-checked (code and manuscript
agree). Flagged only because any Lean theorem about `M1`/`M1⁻¹` must get the
application point right — translating by `d` in *world* frame instead of
*camera* frame would be a classic frame-confusion bug of exactly the kind
Semantic Contract Discipline exists to catch, and the two are easy to
conflate when `d`'s value is small relative to position-vector `t`. No
external evidence or author contact is needed to resolve this — it is a
"read the composition order carefully" risk, not an open empirical question;
listed so the first proof capsule's semantic-contract section states the
application frame explicitly rather than assuming it.

---

## AMB-CP-06: "Tracker-to-camera mounting offset" — not yet a named concept in either source

**Status: open — terminology/scope clarification, not a source discrepancy**

The user's objective list names "tracker-to-camera mounting offsets" as a
target. Neither the manuscript nor `algebra.h`/`main.cpp` names this concept
separately from the general transform-chain composition: a mounting offset
would be modeled as just another `pose` prepended to (or composed into) the
chain before the user-rotation transforms, with no special-cased math. This
is not a discrepancy to resolve against any source — it is a scope note that
"mounting offset" is not a distinct mathematical object requiring its own
theorem family; it is an instance of the general arbitrary-length-chain
composition objective (OBJ-005 in the objective register), and should not be
split out as a separate proof unless a concrete OpenTrackIO-protocol
distinction (e.g. a schema field that is semantically different from an
ordinary transform-list entry) is found during integration-layer work.

---

## AMB-CP-07: Proper rotations (`SO(3)`) vs. coordinate-basis conversions involving reflections (`O(3)`)

**Status: resolved — Mathlib already names this distinction**

Surfaced at `/laps-start` for `rigid-transform-group-laws`, per the user's
explicit instruction to distinguish proper physical rotations from
coordinate-basis conversions that may involve reflections. `Matrix.
orthogonalGroup n R` (O(3), det = ±1) and `Matrix.specialOrthogonalGroup n R`
(SO(3), det = 1) are both already defined in Mathlib, with
`specialOrthogonalGroup ≤ orthogonalGroup`. `RigidTransform.rot` (a physical
camera pose's rotation) uses `specialOrthogonalGroup` only — a rigid body
cannot flip handedness through continuous motion. `orthogonalGroup` is
reserved, not yet introduced, as the future type for a separate
coordinate-basis-conversion concept (relevant to later Stagehand/libsurvive
frame-convention interoperability work) — see `module-topology.md` for
where that would live. See `docs/laps/rigid-transform-group-laws/statement-audit.md`
for the full finding.

## Summary for Carry-Forward

| ID | Status | Blocks first `/laps-start`? |
|---|---|---|
| AMB-CP-01 | resolved | no — just cite the correct convention |
| AMB-CP-02 | open, deferred, non-blocking | no — out of scope by user's own framing |
| AMB-CP-03 | resolved (matrix repr.); open for quaternion repr. (OBJ-003) | no longer, for this slice |
| AMB-CP-04 | resolved (matrix repr.); open for quaternion repr. (OBJ-003) | no longer, for this slice |
| AMB-CP-05 | open, low risk | no — resolvable by inspection, just must not be silently gotten wrong |
| AMB-CP-06 | open, scope note | no — folds into OBJ-005, not a separate theorem family |
| AMB-CP-07 | resolved — Mathlib's O(3)/SO(3) split used directly | no |
