# Investigation: OpenLensIO Overscan Asymmetry (SQ-OL-02)

A focused investigation of `docs/specification-questions.md` SQ-OL-02
("Overscan asymmetry", status: deferred). Builds on the equation-level
re-reading already done in `docs/otrk-math-remaining-findings.md` §3; this
document goes further — independent derivation, numerical counterexamples,
and a proof plan — but still **does not change SQ-OL-02's status**, per
instructions. Two new standalone Lean theorems are proposed and built in
`investigations/overscan_asymmetry/` (see §6–§8); nothing in
`openlensio_semantics/` is modified.

---

## 1. Review of existing material

- **SQ-OL-02** (`docs/specification-questions.md`): "Equations 8 and 15 ...
  drop the ΔC and ΔP offsets asymmetrically between the two forms — one
  form includes them and the other does not, with no explanation. No
  overscan theorems are attempted in this repository until this asymmetry
  is resolved by the specification."
- **`docs/otrk-math-remaining-findings.md` §3**: re-extracted Eq (4), (8),
  (10), (15) from the primary PDF and located the asymmetry more precisely
  at Eq (15) reusing Eq (8)'s unprimed `ε_d`/explicit `−ΔP` argument form
  instead of adapting Eq (10)'s own primed `ε'_d`/no-`ΔP` convention —
  "most likely a copy/paste slip... though this investigation cannot
  confirm authorial intent." That document stopped there, by design (no
  overscan Lean work, per SQ-OL-02's existing deferral).
- **Existing Lean infrastructure** (`openlensio_semantics/DeltaSemantics.lean`,
  `ProjectionModel.lean`, `FovModel.lean`, `AngleOfView.lean`): proves the
  **no-overscan** consistency of Eq (4) and Eq (10) —
  `distortion_center_translation_commutes` (`(ε'_d+ΔP)−ΔC−ΔP = ε'_d−ΔC`)
  and `fov_undistort_eq` (building on it). Nothing here touches Eq (7),
  (8), (9), (14), (15) (the overscan equations themselves) or Appendix A.1's
  procedure (Eq 21–24) — confirming SQ-OL-02's claim that no overscan
  theorems exist yet is accurate.

This investigation reuses (imports, does not modify) `distortion_center_translation_commutes`
and the same proof pattern as `fov_undistort_eq` — the precedent for
building a new file on an existing one without touching it is already
established in this repo (`DistortionConversionCorrected.lean` imports
`DistortionConversion.lean` the same way).

## 2. Independent derivation: what "complete coverage" requires

Re-derived from scratch (not just paraphrasing the spec's own Appendix A.1,
though the conclusion agrees with it), for the **projection-matrix**
characterisation:

The real sensor covers a fixed physical rectangle of distorted-screen
coordinates `Rect_d = [−w/2,w/2]×[−h/2,h/2]` (Eq 21). For every output
pixel `ε_d ∈ Rect_d` to be fillable by resampling an undistorted render,
that render must cover at least the **image of `Rect_d` under the full
Eq (4) map**, `{ε_u : ε_u = U(ε_d−ΔC−ΔP)+ΔC+ΔP, ε_d ∈ Rect_d}` (Eq 22). The
smallest same-aspect-ratio scaling `Ω` of `Rect_d` that contains this image
is `Ω = w_Ω/w` with `w_Ω = 2·max(max|ε_u.x|, (w/h)·max|ε_u.y|)` (Eq 23–24)
— this is both necessary (anything smaller provably clips a boundary point)
and sufficient (by definition of the bounding scale) for complete coverage,
*given* the maximum is attained (true for continuous `U` on a compact
rectangle).

For the **FOV** characterisation, the same reasoning applies to Eq (10)'s
map, but the **input domain must be derived correctly**: the physical
sensor rectangle is still `Rect_d` (a fact about physical geometry, not
about which characterisation is in use), and since `ε'_d = ε_d − ΔP`
(Eq 13 rearranged), the corresponding domain *in `ε'_d`-space* is the
**shifted** rectangle `Rect_d − ΔP`, not `Rect_d` itself. This is the one
place the derivation requires a decision the spec text does not make
explicit (see §4).

## 3. Comparison: spec vs. manuscript vs. reference implementation

- **Spec** (`docs/OpenLensIO_v1-0-1.pdf`, Eq 4/8/10/15, re-extracted at full
  resolution for this investigation): confirmed verbatim as quoted in §1.
  Immediately after Eq (15), the spec itself states: "It can be proven that
  these equations for the field of view and projection matrix
  characterisations can generate equivalent renders when overscan is
  applied, but overscan computed on one form is not guaranteed to fill the
  screen of the other form." This is a **correct, intentional** caveat (see
  §4) — the spec is not silent on *that* part.
- **Fehlis's `otrk_math` manuscript** (`reference/opentrackio/doc/OpenTrackIO_Mathematics.tex:702-761`):
  defines `σ̄_D`/`σ̂_D`/`σ_D = max(σ̄_D,σ̂_D)` for the "unfolded" (separate
  `M6`) vs. "folded" (`ĉ=c+s`) pipeline factorisations — a *different*
  axis of variation than OpenLensIO's FOV-vs-projection-matrix split (the
  manuscript has only one camera model, not two characterisations). It
  does not address the Eq(15)-notation question or the Appendix-A.1 domain
  question at all; already noted in `otrk-math-remaining-findings.md` §3,
  reconfirmed here.
- **Reference implementation** (`reference/opentrackio/main.cpp:445-448`):
  `overscan` is a single user-supplied scalar applied uniformly to sensor
  size and resolution — no automatic `Ω`/`Ω'` computation, no FOV vs.
  projection-matrix distinction at all. Provides no evidence either way.

## 4. Is the asymmetry intentional, erroneous, or assumption-dependent?

**Three separate questions, three separate answers** — SQ-OL-02 as
currently worded conflates them:

**(a) Is Eq (15)'s formula shape actually inconsistent with Eq (10)'s own
convention?** No — once Eq (13)'s stated relation `ε_d = ε'_d + ΔP` is
substituted, Eq (15)'s literal `U(ε_d−ΔC−ΔP)` is **exactly** `U(ε'_d−ΔC)` —
the same quantity Eq (10)'s own convention would produce. This is the same
substitution `distortion_center_translation_commutes` already proves for
the no-overscan case; §6 formalizes the overscan-specific instance. The
"asymmetry" here is **apparent, not mathematical** — it is a surface-level
reading of two syntactically different (but semantically identical)
variable names, not a bug. *(Resolved by this investigation — see
Theorem 1, §6.)*

**(b) Can `Ω` (projection-matrix) and `Ω'` (FOV) legitimately differ even
when both are computed correctly?** Yes, and the spec is right to warn
about it — this is **intentional, not erroneous**. Eq (22)'s target set
carries the `+ΔC+ΔP` add-back; the FOV form's analogous set does not carry
an add-back at all (ΔP is absorbed in the prime/unprime distinction, Eq 13
again) — so the two forms' bounding regions are related by a **constant
shift of ΔP**, and `max(|·|)`-from-the-coordinate-origin (Eq 23's metric)
is not shift-invariant. Two regions of identical size and shape, merely
offset from each other, generally have different "distance from origin"
bounding boxes. Confirmed numerically in §5 (`Ω=1.164` vs. `Ω'_correct=1.379`
in the counterexample below, with both computed via the correctly-shifted
domain).

**(c) Is there a genuine, unresolved ambiguity anywhere?** Yes — in
**Appendix A.1** (Eq 21–24 and the sentence "The same methodology can be
applied for the field of view characterisation, by modifying the
definition of `ε_u^i` in Equation (22)"). This instruction does not say
whether the *sampled rectangle* itself must be re-expressed in `ε'_d`-space
by shifting it by `ΔP` (the mathematically necessary step, per §2), or
whether the same numeric bounds `[−w/2,w/2]×[−h/2,h/2]` may be reused
directly as bounds on `ε'_d`. The second (naive) reading is a natural
misreading of "modifying the definition... in Equation (22)" if `ΔP` isn't
explicitly re-derived — and, unlike (b), it is a **genuine correctness
bug when it occurs**, not a benign difference: §5 exhibits concrete
parameters where it leaves real, substantial unfilled regions at the edge
of the rendered image. *(Formalized as a concrete witness — Theorem 2, §6.)*

**Overall determination**: the asymmetry SQ-OL-02 flags is **partly a
documentation/notation artifact (a), partly intentional and already
correctly caveated by the spec (b), and partly a genuine unstated
assumption with a demonstrable failure mode (c)**. None of this resolves
SQ-OL-02 itself — it still requires the spec authors to say which reading
of Appendix A.1 is intended — but it replaces "asymmetric, no explanation"
with a precise account of what is and isn't actually at stake.

## 5. Numerical counterexamples

Preserved, reproducible script:
`battery-tester/overscan_asymmetry_check/overscan_check.py` (§8). Directly
transcribes `openlensio_semantics/DistortionModel.lean` + `RadialPolynomial.lean`'s
`U` (Eq 16/17) — not a reimplementation with different semantics.

**Parameters** (deliberately including everything the task asked for:
nonzero `ΔP`, nonzero tangential distortion, asymmetric sensor dimensions):
`w=36mm, h=24mm` (3:2, asymmetric), `ΔC=(0,0)` (isolates `ΔP`'s effect),
`ΔP=(4,−2.5)mm`, `k1=1.5×10⁻⁴mm⁻²` (mild barrel), `p1=3×10⁻⁴mm⁻¹,
p2=−2×10⁻⁴mm⁻¹` (nonzero, independently-signed tangential). `Rect_d`
sampled on a 201×201 grid.

```
Omega (projection-matrix)      = 1.164335
Omega'_correct (FOV, shifted)  = 1.378604
Omega'_naive (FOV, unshifted)  = 1.096300
```

Confirms finding (b): `Ω` and `Ω'_correct` genuinely differ (`0.214`), even
though both are computed by the fully correct procedure — exactly as the
spec's own disclaimer predicts.

Confirms finding (c) — the real bug: rendering at `Ω'_naive` and checking
whether it actually covers the **correctly-shifted** target region:

```
Overscanned-at-Omega'_naive half-extents: (19.733400, 13.155600)
Points in the CORRECT target set falling OUTSIDE that render: 7175 / 40401
Maximum overshoot beyond the naive render's edge: 5.081475 mm
```

5.08mm of overshoot on a 36mm-wide sensor (≈14% of the sensor width) is not
a rounding-level discrepancy — it is a real, substantial region of the
rendered image that the naive procedure leaves unfilled.

## 6. Theorems identified as worth formalizing

Two, scoped deliberately narrowly (per "do not formalize claims
unnecessarily" — see the companion proof plan, §7, for what was
*considered and excluded*):

1. **`fov_overscan_literal_matches_self_consistent`** — formalizes finding
   (a): Eq (15) written literally (unprimed `ε_d`, explicit `−ΔP`) equals
   Eq (15) written in the FOV section's own established convention
   (primed `ε'_d`, no `ΔP`), given Eq (13)'s relation. A universally
   quantified algebraic identity, built on the existing
   `distortion_center_translation_commutes`.
2. **`naive_domain_undercovers_witness`** — formalizes finding (c): a
   concrete, fully rational witness exhibiting a point in the
   correctly-shifted domain whose undistorted image exceeds, in magnitude,
   the image of every corner of the naively-unshifted domain — i.e. a
   kernel-checked proof that "just reuse the same rectangle" is
   mathematically unsound in general, not merely something the numerical
   sweep happened to show once.

Finding (b) is **not** formalized as a separate theorem: it is a direct,
low-content corollary of (a) (two provably-equal quantities scaled by
possibly-different divisors need not agree) and doesn't carry independent
proof obligations beyond what (a) already establishes.

## 7. Proof plan and LAPS execution

See `docs/laps/overscan-asymmetry/proof-plan.md` for the full LAPS-gated
plan. One new standalone file,
`investigations/overscan_asymmetry/OverscanAsymmetry.lean`, importing
(read-only) `openlensio_semantics`'s `FovModel`/`DeltaSemantics`/`DistortionModel`,
registered as its own `[[lean_lib]]` target (`OverscanAsymmetry`). Both
theorems compiled clean on the first attempt (`lake build OverscanAsymmetry`
→ `Build completed successfully (3293 jobs)`; whole-project
`lake build` → `8413 jobs`, no regressions), with no `sorry`/`native_decide`
— `#print axioms` on both returns only `[propext, Classical.choice,
Quot.sound]`, the standard Mathlib set. Full verification record:
`docs/laps/overscan-asymmetry/proof-run-log.md`.

## 8. Preserved artifacts

- `battery-tester/overscan_asymmetry_check/overscan_check.py` — the
  numerical counterexamples of §5, with a `README.md`, `run.sh`, and
  captured `expected_output.txt`.
- `investigations/overscan_asymmetry/OverscanAsymmetry.lean` — the two
  theorems of §6, kept organizationally separate from the audited proof
  suite (same convention as `investigations/otrk_manuscript_cross_check/`).
- `docs/laps/overscan-asymmetry/` — full LAPS capsule (proof-capsule,
  statement-audit, ambiguity-register, proof-plan, proof-run-log, proof-review).

## 9. Assumptions, limitations, and proposed corrections (for author review)

**Assumptions made in this investigation:**
- That "the real distorted screen" (Eq 21's `{ε_d^i}`) is a fact about
  physical sensor geometry, invariant under which characterisation is used
  to describe it — i.e. that Eq (13)'s `ε_d = ε'_d + ΔP` is the correct and
  only relationship needed to translate the sampling domain between the two
  characterisations. This is directly stated by the spec (Eq 13) and not
  an added assumption of ours.
- That `U`'s maximum over a compact rectangle is attained (standard for
  continuous functions on compact sets; not separately proved here).

**Limitations:**
- Finding (b)'s "`Ω` and `Ω'` can legitimately differ" and finding (c)'s
  undercoverage counterexample are both **numerical** (§5) at realistic
  parameter values, not formalized as general theorems over all `w,h,ΔC,
  ΔP,k,p` — only the two scoped claims in §6 are machine-checked. A fully
  general formal statement of "the naive procedure undercovers whenever
  `ΔP≠0`" would require real-analysis sup/compactness machinery
  disproportionate to what this investigation found necessary (see the
  proof plan's exclusions).
- This investigation cannot determine **authorial intent** behind Eq (15)'s
  wording or Appendix A.1's phrasing — only what the equations, read
  literally, do and do not establish.
- The counterexample in §5/Theorem 2 assumes the "naive" procedure is
  implemented by directly reusing the unshifted rectangle's corner/extremal
  samples; an implementer who samples more carefully (e.g., the whole
  rectangle, finely) with the *wrong* domain would get the same wrong
  answer, just more precisely — the bug is in the domain choice, not the
  sampling resolution.

**Proposed corrections, for the spec authors to evaluate (not applied
here):**
1. Eq (15) could be rewritten using the FOV section's own `ε'_d`/no-`ΔP`
   convention (`ε'_Ω' = (1/Ω')·U(ε'_d−ΔC)`) to remove the apparent (though
   not actual) inconsistency with Eq (10) — purely a clarity fix, per
   finding (a).
2. The sentence following Eq (15) ("overscan computed on one form is not
   guaranteed to fill the screen of the other") could be strengthened to
   explain *why* (the `ΔP`-shift of the bounding regions, finding (b)),
   turning a flagged-but-unexplained fact into a derived one.
3. Appendix A.1's "modifying the definition of `ε_u^i` in Equation (22)"
   instruction could be made explicit: state directly that `{ε'_d^i}` must
   be the `ΔP`-shifted rectangle `Rect_d − ΔP`, not `Rect_d` itself,
   closing the ambiguity identified in finding (c) before an implementer
   can get it wrong.

These are suggestions for the spec authors' consideration, surfaced for
completeness per the task's request — no specification file, upstream
code, or specification-question status was changed by this investigation.
