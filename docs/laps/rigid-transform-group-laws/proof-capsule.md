# Proof Capsule — Rigid-Transform Group Laws (OBJ-001 + OBJ-002)

Slug: `rigid-transform-group-laws`. Parent: `docs/laps/camera-pose-orientation/`
(objective register OBJ-001, OBJ-002). Date: 2026-12-22.

## Source Claim (plain English)

The affine rigid-body transform `A(R,t): v ↦ R·v + t`
(`doc/OpenTrackIO_Mathematics.tex:100-121`), restricted to proper
(orientation-preserving) rotations `R`, forms a group under the manuscript's
own stated composition (`A(R₂,t₂)∘A(R₁,t₁) = A(R₂·R₁, R₂·t₁+t₂)`, L130-133)
and inversion (`A⁻¹(R,t) = A(Rᵀ,-Rᵀ·t)`, L121) formulas: composition matches
function composition when the transform is applied to a point, composition
is associative, the identity transform is neutral, and `inverted` is a
two-sided inverse — for *all* proper-rotation/translation pairs, not sampled
ones. Additionally (OBJ-002): the rotation component of a composed transform
is itself a proper rotation (closed, not merely plausible) — i.e. composing
two orientation-preserving rotations cannot produce an orientation-reversing
one.

## Formal Statement (target shape)

```lean
abbrev ProperRotation3 := Matrix.specialOrthogonalGroup (Fin 3) ℝ

structure RigidTransform where
  rot   : ProperRotation3
  trans : Fin 3 → ℝ

def RigidTransform.apply (p : RigidTransform) (v : Fin 3 → ℝ) : Fin 3 → ℝ :=
  (p.rot : Matrix (Fin 3) (Fin 3) ℝ).mulVec v + p.trans

def RigidTransform.id : RigidTransform := ⟨1, 0⟩

def RigidTransform.compose (p2 p1 : RigidTransform) : RigidTransform :=
  ⟨p2.rot * p1.rot, (p2.rot : Matrix (Fin 3) (Fin 3) ℝ).mulVec p1.trans + p2.trans⟩

def RigidTransform.inverted (p : RigidTransform) : RigidTransform :=
  ⟨p.rot⁻¹, -((p.rot⁻¹ : Matrix (Fin 3) (Fin 3) ℝ).mulVec p.trans)⟩

theorem RigidTransform.compose_apply (p2 p1 : RigidTransform) (v : Fin 3 → ℝ) :
    (p2.compose p1).apply v = p2.apply (p1.apply v)

theorem RigidTransform.compose_assoc (p3 p2 p1 : RigidTransform) :
    (p3.compose p2).compose p1 = p3.compose (p2.compose p1)

theorem RigidTransform.inverted_compose_self (p : RigidTransform) :
    p.inverted.compose p = RigidTransform.id

theorem RigidTransform.compose_inverted_self (p : RigidTransform) :
    p.compose p.inverted = RigidTransform.id
```

`ProperRotation3` being `Matrix.specialOrthogonalGroup (Fin 3) ℝ` already
*is* OBJ-002's closure claim: `p2.rot * p1.rot : ProperRotation3` type-checks
only because the ambient `Submonoid`/`Group` structure proves the product
orthogonal with determinant 1. This is recorded as `compose_rot_coe` below
(a near-`rfl` witness), not as a separately-hypothesis-laden theorem — see
`statement-audit.md` for why this is the correct, not degenerate, outcome.

```lean
theorem RigidTransform.compose_rot_coe (p2 p1 : RigidTransform) :
    ((p2.compose p1).rot : Matrix (Fin 3) (Fin 3) ℝ)
      = (p2.rot : Matrix (Fin 3) (Fin 3) ℝ) * (p1.rot : Matrix (Fin 3) (Fin 3) ℝ)
```

## Objects and Parameters

- `Fin 3 → ℝ` — points/vectors in ℝ³ (matches `Matrix.mulVec`'s expected
  argument type; chosen over `EuclideanSpace ℝ (Fin 3)` to avoid type-synonym
  friction with `Matrix` operations in this first slice — revisit only if a
  later slice needs inner-product/isometry machinery).
- `ProperRotation3 := Matrix.specialOrthogonalGroup (Fin 3) ℝ` — Mathlib's
  SO(3) subtype.
- `RigidTransform` — new project-local structure, `{rot : ProperRotation3,
  trans : Fin 3 → ℝ}`.
- No typeclass assumptions beyond what `Matrix (Fin 3) (Fin 3) ℝ` and
  `Matrix.specialOrthogonalGroup`'s own instances already supply.

## Hypotheses

None beyond typing — every `RigidTransform` value is, by construction, a
valid proper rigid transform. This is the direct payoff of the type-level
invariant choice (Lean-Way Model Pass above): no `IsRotation` or
`ValidPose` side-hypothesis needs to be threaded through every theorem.

## Load-Bearing Definitions (this slice)

| Definition | Source | Intended meaning | Invariants encoded | Invariants deferred |
|---|---|---|---|---|
| `ProperRotation3` | Mathlib `Matrix.specialOrthogonalGroup` | proper (orientation-preserving) rotation of ℝ³ | orthogonality + det = 1, in the type | none — fully type-carried |
| `RigidTransform` | new, this slice | manuscript's `A(R,t)` | `rot : ProperRotation3` (as above) | none for `trans` (any `Fin 3 → ℝ` is a valid translation) |

## Allowed Changes

- Introducing `ProperRotation3` (type alias) and `RigidTransform` (new
  structure) in a new file `camera_pose/RigidTransform.lean`.
- Introducing `apply`, `id`, `compose`, `inverted` as new definitions.
- Local `have`s, unfolding definitions, standard Mathlib automation
  (`simp`, `ring`, `module`/`abel` for the vector-addition parts, theorem
  lookup via `exact?`/`simp?` for the exact Mathlib lemma names connecting
  `star`/`transpose`/`inv` on `specialOrthogonalGroup` and `Matrix.mulVec`
  linearity).
- A new `[[lean_lib]]` target `RigidTransform` in `lakefile.toml`,
  `srcDir = "camera_pose"`, added to `defaultTargets`.

## Forbidden Changes

- Editing any file under `opencv_opentrackio_proofs/`, `opentrackio_parser/`,
  `openlensio_semantics/`, `inverse_approximation/`, or `investigations/`
  (existing proof projects — explicitly protected per the user's
  instruction).
- Weakening the group-law statements (e.g. adding an unnecessary hypothesis).
- Introducing `Matrix.orthogonalGroup` (general O(3), including reflections)
  as the type of `RigidTransform.rot` — reserved for a future, separate
  concept per the Lean-Way Model Pass above.
- `sorry`, `admit`, unauthorized `axiom`, `unsafe`, `partial`.
- Expanding scope to OBJ-003/004/005/006/007 (deferred slices, per the
  camera-pose-orientation phased roadmap) within this file or this session
  without an explicit new slice authorization.

## Semantic / Modeling Risk Flags

- No vacuity risk from hypotheses (there are none — see Anti-Vacuity below
  for the correct form of this check here).
- Risk: `compose_rot_coe` could be mistaken for a nontrivial OBJ-002 proof
  when it is closer to definitional — recorded explicitly in
  `statement-audit.md` as "satisfied by construction," not oversold as a
  hard-won theorem.
- Risk: silently using `Matrix.orthogonalGroup` instead of
  `specialOrthogonalGroup` by lemma-name confusion — guarded against by
  the explicit naming choice above and a planned anti-vacuity witness with
  a nonzero rotation angle (below), which would fail to typecheck against
  `orthogonalGroup`'s weaker membership condition only if determinant were
  checked, so this is a naming-discipline risk, not a type-safety one;
  flagged for the proof-run-log diagnostics check.

## Anti-Vacuity Audit

Per LAPS Non-Negotiable Rule 22 and the Exportability Gate above, required
for this theorem family since it is nontrivial (asserts group axioms over an
unbounded space, not a finite check).

1. **Concrete witness that the hypothesis space (the type itself) is
   non-degenerate**: `ProperRotation3` must contain more than just the
   identity matrix, and `RigidTransform` more than the identity transform.
   Witness: the 90°-about-z rotation matrix `!![0,-1,0; 1,0,0; 0,0,1]`
   together with a nonzero translation `(1,2,3)`. This witness is
   constructed and type-checked as part of the Lean file (an `example`
   showing it is a member of `ProperRotation3`), not merely asserted here.
2. **No hypothesis implies `False`**: there are no hypotheses in this
   theorem family (type-carried invariants replace them) — vacuously
   satisfied; the risk this check exists to catch (an accidentally-`False`
   hypothesis set making every theorem trivially provable) cannot occur.
3. **Conclusion is not trivially `True`**: `compose_apply`,
   `compose_assoc`, `inverted_compose_self`, `compose_inverted_self` are all
   equalities between explicit expressions in `RigidTransform`, not `True`
   or a tautology; checked by inspection of the stated goal shapes above.
4. Not applicable: no positivity/nonnegativity/nonzero side condition is
   part of this theorem family.

## Proof Engineering Level

Theorem decomposition (naming the exact lemma set) → proving fixed theorems,
once the representation (resolved above) is in hand.

## Task Size

Medium (4 core theorems + 1 near-definitional witness theorem, one proof
domain, one new file).

## File Policy (Module Topology Gate)

- Create new file: yes — `camera_pose/RigidTransform.lean`.
- Edit existing file: `lakefile.toml` only (add new `[[lean_lib]]` target
  and register it in `defaultTargets`), per the repo's own documented
  convention for adding targets.
- Compatibility re-export needed: no.
- Files explicitly forbidden in this slice: anything under the four
  existing proof projects (see Forbidden Changes above); any OBJ-003/004/
  005/006/007 file from `module-topology.md`'s proposed topology.
