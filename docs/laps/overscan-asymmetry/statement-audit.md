# Statement Audit: `overscan-asymmetry`

## Theorem 1 — `fov_overscan_literal_matches_self_consistent`

- **Weak statement?** No — unconditional equality, not an inequality or
  existential weakening.
- **Proxy property?** No — both sides are transcribed directly from the
  spec PDF (`fovOverscanCoord_literal` from Eq 15's literal text,
  `fovOverscanCoord_selfConsistent` from Eq 10's established convention,
  both re-verified against the primary source
  `docs/OpenLensIO_v1-0-1.pdf` pages 6-7 in this investigation's §1-3).
- **Vacuity?** No — the hypotheses `h, h'` are satisfiable (e.g. all-zero
  denominator coefficients, per `radial_denominator_nonzero_zero_coeffs`
  already proven elsewhere), and the conclusion is a genuine, nontrivial
  equality of two definitionally-different `SensorPoint` expressions.
- **Over-strong hypotheses?** No — `h'` is necessary (required to even
  form `fovOverscanCoord_literal`'s domain argument) and mirrors exactly
  what `fov_undistort_eq` already requires for the analogous no-overscan
  theorem; no additional hypothesis (e.g. `Ω' ≠ 0`, `Ω' > 0`) is added
  because none is needed — the identity holds even at the degenerate
  `Ω'=0` case (both sides evaluate to the same thing via `1/0=0`), and
  physical meaningfulness of `Ω'` is the caller's concern, not this
  theorem's.
- **Theorem laundering?** No — this does not smuggle the conclusion in as
  a hypothesis; the only inputs are the raw coordinate data and
  denominator-nonzero evidence, exactly mirroring `fov_undistort_eq`.
- **Test-shaped?** No — fully universally quantified over `k, p, Ω',
  ε'_d, ΔC, ΔP`.
- **Implementation-artifact conclusion?** No — pure algebraic consequence
  of the spec's own stated Eq (13) relation, same status as
  `distortion_center_translation_commutes` which it directly extends.
- **Scope check**: does NOT claim anything about Eq (8) vs Eq (15) (a
  different comparison, not attempted — see `ambiguity-register.md`), does
  NOT claim `Ω = Ω'` (the opposite — see investigation doc finding (b)),
  and does NOT address Appendix A.1's domain question (that's Theorem 2).

**Verdict**: passes audit.

## Theorem 2 — `naive_domain_undercovers_witness`

- **Weak statement?** Deliberately scoped as a concrete existence witness,
  not a universal "the naive procedure always undercovers" claim — see
  `ambiguity-register.md` for why the universal form was excluded (not a
  weakness, a scoping decision recorded up front).
- **Proxy property?** No — `a` is literally a corner of the unshifted
  domain `[-2,2]×[-1,1]` (i.e., `Rect_d` with `w=4,h=2`), `b` is literally
  a corner of the correctly-`ΔP`-shifted domain `[-3,1]×[-1,1]` (same
  rectangle shifted by `ΔP=(1,0)`), both representing genuine instances of
  the real geometric sets at stake, not simplified stand-ins.
- **Vacuity?** No — `12 < 33` is a real, checkable fact, not `0<0` or
  similar; `ha, hb` are genuinely satisfiable (denominator `=1≠0` for `k2=
  k4=k6=0`, independent of `r`).
- **Over-strong hypotheses?** N/A — no hypotheses beyond the existence of
  `ha, hb`, which are themselves trivially discharged, not assumed.
- **Theorem laundering?** No — `a, b, k, p` are concrete literals, not
  disguised restatements of the conclusion.
- **Test-shaped assumption?** Yes, deliberately — this is intentionally a
  single concrete instance (see scope note above), not claimed to be
  anything more. Flagged here explicitly so the limitation is never
  mistaken for an oversight when the theorem is read later.
- **Implementation-artifact conclusion?** No — `undistortPoint` is the
  spec's own Eq (16)/(17) model, not an implementation detail.
- **Does this prove what finding (c) needs?** Yes, at the scope recorded:
  it shows the naive domain's sampled extremum (`a`, one of its corners)
  does NOT bound the correct domain's corresponding point (`b`) — i.e. "the
  naive domain, sampled the way an implementer naturally would (corners),
  understates the true required extent." It does not prove the *converse*
  direction is impossible, nor that `a` is literally the naive domain's
  supremum (though by the symmetry argument in the investigation doc §2,
  it is, for this radially-symmetric `k`).

**Verdict**: passes audit, with the scope limitation explicitly recorded
(matches the proof plan's intentional exclusion, not an oversight).

## Theorem 3 — `naive_domain_undercovers_entire_rectangle`

- **Weak statement?** No — this is the *stronger* replacement concern
  Theorem 2's own audit flagged ("it does not prove ... that `a` is
  literally the naive domain's supremum"): Theorem 3 closes exactly that
  gap with a genuine universal (`∀ q`) statement, not a second witness.
- **Proxy property?** No — `|q.x|≤2 ∧ |q.y|≤1` is literally the naive
  rectangle `[-2,2]×[-1,1]` (same rectangle `a` was a corner of in
  Theorem 2), not a simplified stand-in.
- **Vacuity?** No — the hypothesis set (`|q.x|≤2`, `|q.y|≤1`, any
  `denominatorNonzero` evidence) is satisfiable by a continuum of points
  (not just `a`), and the conclusion (`<` against `b`'s value) is a
  genuine, nontrivial, and — per the audit's Finding 2 — *tight* bound
  (the proof's internal `≤12` step is exactly attained at `q=a`, not a
  loose safety margin).
- **Over-strong hypotheses?** No — `|q.x|≤2 ∧ |q.y|≤1` is exactly the
  naive domain being characterized, not a narrower restriction of it.
- **Theorem laundering?** No — does not smuggle the conclusion into a
  hypothesis; `q`, `hq` are fully general over the stated domain.
- **Test-shaped?** No — this is precisely what distinguishes it from
  Theorem 2: fully universal over the domain, not a finite sample.
- **Does it make Theorem 2 redundant?** No — Theorem 2 remains the
  original, simpler, and historically-first witness (preserved unmodified,
  per instructions); Theorem 3 is additive evidence, not a replacement.
  Both stay in the file side by side.
- **Scope check**: does not claim anything about points *outside* the
  stated rectangle, does not claim the bound is tight for any `k,p` other
  than the fixed ones reused from Theorem 2, and does not address the
  Appendix A.1 ΔC/ΔP-confound question (that is handled separately in the
  investigation doc's audit section, not by this theorem).

**Verdict**: passes audit.
