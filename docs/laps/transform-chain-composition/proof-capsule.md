# Proof Capsule — Arbitrary-Length Transform-Chain Composition (OBJ-005)

Slug: `transform-chain-composition`. Parent: `camera-pose-orientation`
(OBJ-005; absorbs the "tracker-to-camera mounting offset" interest per
AMB-CP-06). Date: 2026-12-22. Builds on `rigid-transform-group-laws`
(commit `6dc0a70`) without modifying it.

## Source Claim (plain English)

OpenTrackIO permits any number `n` of chained transforms (manuscript
L188-203); `main.cpp` accumulates them left-to-right via repeated
`cam_to_world.compose(p)`. For this to be a meaningful, trustworthy
operation at arbitrary length — not just the `n=1` case OBJ-001 covers —
three things must hold for *every* length and *every* (possibly
noncommuting) sequence of transforms: (1) the chain's composed transform,
applied to a point, equals sequentially applying each individual transform
in the manuscript's stated order; (2) splitting or regrouping a chain
anywhere does not change the result (order-preserving associativity at
arbitrary length); (3) this is genuinely order-*sensitive* — reversing the
chain, or accumulating it incorrectly, produces a measurably different
result whenever the rotations involved don't commute. A "tracker-to-camera
mounting offset" is simply one more list entry in this same chain, closest
to the camera-local end.

## Formal Statement (target shape)

```lean
-- in camera_pose/TransformChain.lean, after packaging the Group instance:

theorem chainApply (l : List RigidTransform) (v : Fin 3 → ℝ) :
    l.prod.apply v = l.foldr (fun p w => p.apply w) v

theorem chain_split (l1 l2 : List RigidTransform) :
    (l1 ++ l2).prod = l1.prod * l2.prod
    -- := List.prod_append, cited not reproved; recorded as the slice's
    -- "well-definedness at arbitrary length" theorem

-- Order-sensitivity / noncommutativity witnesses (concrete, this slice's
-- own new content, not cited from Mathlib):

theorem compose_not_comm_witness :
    ∃ p1 p2 : RigidTransform, p1.compose p2 ≠ p2.compose p1

theorem rotated_translation_witness :
    ∃ (p1 p2 : RigidTransform),
      p1.compose p2 ≠ ⟨p2.rot * p1.rot, p1.trans + p2.trans⟩
    -- distinguishes correct compose (rotates p2's translation through
    -- p1's frame) from a plausible-but-wrong "unrotated sum" variant

theorem chain_reversal_witness :
    ∃ l : List RigidTransform, l.prod ≠ l.reverse.prod
```

Exact lemma names/shapes may be refined during Stop 3 micro-proof execution
(per ordinary Lean-Proof Micro Discipline); the claims above are frozen.

## Objects and Parameters

- `TransformChain := List RigidTransform` (type alias, not a new structure
  — a chain has no invariant beyond "its elements are valid
  `RigidTransform`s," already enforced by OBJ-001).
- The `Group RigidTransform` instance (new, this slice, in
  `TransformChain.lean` — not in `RigidTransform.lean`).
- No new typeclass assumptions beyond `Group`, already satisfiable.

## Hypotheses

None beyond typing, for the main chain-composition theorems (same reasoning
as OBJ-001 — validity is type-carried). The witness theorems are
existentials with no hypotheses; their content is in the witness itself.

## Load-Bearing Definitions (this slice)

| Definition | Source | Intended meaning | Invariants |
|---|---|---|---|
| `Group RigidTransform` instance | new, packages OBJ-001's theorems | the rigid-transform affine group | none new — repackages existing proofs |
| `TransformChain` | new, type alias | an ordered, arbitrary-length list of mounting/tracking transforms | none beyond element validity |

## Allowed Changes

- New file `camera_pose/TransformChain.lean`: `Mul`/`One`/`Inv` instances,
  `Group RigidTransform` instance, `compose_id`/`id_compose` lemmas (needed
  prerequisites for the `Group` instance, proved here, not retrofitted into
  `RigidTransform.lean`), `TransformChain` alias, `chainApply`,
  `chain_split`, and the three witness theorems above.
- New `lakefile.toml` target `TransformChain`, `srcDir = "camera_pose"`,
  added to `defaultTargets`.
- Citing `List.prod_cons`/`List.prod_append`/`List.prod_nil` directly
  rather than reproving them.

## Forbidden Changes

- Editing `camera_pose/RigidTransform.lean` (the reviewed OBJ-001/002
  milestone) or any of the four existing proof projects.
- Introducing `Multiset.prod` or any commutativity assumption on
  `RigidTransform` — would silently misrepresent the order-sensitive
  domain this slice exists to get right (see Lean-Way Model Pass).
- Beginning OBJ-003/004/006/007 work.
- `sorry`, `admit`, unauthorized `axiom`, `unsafe`, `partial`.

## Semantic / Modeling Risk Flags

- Risk: accidentally proving the witness theorems' existentials with a
  *degenerate* witness (e.g. both `RigidTransform`s equal to identity,
  making the "≠" vacuously about to fail, forcing a non-identity choice) —
  guarded by the anti-vacuity audit below, which requires concrete nonzero
  rotation/translation values, not placeholders.
- Risk: `List.prod`'s ordering convention not matching the manuscript's
  own L188-203 ordering — resolved explicitly in `statement-audit.md` by
  direct comparison (first list element = outermost/applied-last,
  consistent with both the manuscript's formula and `main.cpp`'s
  accumulation, independently re-derived in this capsule, not assumed).

## Anti-Vacuity Audit

1. Concrete witnesses: `compose_not_comm_witness` needs two genuinely
   noncommuting rotations (e.g. 90°-about-z and 90°-about-x) — their
   noncommutativity itself must be checked, not assumed.
   `rotated_translation_witness` needs a nontrivial rotation `R ≠ I` and a
   translation `t2` not fixed by `R` (e.g. `R·t2 ≠ t2`). `chain_reversal_
   witness` needs a 2-or-3-element list built from the same noncommuting
   witnesses.
2. No hypothesis implies `False` (none present in the main theorems; the
   witness theorems' existentials are themselves the content being
   checked).
3. Conclusion not trivially `True`: all are explicit inequalities or
   equalities between distinct, computed `RigidTransform`/function values.
4. Not applicable: no positivity/nonzero side conditions in this family
   beyond what OBJ-001 already discharged.

## Proof Engineering Level

Theorem decomposition (most content cited from Mathlib's `List.prod` API)
→ proving fixed theorems (the genuinely new semantic-bridge and witness
theorems).

## Task Size

Medium — one proof domain (chain composition over an already-established
group) plus one mutation-test witness family, both explicitly within
LAPS's Medium definition.

## File Policy (Module Topology Gate)

- Create new file: yes — `camera_pose/TransformChain.lean`.
- Edit existing file: `lakefile.toml` only (new target + `defaultTargets`
  entry).
- Forbidden files: `camera_pose/RigidTransform.lean`; any file under the
  four protected existing proof projects; any OBJ-003/004/006/007 file.
