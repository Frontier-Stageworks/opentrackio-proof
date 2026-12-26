# First-Slice Contract — Slice A: Single-Axis Quaternion/Rotation Correspondence

Parent task: `quaternion-rotation-equivalence`. Work queue:
`docs/laps/quaternion-rotation-equivalence/work-queue.md`. Selected slice:
A. Status: **contracted, awaiting implementation authorization.**

## Proof Engineering Level

Conceptual modeling (UnitQuaternion type + closure) → theorem decomposition
→ proving fixed theorems (correspondence, composition instance,
sign-equivalence) → algebra-heavy verification (trig expansion).

## Slice Objective

Prove, for the single-parameter family of z-axis rotation quaternions,
that the manuscript's conjugation-action formula produces exactly
`RigidTransform`'s `rot_z`-style rotation matrix, that this correspondence
is compatible with composition (angle addition on the quaternion side
matches matrix multiplication on the matrix side), and that sign
(`q` vs. `-q`) never affects the result — in full generality for sign
equivalence, specialized to the z-axis for the other two claims — plus one
concrete numeric cross-check against `algebra.h`.

## Included Work

1. `UnitQuaternion := {q : Quaternion ℝ // ‖q‖ = 1}`; `Mul`/`Inv`/`Neg`
   closure lemmas (`‖q1*q2‖=1`, `‖q⁻¹‖=1`, `‖-q‖=1`) — via `norm_mul`/
   `norm_inv`/`norm_neg`, cited not reproved.
2. `conjAction (q : UnitQuaternion) (v : Fin 3 → ℝ) : Fin 3 → ℝ`, the
   manuscript's L234 formula (`Im(q·ṽ·q̄)`), using Mathlib's `Quaternion
   ℝ` multiplication and `star` (conjugate).
3. `conjAction_sign_invariant (q : UnitQuaternion) (v) : conjAction (-q) v
   = conjAction q v` — **general**, not axis-restricted (cheap: reduces to
   `(-a)*b*star(-a) = a*b*star a` in a noncommutative ring).
4. `rotZMatrix (θ : ℝ) : Matrix (Fin 3) (Fin 3) ℝ` — the manuscript's
   `rot_z(θ)` (L130-133-adjacent), **not yet proved SO(3)-membership**
   here if it would duplicate `RigidTransform.lean`'s existing pattern —
   reuse `Matrix.mem_specialOrthogonalGroup_iff` the same way
   `rotZ90_mem`/`rotX90_mem` already did, generalized to arbitrary `θ`
   instead of the fixed 90° instances (new: this is the first *parametric*
   SO(3)-membership proof in the repo, using `Real.cos_sq_add_sin_sq`
   instead of `norm_num` on a fixed numeral).
5. `zRotQuat (θ : ℝ) : UnitQuaternion`, `⟨cos(θ/2), 0, 0, sin(θ/2)⟩`
   (code-correct convention, AMB-CP-01) with its unit-norm proof
   (`Real.cos_sq_add_sin_sq` at `θ/2`).
6. `zRotQuat_conjAction_eq_rotZ (θ) (v) : conjAction (zRotQuat θ) v =
   (rotZMatrix θ).mulVec v` — the correspondence theorem, via `Quaternion.
   mk_mul_mk`-style component expansion plus `Real.cos_two_mul`/
   `Real.sin_two_mul` to bridge half-angle quaternion components to the
   full-angle matrix entries.
7. `rotZMatrix_add (θ1 θ2) : rotZMatrix (θ1+θ2) = rotZMatrix θ1 *
   rotZMatrix θ2` — matrix-side angle addition (`Matrix.ext`,
   `Real.cos_add`/`Real.sin_add`).
8. `zRotQuat_add (θ1 θ2) : (zRotQuat θ1 : Quaternion ℝ) * zRotQuat θ2 =
   zRotQuat (θ1+θ2)` (as `UnitQuaternion`, via `Subtype.ext` and the same
   addition formulas) — quaternion-side angle addition.
9. Corollary chaining 6-8: `conjAction (zRotQuat θ1 * zRotQuat θ2) v =
   conjAction (zRotQuat θ1) (conjAction (zRotQuat θ2) v)` — the
   composition-preservation instance for this family.
10. One concrete numeric cross-check: compute `conjAction (zRotQuat
    (π/2))` on a concrete vector and confirm it matches a value obtained
    (and recorded) from running the unmodified `algebra.h` (via the
    existing `battery-tester/otrk_math_cross_check/` numeric-driver
    pattern, or a hand-derived value cross-checked against the already-
    validated `rotZ90`/`rotX90` witnesses in `RigidTransform.lean` if that
    suffices to avoid a new C++ driver for this one check — decided at
    implementation time, recorded either way).

## Excluded Work

- General-axis correspondence/homomorphism (Slice B).
- Injectivity up to sign, surjectivity, quotient packaging (Slices C/D).
- Any 9-entry general quaternion-to-matrix closed form.
- Any change to `RigidTransform.lean`/`TransformChain.lean`.
- OBJ-004/006/007.

## Allowed Definitions and Theorem Shapes

Exactly the 10 items above; no additional definitions without updating
this contract first.

## Load-Bearing Definitions

| Definition | Intended meaning | Invariant in type | Invariant deferred | Downstream risk |
|---|---|---|---|---|
| `UnitQuaternion` | double-cover rotation representative | `‖q‖=1` | none | Slice B reuses directly; wrong invariant here breaks everything downstream |
| `conjAction` | manuscript's rotation-action formula | none (plain function) | correctness is what's being proved, not assumed | Slice B's general correspondence depends on this exact definition |
| `rotZMatrix`/`zRotQuat` | this slice's concrete witnesses | `zRotQuat`'s unit-norm via subtype | none | local to this slice; Slice B will likely generalize rather than reuse directly |

## Forbidden Scope

`RigidTransform.lean`, `TransformChain.lean`, the four existing proof
projects, `QuaternionInjectivity.lean`/`QuaternionSurjectivity.lean` (not
yet created), any general-axis formula.

## Ambiguities to Resolve Before Implementation

| Ambiguity | Why it matters | Resolution |
|---|---|---|
| Exact Mathlib lemma names for `Quaternion` component multiplication, `norm_mul`/`norm_inv` on `NormedDivisionRing`, and `star` unfolding to conjugate | Needed throughout items 2-6 | Resolve via `exact?`/`simp?` at Stop 3, not guessed in advance; record actual names in proof-run-log.md |
| Whether the numeric cross-check (item 10) needs a new C++ driver or can reuse existing validated witnesses | Scope/time of item 10 | Decide at implementation time; either is acceptable, record the choice |

No second, representation-level ambiguity remains open (AMB-QR-01/02 both
resolved in `statement-audit.md`/`ambiguity-register.md` before this
contract was written) — the Ambiguity Pressure Gate's "more than one
unresolved... question" trigger does not currently apply to this slice.

## Comment/Formal Alignment Rule

`UnitQuaternion`'s name must continue to mean exactly `‖q‖=1`, nothing
more (no implicit "and represents rotation about a known axis" — that's
only true of the `zRotQuat`-constructed instances, not the general type).

## Raw vs. Semantic Layer Rule

`Quaternion ℝ` is the semantic/exact layer throughout (no raw/untrusted
layer in this slice — no JSON, no Float, no external data).

## Automation Budget

`simp only` with named lemmas for structural unfolding; `ring` for the
*commutative* real-number trig algebra once quaternion components are
extracted to plain `ℝ` equalities; `noncomm_ring` (not `ring`) for any
identity still stated at the quaternion-ring level (e.g.
`conjAction_sign_invariant`'s `(-a)*b*star(-a)=a*b*star a` step, since
`Quaternion ℝ` is noncommutative). Two-rewrite/two-failure tripwires apply
per ordinary Algebra Anti-Spiral discipline; if `zRotQuat_conjAction_eq_rotZ`
(item 6) trips either tripwire, stop and create `algebra-plan.md` rather
than continuing to push through.

## Stop Conditions

- Slice expands beyond the 10 included items.
- Item 6's trig expansion requires a general-axis formula after all
  (would mean Slice A and B are not actually separable — emit
  `CONCEPTUAL STOP`, do not silently merge the slices).
- Any proof fails twice on the same goal without a new classified cause.
- A definition/import change is needed beyond what's listed without
  authorization.

## Lean Check Requirements

`lake env lean camera_pose/Quaternion.lean` after each meaningful change;
`lake build` once believed complete.

## Completion Conditions

All 10 items compile; no excluded work touched; `UnitQuaternion`/
`conjAction` match documented intent; the numeric cross-check (item 10) is
recorded with its actual comparison value, not merely asserted; proof
review accepts; Lean command recorded after the final code change; work
queue updated to mark Slice A complete.
