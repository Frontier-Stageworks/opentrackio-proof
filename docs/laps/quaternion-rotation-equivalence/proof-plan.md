# Proof Plan (Overview) — Quaternion ↔ Rotation-Matrix Equivalence

Slug: `quaternion-rotation-equivalence`. Date: 2026-12-23.

Per the Efficiency Rule for large tasks, this is a high-level overview
only. Slice-specific tactic-level planning lives in
`first-slice-contract.md` (Slice A, the only slice currently authorized
for detailed planning).

## Overall goal shape

A correspondence/homomorphism/sign-equivalence theorem family, proved in
two stages (single-axis, then general-axis) per the Algorithm Validation
Ladder, deliberately not attempting the harder injectivity/surjectivity
families until (and unless) a concrete need justifies the additional
proof cost (`statement-audit.md`).

## Theorem-discovery approach

Mathlib-first: confirmed present and reusable — `Quaternion ℝ` (`ℍ[ℝ]`)
ring structure, `QuaternionAlgebra.mk_mul_mk` component formula, `star`
(conjugate), `NormedDivisionRing`'s `norm_mul`/`norm_inv`,
`Real.cos_two_mul`/`sin_two_mul`/`cos_add`/`sin_add`. No existing
Mathlib correspondence theorem (confirmed absent, both at orientation and
re-checked at this gate) — all correspondence-specific content is new.

## Automation budget philosophy

`noncomm_ring` for quaternion-ring-level identities (never bare `ring`,
which assumes commutativity `Quaternion ℝ` does not have); `ring` only
after reducing to plain real-number component equalities; named trig
addition/double-angle lemmas cited explicitly, not searched for blindly.

## Reusable technique (anticipated, to be confirmed at Slice A)

Continuing OBJ-001/005's established pattern: prove closure for a type-
level subtype wrapping an existing Mathlib structure (`specialOrthogonalGroup`
for matrices; `{q // ‖q‖=1}` for quaternions) using the ambient structure's
own lemmas (`Group` instance there; `norm_mul`/`norm_inv` here) rather than
reproving ring/field facts from scratch.

## Slice-by-slice planning status

- Slice A: fully planned, see `first-slice-contract.md`.
- Slices B/C/D: deliberately not planned in tactic-level detail yet, per
  the Efficiency Rule — only their theorem shapes and risks are recorded
  in `work-queue.md`.
