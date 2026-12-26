# Statement Audit — Quaternion ↔ Rotation-Matrix Equivalence (OBJ-003)

Slug: `quaternion-rotation-equivalence`. Date: 2026-12-23.

## The central decision: homomorphism, or quotient isomorphism?

The user asked explicitly: does OBJ-003 need the literal double-cover
isomorphism `UnitQuaternion / {±1} ≅ SO(3)`, or does a rotation-preserving
homomorphism suffice? This must be decided before any theorem statement is
frozen, since it determines the target shape of every downstream theorem.

**The mathematical facts, stated precisely** (standard; not in dispute):

Let `ρ : UnitQuaternion → Matrix (Fin 3) (Fin 3) ℝ` send `q` to the matrix
of the conjugation action `v ↦ Im(q·ṽ·q̄)` (manuscript L227-234). Then:

1. `ρ` is a group homomorphism onto its image: `ρ(q1*q2) = ρ(q1)*ρ(q2)`,
   `ρ(1) = 1`. (**Homomorphism** — the structure-preservation fact.)
2. `ρ(q) ∈ SO(3)` for every unit `q` (orthogonal, det 1). (**Well-
   definedness/correspondence** — the target lands where claimed.)
3. `ρ(-q) = ρ(q)` for every unit `q`. (**Sign equivalence** — the easy
   half of double-cover: both signs give the same rotation.)
4. `ρ(q1) = ρ(q2) → q1 = q2 ∨ q1 = -q2`. (**Injective up to sign** — the
   hard half: sign is the *only* ambiguity. Equivalent to `ker ρ = {1,-1}`
   when `ρ` is viewed as a homomorphism into the matrix multiplicative
   monoid.)
5. `ρ` is surjective onto `SO(3)` (every proper rotation has *some* unit-
   quaternion preimage). (**Surjectivity** — a separate existence claim,
   typically proved by exhibiting an explicit inverse formula from a
   rotation matrix' trace and off-diagonal entries.)
6. The literal quotient statement `UnitQuaternion / {±1} ≅ SO(3)` as
   Mathlib `Group`/`MulEquiv` objects follows from (1)+(4)+(5) via a
   standard first-isomorphism-theorem argument
   (`QuotientGroup.quotientKerEquivOfSurjective` or equivalent), once the
   subgroup `{±1}` and the quotient type are actually constructed in Lean.

**What the user's stated interoperability objectives actually need:**

- Matching `algebra.h`'s `rotate`/`pose::compose` against OBJ-001's matrix
  model needs (1) and (2): given a quaternion the C++ code actually
  constructs, the induced rotation must compose correctly and must be a
  genuine proper rotation. This is pure forward-direction correspondence.
- "Agreement with the reference implementation's rotation conventions"
  needs (1)+(2)+(3): if `algebra.h` or another system (Stagehand,
  libsurvive) represents the same physical rotation with the opposite
  quaternion sign (a real, common convention difference — different
  libraries do not agree on which of `q`/`-q` is "canonical"), (3) is
  exactly the fact that guarantees this doesn't matter.
- "Quaternion sign equivalence," as the user names it, is satisfied by (3)
  directly. (4) is a *stronger*, converse fact: not just "same sign choice
  ⇒ same rotation" but "same rotation ⇒ same sign choice up to ±1." The
  user's phrasing ("sign equivalence") most directly names (3); (4) is the
  fact that would be needed to prove something *stronger*, like "two
  systems' quaternions disagree only by sign, never by anything else" —
  worth having, but a distinct and harder claim from (3).
- Nothing in the stated interoperability goals requires (5) (surjectivity:
  constructing a quaternion from an arbitrary given rotation matrix) or
  (6) (the literal Lean `Quotient`/`MulEquiv` object). Both are about
  reasoning *from* an arbitrary rotation matrix *to* a quaternion — the
  reverse of what "does this quaternion produce the right rotation"
  (the forward direction, (1)+(2)+(3)) needs.

**Recommendation: a rotation-preserving homomorphism, plus the sign-
equivalence fact (3), suffices for this objective's stated interoperability
goals. Defer (4) injectivity-up-to-sign, (5) surjectivity, and (6) the
literal quotient-group construction to a later, explicitly separate slice
(or slices) — not part of the first authorized slice below.**

Justification: (1)+(2)+(3) are exactly what "verify `algebra.h`'s
quaternion math against the matrix model, accounting for sign convention
differences" requires, and are proof-cost-proportionate (standard
trigonometric/algebraic identities, no new Mathlib machinery needed beyond
what OBJ-001/005 already used). (4) requires a genuine case-theoretic
argument (showing the *only* quaternions mapping to a given rotation matrix
are `±q` — effectively re-deriving the quaternion from the matrix and
showing it's uniquely determined up to sign) — real additional proof
content, not a corollary of (1)-(3). (5) requires constructing an explicit
inverse map (quaternion-from-matrix), a distinct, nontrivial piece of math
in its own right (related to, but not resolved by, (1)-(4)). (6) is mostly
bookkeeping once (1)+(4)+(5) exist, but gains nothing on its own — it
packages facts (4)/(5) that don't yet exist in this repo.

This recommendation is offered per the user's instruction to "evaluate," not
to decide unilaterally and silently — if the user disagrees and wants
(4)/(5)/(6) included in the near-term plan, say so and the work queue below
will be revised before any slice is authorized.

## Composition-order convention carried over from OBJ-001/005 — checked now, confirmed matching

OBJ-001's `compose` convention (`p2.compose p1` = "apply `p1` first, then
`p2`") and OBJ-005's resulting `Group` instance (`p2 * p1 = p2.compose p1`)
must be matched by whatever quaternion multiplication convention is chosen
for `ρ` to be a homomorphism in the *same* direction (not an
anti-homomorphism, which is a real risk with quaternion conjugation
actions — some sources define the rotation action so that composing
quaternions in one order corresponds to composing rotations in the
*opposite* order).

Checked directly against the manuscript (re-read at this gate,
`doc/OpenTrackIO_Mathematics.tex:227-245`), not deferred: `Ã(q2,t2) ∘
Ã(q1,t1) = Ã(q2·q1, Im(q2·t̃1·q̄2)+t2)` — the quaternion composition order
`q2·q1` is structurally identical to the matrix form's `R2·R1`
(`A(R2,t2)∘A(R1,t1) = A(R2·R1,...)`, L130-133), which is exactly OBJ-001's
`compose_rot_coe` (`(p2.compose p1).rot = p2.rot * p1.rot`). **Confirmed
matching, not reversed**: `ρ` should target a genuine homomorphism
`ρ(q2*q1) = ρ(q2)*ρ(q1)` under the *same* `Mul` convention already in use,
with no order-flip needed anywhere in the statement.

(Same paragraph, re-confirms the already-resolved AMB-CP-01 finding at its
exact source: L230-232 states `Re(q)=sin(α/2)`, `Im(q)=cos(α/2)·a` — the
documented, code-overridden typo. No new information; cited here only
because this slice's `rotation_quaternion`-equivalent definition must use
the code-correct convention, same as `RigidTransform.lean`'s own
doc-comment already does for the matrix side.)

## Quaternion type: Mathlib-native, continuing the resolved OBJ-001/005 pattern

Per the already-established pattern (AMB-CP-04, resolved for the matrix
representation in `rigid-transform-group-laws`), this objective uses
Mathlib's `Quaternion ℝ` (`ℍ[ℝ]`, confirmed present:
`Mathlib.Algebra.Quaternion`) rather than a project-local 4-tuple
structure. `UnitQuaternion` is modeled as `{q : Quaternion ℝ // ‖q‖ = 1}`
(or `normSq q = 1`; exact predicate to be fixed in the first slice's Stop
1), continuing the type-level-invariant pattern — **not** yet packaged as a
Mathlib subgroup-style type the way `specialOrthogonalGroup` was, since no
ready-made "unit quaternion group" type was found in Mathlib during
orientation (confirmed gap, `project-orientation.md`'s Mathlib
Infrastructure Assessment) — closure under multiplication/inverse must be
proved locally from `NormedDivisionRing`'s norm-multiplicativity lemmas
(`norm_mul`, `norm_inv`), a short, low-risk step (per the same assessment).

## No existing Mathlib correspondence theorem (confirmed, re-checked)

Re-confirmed at this gate (not merely carried over from orientation): no
`ConjAct`/rotation-correspondence usage exists in
`Mathlib.Algebra.Quaternion` or `Mathlib.Analysis.Quaternion`. The
conjugation-action-equals-rotation-matrix correspondence is new project-
local work in every part.
