# SQ-OL-02: Precise Origin of the Naive Overscan Interpretation

A focused supplement to `docs/overscan-asymmetry-investigation.md`
(specifically finding (c), §4, and §10.3), written to answer one question
precisely: **where, exactly, in the published text does the naive
(undercovering) reading of the FOV overscan computation come from, and
what does the wording actually permit vs. mandate?**

> **Classification, stated up front**: this is **a specification ambiguity
> with a formally demonstrated failure mode** — not an established error
> in any published equation. No equation in the OpenLensIO spec (Eq 1–24)
> is shown to be incorrect by this document or by
> `docs/overscan-asymmetry-investigation.md`. What is shown is that one
> connecting *sentence* of prose, between two correctly-stated equations,
> under-specifies a step an implementer must still take — and that at
> least one natural way of taking that step is demonstrably unsound. See
> §7 for the full statement of what is and isn't established here.

Per instructions: `SQ-OL-02`'s status (`docs/specification-questions.md`,
currently **deferred**) is not changed by this document — only its
supporting evidence is extended (§8). No existing Lean proof is modified.

---

## 1. The exact quoted instruction, with publication, page, and equation numbers

**Publication**: *OpenLensIO Lens Model*, title page reads "**Version
1.0.0**"; key authors Martin Parsley, Robert North, Hendrik Fehlis, James
Uren; dated **17th February 2025** (verbatim from the title page); published
under SMPTE RIS (Rapid Industry Solutions), On-Set Virtual Production.
Vendored in this repository as `docs/OpenLensIO_v1-0-1.pdf` — note the
vendored filename says "v1-0-1" while the title page prints "Version
1.0.0"; these likely refer to different numbering schemes (an internal
document/draft revision vs. the published spec version), noted here only
for citation completeness and not pursued further — it has no bearing on
the technical question below.

**Location**: page **9** (page 9 of the PDF and of the document's own
printed pagination — no offset), Appendix A "Informative sections", §A.1
"Specifying ideal overscan", the paragraph immediately following Equation
(24).

**Quote** (verbatim, re-read directly from the primary source for this
document, not taken from any earlier transcription):

> "This can then be used as defined in section 3.1. The same methodology
> can be applied for the field of view characterisation, by modifying the
> definition of `ε_u^i` in Equation (22)."

This single sentence is the *entire* instruction §A.1 gives for adapting
its overscan-computation recipe to the FOV characterisation. Nothing else
on page 9, or anywhere else in the document, elaborates on it.

**The equations it refers back to** (same page, immediately above; also
re-verified against the primary source):

- Eq (21): `{ε_d^i} = {ε_d : −w/2 < ε_d.x < w/2 ∧ −h/2 < ε_d.y < h/2}` —
  the real distorted-screen rectangle.
- Eq (22): `{ε_u^i} = {ε_u^i : ε_u^i = (U(ε_d^i − ΔC − ΔP) + ΔC + ΔP)}` —
  the projection-matrix form's corresponding undistorted-coordinate set.
- Eq (23): `w_Ω = 2·max({max_i(|ε_x^i|)}, (w/h)·max_i({|ε_y^i|}))`.
- Eq (24): `Ω = w_Ω / w`.

And, from page 6 (§2, §3 — re-verified alongside the above):

- Eq (10): `ε'_u = U(ε'_d − ΔC) + ΔC`, where `ε_d = ε'_d + ΔP` — the FOV
  characterisation's own, already-established convention for the
  undistorted-coordinate mapping (no overscan).
- Eq (13): `ε_d = ε'_d + ΔP` — stated identically alongside Eq (10) and
  again as its own numbered equation.

## 2. Side by side: the two interpretations, with explicit sampling domains

The instruction says to modify "the definition of `ε_u^i` in Equation
(22)" — i.e., replace Eq (22)'s *formula* with the FOV characterisation's
own (Eq 10). It does **not** say anything about `{ε_d^i}` (Eq 21), the
*domain* that formula ranges over. Both tables below are consistent with
"modifying the definition of `ε_u^i`" taken literally; they differ only in
what, if anything, is understood to happen to the domain as a result.

| | **Naive reading** | **Corrected reading** |
|---|---|---|
| Formula applied (Eq 10, substituted for Eq 22's Eq-4-based form) | `ε'_u^i = U(ε'_d^i − ΔC) + ΔC` | `ε'_u^i = U(ε'_d^i − ΔC) + ΔC` *(identical — both readings agree here)* |
| Sampling domain `{ε'_d^i}` | **Eq (21)'s rectangle, reused unchanged**: `{ε'_d : −w/2 < ε'_d.x < w/2 ∧ −h/2 < ε'_d.y < h/2}` | **Eq (21)'s rectangle, re-expressed in `ε'_d`-space via Eq (13)**: substituting `ε_d = ε'_d + ΔP` into Eq (21) gives `{ε'_d : −w/2 < ε'_d.x + ΔP.x < w/2 ∧ −h/2 < ε'_d.y + ΔP.y < h/2}`, i.e. `{ε'_d : −w/2 − ΔP.x < ε'_d.x < w/2 − ΔP.x ∧ −h/2 − ΔP.y < ε'_d.y < h/2 − ΔP.y}` |
| In short | `{ε'_d^i} = Rect_d` | `{ε'_d^i} = Rect_d − ΔP` |
| Physical meaning of the domain | The set of `ε'_d` values *numerically equal* to the real sensor's distorted-coordinate bounds | The set of `ε'_d` values that *are* the real sensor's distorted-coordinate bounds, correctly re-labelled in the FOV characterisation's own coordinate system |
| Is this domain physically the real sensor rectangle when `ΔP ≠ 0`? | **No** — it is the real sensor rectangle only when `ΔP = 0` | **Yes**, for any `ΔP` |

The two readings produce identical results whenever `ΔP = 0` (the two
rows of the domain line coincide) — the ambiguity has no effect in that
degenerate case, which may be part of why it has gone unremarked.

## 3. Why the published wording *permits* the naive reading, without the specification *mandating* it

The instruction's grammatical subject is "the definition of `ε_u^i`" —
singular, naming only the output-side set from Eq (22). It gives no
grammatical signal that `{ε_d^i}` (Eq 21), the object `ε_u^i` is defined
*in terms of*, also needs re-deriving. A reader who:

1. takes "modifying the definition of `ε_u^i`" to mean exactly and only
   "swap Eq (22)'s formula `U(ε_d−ΔC−ΔP)+ΔC+ΔP` for Eq (10)'s formula
   `U(ε'_d−ΔC)+ΔC`", and
2. carries Eq (21)'s `{ε_d^i}` over unchanged as the domain (since Eq 21
   is never named as needing modification, and the sentence's only
   explicit target is Eq 22)

is following the sentence's literal grammar, not contravening it. The
sentence is **silent**, not wrong, about the domain-side implication of
switching characterisations — and silence on a necessary step is exactly
what makes an instruction *permit* more than one completion, as opposed to
*stating* an incorrect one. This document does not and cannot establish
that the authors *intended* the naive reading, nor that a careful
implementer who also reads Eq (13) (two pages earlier, same characterisation
section) would miss the needed substitution — only that the sentence, read
on its own terms, does not foreclose the naive reading. See §7 for the
explicit line between this grammatical observation and any claim about
authorial intent.

## 4. The formally verified counterexample and exact overscan factors

Both interpretations, including quantitatively how far apart they land,
are now backed by machine-checked Lean theorems and a reproducible
numerical sweep — not asserted:

- **`fov_overscan_literal_matches_self_consistent`** (`investigations/overscan_asymmetry/OverscanAsymmetry.lean`):
  proves the two readings' *formula* step (row 1 of §2's table) is
  genuinely identical once Eq (13) is applied — confirming the ambiguity
  is located entirely in the domain, not the formula.
- **`naive_domain_undercovers_witness`** and
  **`naive_domain_undercovers_entire_rectangle`**: a concrete rational
  witness, and its whole-rectangle strengthening, proving that sampling
  the naive domain (`Rect_d`, unshifted) understates what the corrected
  domain (`Rect_d − ΔP`) actually requires — for *every* point of the
  naive rectangle, not merely a sampled corner.
- **`aspectPreservingOverscan`, `naive_rectangle_axis_bounds`,
  `correct_rectangle_axis_bounds`, `aspect_preserving_overscan_factors_exact`**:
  the exact, both-axes OpenLensIO overscan factor (Eq 23/24) for this same
  worked example: **`Ω_naive = 6`** (computed over the naive domain) vs.
  **`Ω_correct = 16.5`** (computed over the corrected domain) — the
  corrected factor is **2.75×** larger. Both are exact rationals, proved,
  not floating-point estimates.
- **Numerical illustration at realistic magnitudes**
  (`battery-tester/overscan_asymmetry_check/overscan_check.py`, nonzero
  `ΔP`, nonzero tangential distortion, asymmetric `w≠h` sensor): rendering
  at the naive factor leaves `7175/40401` (≈18%) of the sampled correct
  target region outside the rendered frame, with a maximum overshoot of
  `5.08mm` on a `36mm`-wide sensor.

Full detail: `docs/overscan-asymmetry-investigation.md` §5, §6, §10, §11;
LAPS capsule `docs/laps/overscan-asymmetry/`.

## 5. Proposed replacement wording (for the spec authors' consideration — not applied to the spec)

Replacing the single ambiguous sentence on page 9 with:

> "This can then be used as defined in section 3.1. The same methodology
> can be applied for the field of view characterisation: Equation (22)'s
> undistorted-coordinate set is redefined using Equation (10)'s formula,
> `{ε'_u^i} = {ε'_u^i : ε'_u^i = (U(ε'_d^i − ΔC) + ΔC)}`. The corresponding
> distorted-coordinate domain `{ε'_d^i}` is **not** Equation (21)'s
> `{ε_d^i}` reused directly, but its image under the coordinate relation of
> Equation (13): `{ε'_d^i} = {ε'_d : ε'_d + ΔP ∈ {ε_d^i}}`, equivalently
> `{ε'_d : −w/2 − ΔP.x < ε'_d.x < w/2 − ΔP.x ∧ −h/2 − ΔP.y < ε'_d.y < h/2 − ΔP.y}`."

This closes the ambiguity by making both substitutions (`ε_u^i`'s formula
*and* `ε_d^i`'s domain) explicit in the same sentence, rather than naming
only the former and leaving the latter to be inferred.

A shorter, less invasive alternative — a single clause appended to the
existing sentence — would also suffice:

> "...by modifying the definition of `ε_u^i` in Equation (22) **using
> Equation (10) in place of Equation (4), and by re-deriving `{ε_d^i}`'s
> domain for `ε'_d` via Equation (13) rather than reusing Equation (21)'s
> bounds directly**."

Either is offered as a *suggestion*; the authors may have a preferred
formulation, and only they can say whether either correctly captures what
was intended (§7).

## 6. ΔC/ΔP consistency check (this document, and against §4/§10)

Re-confirmed directly from the primary source for this document (§1 above)
and cross-checked against `docs/overscan-asymmetry-investigation.md`:

- **Eq (22)** (projection-matrix coverage set): `+ΔC+ΔP` add-back — both
  offsets added back after `U`.
- **Eq (10)** (FOV's own convention, the "corrected" formula used in §2's
  table): `+ΔC` add-back only — `ΔP` is never added back in the FOV form;
  its entire role is determining which domain `ε'_d` ranges over (§2).
- This matches `docs/overscan-asymmetry-investigation.md` §10.3 exactly.
  A wording inconsistency was found and corrected in that document's §4(b)
  as part of producing this supplement: §4(b) previously said the FOV
  form's target set "does not carry an add-back at all," which is
  imprecise — it carries `+ΔC`, just never `+ΔP`. §4(b) now reads
  identically to §10.3 on this point (diff applied directly to
  `docs/overscan-asymmetry-investigation.md`, not to this new document).
- Throughout *this* document, the same convention is used without
  exception: `ΔC` is an add-back present in both characterisations' own
  formulas (Eq 4/Eq 22 and Eq 10 alike); `ΔP` is an add-back **only** in
  the projection-matrix form (Eq 4/Eq 22), and in the FOV form it appears
  solely as the domain-shift quantity in §2's table and §5's replacement
  wording — never as a second add-back term alongside `ΔC`.

## 7. What is mathematically established vs. what awaits author review

**Established** (machine-checked or directly re-verified against the
primary source — not opinion):

- The exact wording, page, and equation numbers of the ambiguous
  instruction (§1).
- That the naive and corrected readings are both consistent with the
  sentence's literal grammar (§3) — a textual/logical fact about the
  sentence, not a claim about intent.
- That the two readings' sampling domains are provably different whenever
  `ΔP ≠ 0` (§2 — elementary substitution, and machine-checked at a concrete
  instance by `fov_overscan_literal_matches_self_consistent`).
- That the naive reading, when it occurs, produces a demonstrably
  insufficient overscan factor at the worked example used throughout this
  investigation (`Ω_naive=6` vs. `Ω_correct=16.5`, and the realistic-scale
  18%-of-sensor undercoverage) — proved in Lean and confirmed numerically,
  not merely argued.

**Pending author review** (matters of intent or specification policy that
proof cannot settle):

- Whether the spec authors *intended* the naive or the corrected reading —
  or considered the distinction at all.
- Whether the proposed replacement wording in §5 correctly captures the
  intended semantics, or whether the authors would prefer a different
  formulation (e.g. one that folds the domain-shift into a redefinition of
  Eq 21 itself, rather than Eq 22's context).
- Whether this ambiguity is considered significant enough to warrant an
  erratum, given how it interacts with `SQ-OL-02`'s broader deferral.

This document does not resolve `SQ-OL-02`; it sharpens the evidence
supporting it, per the task's instructions.

## 8. Update to SQ-OL-02's supporting evidence

An additive "Update" paragraph has been appended to
`docs/specification-questions.md`'s `SQ-OL-02` entry, pointing to this
document — a second `Update`, alongside (not replacing) the existing one
already there from `docs/overscan-asymmetry-investigation.md`. The
`**Status: deferred**` line is unchanged.
