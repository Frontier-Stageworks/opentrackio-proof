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
