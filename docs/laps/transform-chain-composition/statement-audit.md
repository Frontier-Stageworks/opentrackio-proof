# Statement Audit — Transform-Chain Composition

Slug: `transform-chain-composition`. Date: 2026-12-22.

## `List.prod` ordering vs. the manuscript's n-fold formula — verified, not assumed

Manuscript L188-203: `M1⁻¹ = A(I,p1)∘rot_z(ψ1)∘rot_x(θ1)∘rot_y(φ1) ∘
A(I,p2)∘... ∘ A(I,pn)∘rot_z(ψn)∘rot_x(θn)∘rot_y(φn) ∘ A(rot_x(-90°),0) ∘
A(I,(0,0,d))`, where `∘` is ordinary function composition (rightmost factor
applied first). Reading this right-to-left: the entrance-pupil translation
is applied first, then the axis realignment, then transform `n`'s
rotation+position, ..., down to transform `1`'s position applied *last*
(outermost). This means transform `1` is the world-anchored/outermost
mount and transform `n` is the innermost, closest to the camera-local
frame — the standard kinematic-chain convention (world ← base ← ... ←
end-effector).

Our `compose` (`RigidTransform.lean`) has `p2.compose p1` = "apply `p1`
first, then `p2`" = `p2 ∘ p1` in standard notation. With `Mul` defined as
`a * b := a.compose b`, `List.prod [p1,p2,...,pn] = p1 * p2 * ... * pn =
p1.compose(p2.compose(...(pn.compose 1)...))` (any valid parenthesization,
by associativity) — i.e. `pn` applied first, `p1` applied last. This
**matches** the manuscript's convention exactly: the *first* element of the
Lean list is the outermost/world-anchored transform, applied last; the
*last* element is innermost, applied first. No reversal is needed anywhere
in this slice's theorems.

Cross-checked independently against `main.cpp:370-379`'s actual
accumulation (`cam_to_world = cam_to_world.compose(p)` for each new CLI
`transform` argument, starting from identity): this produces
`transform1 * transform2 * ... * transformN` in the same left-to-right
order as the CLI arguments — the same value `List.prod` gives for the list
`[transform1, ..., transformN]`, confirming the code and the manuscript
agree with each other and with this slice's chosen convention.

## "Tracker-to-camera mounting offset" — now concretely placed (resolves AMB-CP-06 fully)

A tracker-to-camera mounting offset represents the fixed transform between
where a physical tracking sensor is attached and the camera's own
reference point — the *innermost* link in the kinematic chain, closest to
the camera-local frame, before the fixed entrance-pupil/realignment tail
(OBJ-006). Concretely: it is simply the **last** element of the
user-supplied transform list (before OBJ-006's fixed appended tail), with
no separate mathematical treatment. This slice's generic `chain_split`
theorem (`List.prod_append`) already covers inserting, prepending, or
appending any such offset at any position, for any chain length — no
additional theorem is needed specifically for "mounting offsets" beyond
this placement note.

## Mandatory compatibility check (per Semantic Contract Discipline)

The `List.prod` ordering derived above and the manuscript's own ordering
were compared explicitly (not assumed to agree because both are
"composition") before any theorem was written — this is exactly the kind
of forward/inverse-direction, composition-order ambiguity Semantic
Contract Discipline exists to catch. They agree; no `DIAGNOSTIC STOP` is
triggered.

## New Lean-idiomatic design decision not present in the orientation pass

The orientation pass's `module-topology.md` anticipated a `TransformChain`
type and a fold-based composition theorem, but did not anticipate packaging
`RigidTransform` as a genuine Mathlib `Group` instance to get this "for
free" via `List.prod`. This is recorded here as the slice's own modeling
refinement, consistent with — not contradicting — the orientation's
proposed topology (same file, same role, better-justified internals).
