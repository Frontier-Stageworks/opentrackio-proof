# Proof Review: `overscan-asymmetry`

## Theorem 1 — `fov_overscan_literal_matches_self_consistent`

**Final statement**: see `investigations/overscan_asymmetry/OverscanAsymmetry.lean`.

**Matches original intent?** Yes. Intent (per `proof-capsule.md`): show
Eq (15) as literally printed equals Eq (15) in Eq (10)'s own convention,
given Eq (13). The compiled theorem is exactly that, with exactly the
`denominatorNonzero` hypotheses `fov_undistort_eq` requires for the
analogous no-overscan case — no weakening, no extra unneeded hypothesis
(confirmed: no `Ω' ≠ 0` hypothesis was added, and none was needed).

**Helper lemma review**: `undistortPoint_congr'` is a verbatim restatement
of `FovModel.lean`'s private helper of the same shape, necessitated purely
by Lean's privacy rules, not by any difference in mathematical content.
Local (`private`), not exported, matches the Local-First Rule.

## Theorem 2 — `naive_domain_undercovers_witness`

**Final statement**: see `investigations/overscan_asymmetry/OverscanAsymmetry.lean`.

**Matches original intent?** Yes, at the scope recorded in
`statement-audit.md`: a concrete witness, not a universal claim. The
compiled theorem's numbers (`12 < 33`) match the hand-computed values in
`proof-capsule.md` exactly — no surprises during implementation.

**Audit re-check post-proof**: confirms `statement-audit.md`'s analysis —
the proof does not special-case beyond the four fixed values, does not
assume anything beyond what's stated, and resolves cleanly via
`Real.sq_sqrt` without needing a fallback approach.

## Diagnostics check

- `lake build OverscanAsymmetry`: clean, no warnings.
- `lake build` (whole project): clean, `8413` jobs (up from `8411`), no new
  warnings introduced.
- No `sorry`, `admit`, or suppressed-warning directives in
  `investigations/overscan_asymmetry/OverscanAsymmetry.lean`.
- Axiom check (both theorems): `[propext, Classical.choice, Quot.sound]`
  only.

## Scope confirmation

- No existing `.lean` file edited (`openlensio_semantics/*` untouched —
  confirmed via `git status`).
- `docs/specification-questions.md` not modified; SQ-OL-02 status unchanged.
- No upstream/reference file (`reference/opentrackio/...`) modified.
- `lakefile.toml` touched only to add the new, separate
  `[[lean_lib]] name = "OverscanAsymmetry"` target and its `defaultTargets`
  entry.

## Verdict

Both theorems accepted. No proof churn, no ambiguity pressure, matches
intent, passes audit, builds clean, scope respected.
