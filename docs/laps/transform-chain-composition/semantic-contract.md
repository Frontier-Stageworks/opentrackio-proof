# Semantic Contract — Transform-Chain Composition

Slug: `transform-chain-composition`. Date: 2026-12-22.

## Semantic Signatures

### `Group RigidTransform` instance

- Semantic role: the algebraic structure of rigid-transform composition,
  repackaging OBJ-001's already-proved facts as a Mathlib typeclass.
- Mapping direction: n/a (structural, not a mapping).
- Exact vs. approximate: exact.
- Source / provenance: derived entirely from `rigid-transform-group-laws`'s
  already-reviewed theorems (`compose_assoc`, `inverted_compose_self`,
  `compose_inverted_self`) plus two new one-line identity lemmas proved in
  this slice.
- Normative vs. inferred: the group-axiom content is normative (restates
  OBJ-001 exactly); the *decision* to expose it as a `Group` instance
  (rather than keeping `compose`/`inverted` as bare `def`s) is this slice's
  own design choice, justified in the Lean-Way Model Pass.

### `TransformChain := List RigidTransform`

- Semantic role: an ordered sequence of rigid-body mounting/tracking
  transforms, as OpenTrackIO's transform-list field permits.
- Coordinate space / frame: frame-agnostic, same as `RigidTransform` — no
  element is tagged "world" or "camera"; only the chain's *position*
  (first = outermost, last = innermost) carries frame meaning, and that
  meaning lives in this document and `statement-audit.md`, not in the
  Lean type.
- Mapping direction / ordering convention: **first element = outermost
  (world-anchored), applied last; last element = innermost (camera-local),
  applied first** — verified against both the manuscript (L188-203) and
  `main.cpp` (L370-379) in `statement-audit.md`, not assumed.
- Exact vs. approximate: exact.
- Source / provenance: `doc/OpenTrackIO_Mathematics.tex:188-203`.

## Mandatory Compatibility Check

Performed in `statement-audit.md`: `List.prod`'s left-to-right reading
was explicitly compared against the manuscript's right-to-left `∘`-chain
reading and against `main.cpp`'s accumulation order, before any theorem was
written. All three agree. No incompatible mapping directions are equated
anywhere in this slice.

## Forward Compatibility Note (for OBJ-003)

Nothing in `TransformChain`'s definition or `chainApply`/`chain_split`'s
statements names the rotation representation (matrix vs. quaternion) —
they are stated purely in terms of the `Group RigidTransform` instance and
`RigidTransform.apply`. When OBJ-003 introduces a quaternion-based
representation and proves it isomorphic to this one as a `Group`, this
slice's theorems transport across that isomorphism automatically (standard
`MonoidHom`/`MulEquiv` transport, not a new proof) — this is the concrete
sense in which this slice is "representation-independent."
