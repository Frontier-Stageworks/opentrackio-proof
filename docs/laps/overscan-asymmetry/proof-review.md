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

## Theorem 3 — `naive_domain_undercovers_entire_rectangle`

**Final statement**: see `investigations/overscan_asymmetry/OverscanAsymmetry.lean`.

**Matches original intent?** Yes. Intent (per the follow-up `laps-start`
dispatch, itself derived from `audit-report.md` Finding 2): prove the
witness `b` exceeds every point of the entire naive rectangle, not merely
corner `a`. The compiled theorem is exactly that — `∀ q` with the rectangle
membership hypotheses, strict inequality against the *same* `b` reused
unmodified from Theorem 2.

**Helper lemma review**: no named helpers promoted — `hrq`/`hrb` are local
`have`s restating the same `Real.sq_sqrt` technique Theorem 2 already used,
now applied symbolically; no reuse value beyond this one proof (per
`ambiguity-register.md` item 6).

**Proof-strength note**: the internal bound (`≤12` after simplification) is
*tight*, not a loose safety margin — attained exactly at `q=a=(2,1)`,
consistent with `audit-report.md` Finding 2's independent hand-derivation.
This was verified by inspection of the `nlinarith` certificate's boundary
behavior, not merely assumed.

**Diagnostics check**:
- `lake build OverscanAsymmetry`: clean, no warnings.
- `lake build` (whole project): clean, `8413` jobs, unchanged from before
  this addition.
- `git diff --stat`: `48 insertions(+)`, `0 deletions` — confirms
  `fov_overscan_literal_matches_self_consistent` and
  `naive_domain_undercovers_witness` are untouched.
- No `sorry`, `admit`, or suppressed-warning directives.
- Axiom check: `[propext, Classical.choice, Quot.sound]` only.

## Scope confirmation (updated)

- No existing `.lean` file edited (`openlensio_semantics/*` untouched, and
  — newly confirmed for this addition — `naive_domain_undercovers_witness`
  and `fov_overscan_literal_matches_self_consistent` themselves also
  untouched, byte-for-byte).
- `docs/specification-questions.md` not modified; SQ-OL-02 status still
  unchanged.
- No upstream/reference file modified.
- `lakefile.toml` **not** touched for Theorem 3 — the `OverscanAsymmetry`
  target was already registered.

## Theorems 4-6 — `aspectPreservingOverscan`, `naive_rectangle_axis_bounds`, `correct_rectangle_axis_bounds`, `aspect_preserving_overscan_factors_exact`

**Final statements**: see `investigations/overscan_asymmetry/OverscanAsymmetry.lean`.

**Matches original intent?** Yes. Intent (per the second follow-up
`laps-start` dispatch): extend the x-only work to the y-axis and compute
the exact Eq (23)/(24) overscan factor for the existing worked example.
The compiled theorems are exactly that — whole-rectangle bounds for both
axes on both rectangles, then exact equalities `=12,=6,=33,=11` at the
known points `a`, `b`, combined with the formula to give `=6` and `=16.5`
exactly, matching the independently hand-derived target values supplied in
the dispatch (cross-checked again in `statement-audit.md`'s arithmetic
re-verification).

**Helper lemma review**: no named helpers promoted — same Local-First
rationale as Theorem 3; the per-theorem `have`s (`hrq`, `h5`, `h10`, etc.)
have no reuse value beyond their own proof.

**Tactic-mechanics note worth recording**: Attempt 1's failure (`intro`
consuming `let`-bindings positionally, see `proof-run-log.md`) is a useful
reminder for any future extension of this file: theorems whose statement
opens with `let k := ...; let p := ...;` before a `∀`/`→` chain need those
`let`s named explicitly in `intro`, whereas theorems opening with `∃`
(like Theorems 2 and 3) can use `refine ⟨..., fun q ... => ?_⟩` without
this issue, since `refine` unifies through `let`s transparently. Not a
defect in the committed proof (fixed before the build was accepted) — a
process note for consistency with the file's established patterns.

**Diagnostics check**:
- `lake build OverscanAsymmetry`: clean, no warnings, second attempt.
- `lake build` (whole project): clean, `8413` jobs, unchanged.
- `git diff --stat`: `139 insertions(+)`, `0 deletions` — confirms all
  three prior theorems untouched.
- No `sorry`, `admit`, or suppressed-warning directives.
- Axiom check (all three new theorems): `[propext, Classical.choice, Quot.sound]`
  only.

## Scope confirmation (updated, Theorems 4-6)

- No existing `.lean` file edited — all three prior theorems in this file,
  and everything in `openlensio_semantics/*`, confirmed byte-for-byte
  unchanged via `git diff --stat`.
- `docs/specification-questions.md` not modified; SQ-OL-02 status still
  unchanged.
- No upstream/reference file modified.
- `lakefile.toml` not touched — target already registered.
- No new numerical test harness added (per instruction not to broaden the
  investigation) — the existing `overscan_check.py` already illustrates
  the same formula at different parameters.

## Verdict

All six theorems accepted. Theorems 1-3 preserved exactly as originally
proved; Theorems 4-6 added cleanly across 2 explainable iterations
(recorded in `proof-run-log.md`), no ambiguity pressure beyond the
documented tactic-mechanics note, matches intent exactly (including the
independently-supplied target numeric values), builds clean, scope
respected — no broadening beyond the requested exact corollary for the
existing worked example.
