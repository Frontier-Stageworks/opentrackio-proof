# Ambiguity Register — Rigid-Transform Group Laws

Slug: `rigid-transform-group-laws`. Date: 2026-12-22.

This slice's ambiguities are carried in, resolved in, or surfaced in
`docs/laps/camera-pose-orientation/ambiguity-register.md` (the parent
register for the whole camera-pose research arc). This file is a pointer,
not a duplicate, per LAPS artifact discipline.

- **AMB-CP-03** (type-level vs. predicate-level invariant placement):
  resolved for the matrix representation by this slice. See
  `statement-audit.md`.
- **AMB-CP-04** (Mathlib-native vs. project-local types): resolved for the
  matrix representation by this slice. See `statement-audit.md`.
- **AMB-CP-07** (proper rotations vs. reflection-including coordinate-basis
  conversions): newly surfaced and resolved by this slice, using Mathlib's
  existing `orthogonalGroup`/`specialOrthogonalGroup` split. See
  `statement-audit.md`. Propagated back to the parent register.
- No new ambiguities beyond AMB-CP-03/04/07 were found during this slice's
  implementation. If the implementation below (Stop 3) surfaces any
  ambiguity pressure (per the Ambiguity Pressure Gate), it will be recorded
  here before continuing, not improvised past.
