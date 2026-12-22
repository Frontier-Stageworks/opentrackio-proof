# Statement Audit: `manuscript_principal_point_formula_matches_corrected`

## Statement under audit

```lean
theorem manuscript_principal_point_formula_matches_corrected
    (a b c : ℝ) (hb : b ≠ 0) :
    a * (c / b - 1 / 2) = (a / b) * (c - b / 2) := by
  field_simp
  ring
```

## Checklist

- **Weak statement?** No — it's an unconditional equality (strongest
  possible form: `=`, not `≤` or an existential), for all real `a, c` and
  all nonzero `b`.
- **Proxy property?** No — the left side is transcribed verbatim from the
  manuscript's actual written formula (tex:917-928: `s_x = a_x(c̄_x/b_x -
  1/2)`), and the right side is transcribed verbatim from
  `PrincipalPointConversion.lean`'s actual proven conclusion shape
  (`ΔPx = (w/w_shader)*(cx - w_shader/2)`). Neither side was simplified,
  generalized, or reshaped before comparison — that would defeat the
  purpose (a transcription-fidelity check specifically needs the *as-written*
  shapes).
- **Vacuity?** No — `b ≠ 0` is satisfiable (e.g. `b=1`), and the equality is
  a genuine, nontrivial algebraic fact (not `0=0` or similar); confirmed by
  the concrete numeric instantiation in Phase 1 (`a=24, b=4096, c=2100` →
  both sides `≈0.304688`).
- **Over-strong hypotheses?** No — `b ≠ 0` is necessary (the LHS has `c/b`,
  undefined at `b=0`) and sufficient (no other hypothesis is used).
- **Unused hypotheses?** `hb` is used by `field_simp` to clear the division;
  not unused.
- **Theorem laundering?** No — this does not restate
  `principal_point_conversion_necessary`'s hypotheses or conclusion as a
  *hypothesis* of this theorem; it independently derives a pure algebraic
  fact about two formula shapes, matched against that theorem's conclusion
  only in the capsule's prose (not inside the Lean statement itself, which
  has no dependency on that file).
- **Test-shaped assumption?** No — no numeric literals are substituted for
  `a, b, c`; they are universally quantified reals.
- **Implementation-artifact conclusion?** No — nothing here encodes a
  representation detail (e.g. `float` rounding, a specific data structure);
  it is pure field arithmetic.
- **Unreadable specification?** No — both sides are short, and the
  correspondence to the manuscript/theorem is spelled out in the capsule
  and in a comment at the theorem site.

## Scope check

This theorem does **not** prove:
- that the manuscript's conversion is the physically correct one in
  general (that's `PrincipalPointConversion.lean`'s job, already done, not
  reopened here);
- that `lens.cpp` or any other code consumes this formula correctly (no
  code is touched by this capsule);
- anything about the tangential conversion (separate, already-closed
  question — see `docs/tangential-units-cross-check.md`).

It proves exactly one thing: the two specific written expressions are
algebraically identical for `b ≠ 0`. That is the intended and sufficient
scope per `docs/otrk-math-remaining-findings-plan.md`'s Finding 2 disposition.

## Verdict

Statement passes audit. No ambiguity found that would require a stop.
