# Objective Register — Camera Pose & Spatial Transformation Semantics

Discovery pass date: 2026-12-22. Candidate objectives for formally verifying
the `otrk_math` manuscript's camera-pose map (`M1 : W→C`) and the underlying
rigid-body transformation semantics, scoped to **mathematical pose
transformation correctness** — explicitly excluding physical pose
*estimation* and tracker/solver convergence (relevant to `libsurvive` but out
of scope here, per the user's own framing).

All eight of the user's named interest areas are covered below, several
folded together where the mathematics is shared (see each objective's "Folds
in" note).

## Candidate Objectives

### OBJ-001: Rigid-transform group laws (composition, inversion, identity)

- Plain-English claim: the affine rigid-body transform `A(R,t): v ↦ R·v + t`
  (manuscript L100-203), under the stated composition and inversion formulas,
  forms a group — composition is associative, `inverted` is a genuine
  two-sided inverse under `compose`, and the identity transform is neutral —
  for *all* valid rotations `R` and translations `t`, not sampled ones.
- Why it matters: this is the algebraic bedrock every other pose claim rests
  on. It is also the first place the C++ code's unchecked assumption (that
  `pose::inverted()`'s `conjugated()`-based formula is only a valid inverse
  for *unit* quaternions — see `project-orientation.md`'s Public API table)
  becomes a precise, checkable hypothesis rather than an informal comment.
- Likely theorem shape: implication / equality (group axioms stated as
  equalities under an explicit unit-norm / orthogonality hypothesis).
- Likely files touched: new `camera_pose/RigidTransform.lean`.
- Load-bearing definitions: the rigid-transform type itself (AMB-CP-03/04
  must be resolved first — this objective's first slice *is* where that
  resolution happens, via the Lean-Way Model Pass).
- Existing lemmas/theorems likely relevant: Mathlib's `Ring`/`Group`
  instances for `Matrix`/`QuaternionAlgebra` if that representation is
  chosen; otherwise plain trig identities (`Real.cos_sq_add_sin_sq`, etc.)
  this repo already uses elsewhere.
- Expected size: medium (foundational, but the group laws themselves are
  standard algebra once the representation is fixed — the representation
  decision is the hard part, not the proof).
- Proof engineering level: conceptual modeling (first slice: representation
  choice) → proving a fixed theorem (group laws, once chosen).
- Main semantic risk: AMB-CP-03 (invariant placement) decided wrong or
  silently — would force a costly rework of every downstream theorem.
- Main proof risk: quaternion inversion closure (`inverted` landing back in
  the unit-norm set) needs `cos²+sin²=1`-style identities threaded through
  every constructor if the type-level option is chosen; algebraically
  routine but easy to under-scope at Stop 2.
- Suggested first slice: prove `compose` associativity and `inverted` as a
  two-sided inverse for the **matrix representation only**, deferring the
  quaternion representation to OBJ-003 (where the equivalence theorem will
  transport these laws across anyway, avoiding proving them twice from
  scratch in two representations before knowing they agree).
- Should this become `/laps-start`: **yes — recommended first objective.**
- Priority: high.

### OBJ-002: Orthogonality/handedness preservation under composition

- Plain-English claim: composing two rigid transforms whose rotation
  components are orthogonal with determinant `+1` (proper rotations,
  preserving right-handedness) yields another orthogonal, determinant-`+1`
  rotation — i.e., the set of valid camera poses is closed under the
  manuscript's composition formula, and no composition of proper rotations
  can silently flip handedness.
- Why it matters: directly answers the user's "coordinate systems, axis
  conventions, and handedness" interest — this is the precise claim that
  makes "handedness" a checkable property rather than a prose assertion
  (manuscript states both world and camera frames are right-handed, L68-77,
  but never states or proves this is preserved through composition).
- Likely theorem shape: implication (`IsRotation R₁ → IsRotation R₂ →
  IsRotation (R₂ * R₁)`, where `IsRotation` bundles orthogonality + det = 1).
- Likely files touched: `camera_pose/RigidTransform.lean` or a small
  dedicated `RotationRepresentation.lean`.
- Load-bearing definitions: same rigid-transform type as OBJ-001.
- Existing lemmas/theorems likely relevant: `Matrix.det_mul`,
  orthogonal-matrix-product-is-orthogonal (should follow from
  `Matrix.IsOrtho`/transpose-multiplicativity lemmas in
  `Mathlib.LinearAlgebra.Matrix.Orthogonal`/`UnitaryGroup`, modulo exact name
  lookup at proof time).
- Expected size: small (a direct corollary once `det_mul` and
  transpose-multiplicativity are in hand).
- Proof engineering level: direct proof.
- Main semantic risk: low — this is a clean, standard linear-algebra fact
  once the type is fixed.
- Main proof risk: low.
- Suggested first slice: fold into OBJ-001's first slice as a second theorem
  in the same file, once the representation is chosen — cheap enough not to
  warrant its own slice.
- Should this become `/laps-start`: after OBJ-001 (same slice, not a
  separate one).
- Priority: medium (low proof risk, confirms a prose-only claim, but not on
  the critical path to the user's headline quaternion-equivalence interest).

### OBJ-003: Quaternion ↔ rotation-matrix equivalence

- Plain-English claim: the quaternion form of a rotation (manuscript
  L227-252: `Ã(q,t)(v) = Im(q·ṽ·q̄) + t`) and the matrix form
  (`A(R,t)(v) = R·v + t`) agree pointwise whenever `R` and `q` represent "the
  same" rotation (i.e., `rotate(q, ·)` computes the same linear map as
  `R · ·`) — and that quaternion composition/inversion (manuscript's stated
  formulas) correspond exactly to matrix composition/inversion under this
  correspondence.
- Why it matters: this is the user's explicitly named interest and the
  largest identified Mathlib gap (no existing Mathlib theorem connects
  quaternion conjugation action to `SO(3)`). It is also the mechanism by
  which OBJ-001's group laws, once proved for one representation, transfer to
  the other "for free" — the recommended reason to prove it as early as
  feasible rather than last.
- Likely theorem shape: existential + equality (`∀ q, ∃ R, IsRotation R ∧ ∀
  v, rotate q v = R *ᵥ v`), plus a homomorphism-shape theorem for composition.
- Likely files touched: new `camera_pose/QuaternionRotationEquivalence.lean`.
- Load-bearing definitions: both representations from OBJ-001/002; the
  explicit quaternion-to-matrix formula (standard: the well-known
  `q = (w,x,y,z) ↦` 3×3 matrix in terms of `w,x,y,z` — not stated in the
  manuscript itself, would need to be introduced as a new project-local
  definition, citing a standard external reference since neither source
  document states it explicitly).
- Existing lemmas/theorems likely relevant: Mathlib's `QuaternionAlgebra`
  ring laws (for the algebraic manipulation of `q·ṽ·q̄`); no existing
  correspondence theorem (confirmed gap).
- Expected size: large — this is likely the single largest individual proof
  in the research arc (dense trigonometric/algebraic expansion, classic but
  tedious; this repo's `ring`/`nlinarith` discipline should handle the
  algebra once the right intermediate lemmas are identified).
- Proof engineering level: theorem decomposition, then direct proof, with a
  likely ALGEBRA STOP or two given the expansion size (the
  `field_simp`/`ring_nf` explosion-stop tripwire is a real risk here —
  flagging in advance per LAPS discipline).
- Main semantic risk: picking the *wrong* standard quaternion-to-matrix
  formula (there are sign-convention variants in the literature, e.g.
  left-handed vs. right-handed action, active vs. passive rotation) — this
  must be cross-checked against `algebra.h`'s actual `rotate()` function
  numerically before being trusted as the formalization target, not taken
  from a textbook in isolation. This is exactly a Semantic Contract
  Discipline check: compare the *source's* convention, not an external
  convention, before equating.
- Main proof risk: large trigonometric expansion; budget for an
  `algebra-plan.md` from the start rather than discovering the need for one
  mid-proof.
- Suggested first slice: prove the correspondence for a *single-axis*
  rotation only (e.g. rotation about the z-axis) before attempting the
  general-axis case — this is the Algorithm Validation Ladder's Stage
  1→Stage 2 structure applied within one objective: single-axis is the
  toy/spec case, general-axis is the simplified-realistic case.
- Should this become `/laps-start`: yes, after OBJ-001/002.
- Priority: high (explicitly named by the user; highest research value per
  the Mathlib-gap finding).

### OBJ-004: Pan/tilt/roll composition order (Euler convention)

- Plain-English claim: the manuscript's specific composition order
  `rot_z(ψ)·rot_x(θ)·rot_y(φ)` (pan then tilt then roll, L96-138) is a
  well-defined element of `SO(3)` for all angles, and composing two such
  Euler-parameterized rotations has a derivable (if not necessarily simple)
  closed form — mainly useful as a sanity theorem that the *specific* named
  convention OpenTrackIO uses is internally consistent, not as a general
  Euler-angle algebra development.
- Why it matters: directly answers the user's "pan, tilt, and roll
  conventions and composition order" interest; also the natural place to
  record (per AMB-CP-01) that the Lean model uses the code-correct
  quaternion convention, not the manuscript's literal (typo'd) text.
- Likely theorem shape: membership (`rot_z ψ * rot_x θ * rot_y φ ∈
  SO(3)`-predicate, for all `ψ,θ,φ`), direct consequence of OBJ-002 applied
  three times plus closure under multiplication.
- Likely files touched: new `camera_pose/EulerComposition.lean`.
- Load-bearing definitions: `rot_x`,`rot_y`,`rot_z` as explicit 3×3 matrices
  (manuscript L130-138 gives closed forms directly — straightforward
  transcription) or their quaternion equivalents (`algebra.h:384` builds the
  transform-arg rotation as a quaternion *product* of three
  `rotation_quaternion` calls, `main.cpp:374-376` — this is the quaternion
  side of the same claim and should probably be the primary target, given
  OBJ-003's equivalence, rather than re-deriving a matrix-side version too).
- Existing lemmas/theorems likely relevant: OBJ-001/002/003's results.
- Expected size: small, once OBJ-001-003 exist.
- Proof engineering level: direct proof.
- Main semantic risk: AMB-CP-01 (must cite the code-correct convention, not
  the manuscript's literal typo'd text) — low risk, already resolved, just
  needs to be applied correctly.
- Main proof risk: low.
- Suggested first slice: n/a (small enough for one slice).
- Should this become `/laps-start`: after OBJ-001/002/003.
- Priority: medium — valuable confirmatory theorem, not itself a hard or
  novel result once the prerequisites exist.

### OBJ-005: Arbitrary-length transform chains (folds in: tracker-to-camera mounting offsets, per AMB-CP-06)

- Plain-English claim: for any finite list of `n` transforms
  `(p_i, ψ_i, θ_i, φ_i)_{i=1}^n` (manuscript L188-203's general `n`-fold
  formula; `main.cpp:370-379`'s CLI fold is the code-side instance), the
  right-to-left composition fold is well-defined, associative in the sense
  that regrouping the fold doesn't change the result, and specializes
  correctly to the `n=1` case already covered by OBJ-001. A "tracker-to-camera
  mounting offset" is simply one more list entry — this objective's
  generality already covers it (AMB-CP-06); no separate theorem family is
  needed unless integration work later finds a genuine protocol-level
  distinction.
- Why it matters: OpenTrackIO's own transform-list schema field is explicitly
  unbounded-length (the manuscript says "any number... to be specified");
  proving the fold is well-defined for arbitrary `n` (not just spot-checked
  for `n=1,2,3`) is exactly the kind of universally-quantified claim a test
  suite cannot establish by construction.
- Likely theorem shape: recursive function property (induction on list
  length), likely via `List.foldr`/`List.foldl` and Mathlib's existing fold
  lemmas.
- Likely files touched: new `camera_pose/TransformChain.lean`.
- Load-bearing definitions: `List RigidTransform` (or a custom inductively
  defined chain type), the fold function itself.
- Existing lemmas/theorems likely relevant: `List.foldr_cons`,
  `List.foldl_append` style lemmas from Mathlib's `List` API; OBJ-001's
  associativity.
- Expected size: medium.
- Proof engineering level: theorem decomposition (induction) then direct proof.
- Main semantic risk: must fold in the *same order* the manuscript specifies
  (L188-203's explicit ordering, matching `main.cpp:370-379`'s `cam_to_world
  = cam_to_world.compose(p)` left-to-right accumulation) — a reversed-fold
  bug here would be a textbook silent wrong-composition-order error, exactly
  the kind of thing the mutation-test differential strategy
  (`project-orientation.md`) is designed to catch.
- Main proof risk: low to medium — standard list-induction once the fold
  direction is pinned down correctly.
- Suggested first slice: prove well-definedness/associativity-of-regrouping
  for `n=2` and `n=3` explicitly as named lemmas before attempting the
  general induction — gives early Lean-checked subgoals per the
  Hard-Obligation Splitting discipline, and directly produces the `n=2,3`
  fixtures the differential-validation plan already calls for.
- Should this become `/laps-start`: after OBJ-001.
- Priority: high (explicitly named twice by the user — general chains and
  mounting offsets — and a genuinely novel, non-trivial generalization, not
  a restatement of OBJ-001).

### OBJ-006: Entrance pupil displacement

- Plain-English claim: the fixed entrance-pupil translation
  `A(I, (0,0,d))` and `-90°` axis-realignment `A(rot_x(-90°), 0)`
  (manuscript L139-144, 170-177; `main.cpp:456-462`), appended once at the
  tail of the per-transform chain (not per transform), compose correctly
  with the chain regardless of chain length or the specific `d` value
  (including `d=0` and `d<0`, per AMB-CP-05) — and that this composition
  order is preserved correctly through `M1 = (M1⁻¹)⁻¹` (i.e., inversion
  doesn't accidentally reorder the fixed tail relative to the variable
  chain).
- Why it matters: directly answers the user's "entrance pupil displacement"
  interest; also the objective most exposed to the frame-confusion risk
  flagged in AMB-CP-05 (translating `d` in the wrong frame).
- Likely theorem shape: equality (a specific composed-form identity).
- Likely files touched: new `camera_pose/CameraPoseManuscript.lean`
  (integration layer, per `module-topology.md` — this objective is the first
  one that is OpenTrackIO/manuscript-specific rather than generically reusable).
- Load-bearing definitions: OBJ-005's chain type plus the two fixed constant
  transforms.
- Existing lemmas/theorems likely relevant: OBJ-001 (two-sided inverse),
  OBJ-005 (chain composition).
- Expected size: small to medium.
- Proof engineering level: direct proof.
- Main semantic risk: AMB-CP-05 (frame of application for `d`) — must be
  stated explicitly in the theorem's semantic-contract entry, not left
  implicit.
- Main proof risk: low, given OBJ-001/005.
- Suggested first slice: n/a (small enough for one slice, but should not be
  attempted before OBJ-005 exists).
- Should this become `/laps-start`: after OBJ-005.
- Priority: medium.

### OBJ-007: World-to-camera / camera-to-world consistency (`M1 = (M1⁻¹)⁻¹`)

- Plain-English claim: the manuscript's stated derivation of `M1` from
  `M1⁻¹` via `R̂ = Rᵀ`, `t̂ = -Rᵀ·t` (L205-226) is exactly what OBJ-001's
  generic `inverted` operation produces — i.e., `M1` is *not* a second,
  independently-asserted formula that happens to agree with the inverse; it
  **is** the inverse, provably.
- Why it matters: directly answers the user's "world-to-camera and
  camera-to-world consistency" interest. This is close to a free corollary
  of OBJ-001 (apply `inverted` once) rather than new mathematical content —
  its value is largely confirmatory: it is exactly the kind of "local
  theorems compose correctly" check that LAPS's Diagnostic Residual
  Discipline says to watch for (if this does *not* fall out cleanly from
  OBJ-001's `inverted`, that is itself a signal something is modeled wrong,
  not a cue to add a patching hypothesis).
- Likely theorem shape: equality, essentially `rfl`-adjacent once OBJ-001 is
  in place and the manuscript's `M1`/`M1⁻¹` are defined as literal
  applications of `inverted`/the forward formula respectively (rather than
  as two separately-transcribed formulas that need reconciling).
- Likely files touched: `camera_pose/CameraPoseManuscript.lean` (same file as
  OBJ-006).
- Load-bearing definitions: OBJ-001's `inverted`.
- Existing lemmas/theorems likely relevant: OBJ-001 directly.
- Expected size: small.
- Proof engineering level: direct proof (likely trivial given correct
  definitions — if it is *not* trivial, that is itself diagnostic evidence
  per LAPS's composition-as-semantic-diagnostic guidance, worth flagging
  rather than brute-forcing).
- Main semantic risk: none identified beyond "define `M1` as a derived
  quantity, not a separately-asserted one" — getting this modeling choice
  right is what makes the theorem meaningful rather than vacuous.
- Main proof risk: low.
- Suggested first slice: fold into OBJ-006's slice (same file, cheap
  addition) rather than its own slice.
- Should this become `/laps-start`: after OBJ-001 (and naturally alongside
  OBJ-006).
- Priority: low-to-medium as a standalone slice (high conceptual importance,
  but mechanically nearly free once OBJ-001 exists — a
  `formal-completeness-only`-adjacent slice on its own, so bundle it rather
  than scheduling it separately).

## Theorem Dependency Map

```
OBJ-001 (rigid-transform group laws)
   │
   ├──> OBJ-002 (orthogonality/handedness preservation)   [same slice as OBJ-001]
   │
   ├──> OBJ-003 (quaternion ↔ matrix equivalence)
   │        │
   │        └──> OBJ-004 (pan/tilt/roll composition order)
   │
   ├──> OBJ-005 (arbitrary-length chains, incl. mounting offsets)
   │        │
   │        └──> OBJ-006 (entrance pupil displacement)
   │                 │
   │                 └──> OBJ-007 (M1 = (M1⁻¹)⁻¹ consistency)   [bundled with OBJ-006]
   │
   └──> OBJ-007 also only needs OBJ-001 directly (shown both ways: OBJ-007 is
        cheapest right after OBJ-001, but most naturally *written* alongside
        OBJ-006 since both live in the same manuscript-specific file)
```

Everything depends on OBJ-001. OBJ-003 and OBJ-005 are independent of each
other and could proceed in either order or in parallel once OBJ-001/002
exist; OBJ-003 is recommended first for research-value reasons (explicitly
named by the user, largest Mathlib gap), not a hard dependency ordering.

## Phased Roadmap

- **Phase 0 (foundations, Stage 1 of the Algorithm Validation Ladder — toy/spec)**:
  OBJ-001 + OBJ-002, one slice, matrix representation only.
- **Phase 1 (headline result)**: OBJ-003, likely 2+ slices
  (single-axis, then general-axis, per its own suggested first slice).
- **Phase 2 (manuscript-specific confirmation)**: OBJ-004.
- **Phase 3 (generalization)**: OBJ-005, likely 2 slices (`n=2,3` named
  lemmas, then general induction).
- **Phase 4 (manuscript integration)**: OBJ-006 + OBJ-007 bundled, one slice.
- **Phase 5 (Stage 3 of the Algorithm Validation Ladder, if pursued)**:
  production-port fidelity against the real `algebra.h`/`main.cpp`
  (`port-audit.md`), mutation-test counterexamples, and the differential
  fixtures described in `project-orientation.md`. Explicitly a later phase,
  not bundled into Phase 0 — per the Ladder's own rule ("stop before Stage 3
  if AI cannot prove Stage 2").

## Next-Slice Uncertainty Check (for the recommended first objective)

```
Principal unresolved uncertainty: whether this repository's established
plain-ℝ-tuple, ring/field_simp-closure proof style (chosen for polynomial
distortion identities) transfers to a genuinely group-theoretic domain
(SO(3)/quaternions), or whether Mathlib's Matrix/QuaternionAlgebra types are
the better foundation here — this is AMB-CP-03/04, and it is unresolved
precisely because no camera-pose Lean code has been written yet to test it
against.

Expected information gained by this slice: proving OBJ-001's group laws
under both candidate representations' answer (even just attempting the
matrix-only version, as the suggested first slice proposes) will directly
answer whether the chosen representation makes associativity/inverse proofs
clean or awkward — the single most load-bearing modeling decision for every
later objective in this register.
```

Classification: **high-value** — this slice directly reduces the principal
unresolved uncertainty (representation choice), not merely formal
completeness.

## Recommended First Objective

- Objective: **OBJ-001** (rigid-transform group laws), scoped to the matrix
  representation first, bundled with OBJ-002 (orthogonality/handedness
  preservation) as a second theorem in the same file/slice.
- Reason: foundational (everything else depends on it), smallest possible
  first slice that still produces a meaningful, non-trivial, Lean-checked
  result, and it is the slice that answers the single biggest open modeling
  question (AMB-CP-03/04) through direct experience rather than speculation
  — exactly the kind of "high-value" slice the Next-Slice Uncertainty Check
  above identifies, and squarely Stage 1 (toy/spec) of the Algorithm
  Validation Ladder.
- Smallest useful first slice: `compose` associativity and `inverted` as a
  two-sided inverse, for the matrix representation, under an explicit
  `IsRotation R` (orthogonal, det = 1) hypothesis on each rotation component
  — plus OBJ-002's closure theorem in the same file.
- Human decision needed: **authorize OBJ-001 as the first `/laps-start`
  objective**, and indicate a preference (or explicitly delegate the choice)
  on AMB-CP-03 (type-level vs. predicate-level invariant placement) and
  AMB-CP-04 (Mathlib types vs. project-local structures) — both will be
  formally decided and justified at that session's Lean-Way Model Pass /
  Stop 1, but a stated preference now would save a round-trip.

### Proposed First Capsule (preview only — not a frozen Stop-1 artifact; requires authorization before `/laps-start` creates the real `proof-capsule.md`)

This is a preview of what the Stop-1 capsule would contain, to support the
user's request for "a proposed first proof capsule with clear acceptance
criteria" during this discovery pass — presented in prose, not as the actual
durable artifact, per `/laps-orient`'s forbidden-work rule against creating
`proof-capsule.md` for a specific theorem before authorization.

- **Working theorem names**: `rigidTransform_compose_assoc`,
  `rigidTransform_inverted_left_inv`, `rigidTransform_inverted_right_inv`
  (or a combined `IsLawfulInverse` statement), `rotation_compose_closed`
  (OBJ-002).
- **Intended claim**: for all `R₁ R₂ R₃ : Matrix (Fin 3) (Fin 3) ℝ` and
  `t₁ t₂ t₃ : Fin 3 → ℝ` satisfying `IsRotation`, composing
  `A(R₃,t₃) ∘ (A(R₂,t₂) ∘ A(R₁,t₁))` equals `(A(R₃,t₃) ∘ A(R₂,t₂)) ∘
  A(R₁,t₁)` under the manuscript's stated composition formula (L130-133);
  and `A(R,t)⁻¹ ∘ A(R,t) = A(R,t) ∘ A(R,t)⁻¹ = id` under the manuscript's
  stated inversion formula (L121), given `IsRotation R`.
- **Load-bearing definitions trusted as given**: the manuscript's own
  composition formula (L130-133: `A(R₂,t₂)∘A(R₁,t₁) = A(R₂·R₁, R₂·t₁+t₂)`)
  and inversion formula (L121: `A⁻¹(R,t) = A(Rᵀ, -Rᵀ·t)`) are taken as the
  *definitions* to verify algebraic consequences of — this slice does not
  re-derive them from first principles (e.g. from "rotation matrices are
  orthogonal"), it takes them as given per the manuscript and proves the
  group laws follow.
- **Allowed changes**: introducing the `IsRotation` predicate (or subtype,
  per AMB-CP-03's resolution) and the `RigidTransform` structure as new
  project-local definitions.
- **Forbidden changes**: altering the manuscript's stated composition/
  inversion formulas; importing `Matrix`/`Quaternion` silently without
  recording the AMB-CP-04 decision in `statement-audit.md` first.
- **Anti-vacuity witness**: `R₁ = R₂ = R₃ = I` (identity rotation, trivially
  satisfies `IsRotation`), `t₁,t₂,t₃` distinct nonzero vectors — confirms the
  associativity statement is non-vacuous for translations even before
  rotation is exercised; a second witness with `R = rot_z(90°)` (which is
  `≠ I`, confirming `IsRotation` is not accidentally forcing `R = I`) and
  nonzero `t` for the inverse theorem.
- **Acceptance criteria**:
  1. `lake env lean camera_pose/RigidTransform.lean` succeeds with no
     `sorry`/`admit`/unauthorized `axiom`, per Non-Negotiable Rule 3.
  2. Both theorems' hypotheses are satisfied by the concrete anti-vacuity
     witnesses above, checked by a `#check`/`example` instance in the same
     file (not just asserted in prose).
  3. Proof Review (Stop 4) confirms `IsRotation` is not defined in a way
     that makes it equivalent to `True` or that silently forces `R = I`.
  4. The numeric differential cross-check (one worked example from
     `examples/07.png`'s transform values, or a fresh simple case) matches
     `algebra.h`'s actual `pose::compose`/`pose::inverted` output to float
     precision, recorded per the Differential Validation Strategy in
     `project-orientation.md`.
  5. `module-topology.md`'s MODULE TOPOLOGY CHECK is re-run (not just
     carried over from this orientation pass) before `RigidTransform.lean`
     is created.
- **Verification fit**: already covered by `project-orientation.md`'s
  VERIFICATION FIT CHECK (verdict: use Lean, Stage 1).
