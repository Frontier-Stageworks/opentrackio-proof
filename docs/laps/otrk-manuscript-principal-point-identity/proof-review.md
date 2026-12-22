# Proof Review: `manuscript_principal_point_formula_matches_corrected`

## Final statement

```lean
theorem manuscript_principal_point_formula_matches_corrected
    (a b c : ℝ) (hb : b ≠ 0) :
    a * (c / b - 1 / 2) = (a / b) * (c - b / 2) := by
  field_simp
```

## Does the theorem match the original intent?

Yes. Intent (per `proof-capsule.md`): prove the manuscript's literal written
principal-point formula (`s_x = a*(c/b-1/2)`) is algebraically identical to
`PrincipalPointConversion.lean`'s already-proven corrected conclusion shape
(`ΔPx = (a/b)*(c-b/2)`). The final statement is exactly that equality, with
exactly the hypothesis needed (`b≠0`) and no other hypothesis. Neither side
was weakened, generalized away from, or reshaped to make the proof easier.

## Helper lemma review

None used. `field_simp` is standard Mathlib automation, used with no custom
configuration beyond the local hypothesis `hb` (picked up automatically from
context).

## Audit re-check post-proof

Re-checking `statement-audit.md`'s items against the actually-compiled
proof: no change to any conclusion. The proof is a single automation call;
it does not special-case `a`, `b`, or `c`, does not assume additional
hypotheses beyond `hb`, and does not rely on any `sorry`-suppression or
unsafe construct (confirmed by `proof-run-log.md`'s axiom check).

## Diagnostics check

- `lake build PrincipalPointIdentity`: clean, no warnings.
- `lake build` (whole project): clean except one pre-existing,
  unrelated warning in `opencv_opentrackio_proofs/Pipeline/PixelIffHelpersY.lean`
  (not touched by this capsule).
- No `sorry`, `admit`, or suppressed-warning directives anywhere in
  `investigations/otrk_manuscript_cross_check/PrincipalPointIdentity.lean`.

## Scope confirmation

- No existing `.lean` file edited.
- `opencv_opentrackio_proofs/PrincipalPointConversion.lean` not imported,
  not modified.
- `docs/specification-questions.md` not modified.
- No upstream/reference file (`reference/opentrackio/...`) modified.
- `lakefile.toml` touched only to add the new, separate
  `[[lean_lib]] name = "PrincipalPointIdentity"` target and its
  `defaultTargets` entry — no existing target's configuration changed.

## Verdict

Accepted. Helper-free, single-step, matches intent, passes audit, builds
clean, scope respected.
