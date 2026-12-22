# Proof Plan: `manuscript_principal_point_formula_matches_corrected`

## Goal shape

A single unconditional equality over `ℝ`, with one nonzero-denominator
hypothesis: `a * (c/b - 1/2) = (a/b) * (c - b/2)` given `b ≠ 0`.

## Opening move

`field_simp` to clear the two divisions (`c/b` on the left, `a/b` on the
right), turning the goal into a polynomial equality with no division.

## Why the opening move matches the theorem

The only obstacle to a pure `ring` closure is the presence of division by
`b`; `field_simp` is the standard, minimal-footprint way to clear exactly
that obstacle given `hb : b ≠ 0`, without introducing any case split or
auxiliary structure.

## Expected hard step

None expected — after `field_simp`, both sides reduce to the same degree-2
polynomial in `a, b, c` (expand: LHS `= a*c - a*b/2`, scaled appropriately
by `field_simp`'s normal form; RHS same), closable by `ring`.

## Helper lemmas

None. This is explicitly a single-step algebraic identity — no helper
lemma has independent reuse value here (see `ambiguity-register.md` item 2
for why `PrincipalPointConversion.lean` itself is not imported as a
"helper").

## Definitions to unfold

None — no custom definitions appear in the statement.

## Theorem-discovery approach

Not applicable — no Mathlib lemma search needed; `field_simp`/`ring` is
standard closing automation for field identities, used elsewhere in this
repository's own proof suite for the same purpose (e.g.
`PrincipalPointConversion.lean`'s own proof uses `field_simp` similarly).

## Automation budget

- `field_simp [hb]`: once, to clear division.
- `ring`: once, to close the resulting polynomial identity.
No other tactics anticipated or permitted beyond these two.

## Algebra/arithmetic plan

Fully closed by the two tactics above; no `nlinarith`/`linarith`/`omega`
needed since this is an identity, not an inequality or arithmetic bound.

## Modeling plan

None — no definitions are part of this slice.

## Validation-predicate plan

Not applicable.

## Decoder-soundness plan

Not applicable.

## Executable contract plan

Not applicable — the companion numeric illustration was already produced in
Phase 1 as plain arithmetic (not an executable Lean artifact); no new
executable packaging is planned for this capsule.

## File and build placement

- New file: `investigations/otrk_manuscript_cross_check/PrincipalPointIdentity.lean`
  (new top-level directory, not under `opencv_opentrackio_proofs/`, so it
  cannot be mistaken for part of the audited proof suite).
- New `[[lean_lib]]` target `OtrkManuscriptPrincipalPointIdentity` in
  `lakefile.toml`, `srcDir = "investigations/otrk_manuscript_cross_check"`,
  appended after the existing targets, with its name appended to
  `defaultTargets` per that file's own documented convention.
- Lean check command: `lake build OtrkManuscriptPrincipalPointIdentity`.
