# Tangential Distortion: Dimensional Consistency Cross-Check

Investigation only — no existing proof, spec document, or upstream code was
modified. This supplies independent evidence for the already-open
[SQ-CV-06](specification-questions.md#sq-cv-06-tangential-conversion-physical-semantics-f-vs-f)
("Tangential conversion physical-semantics (F vs F²)", status: submitted,
awaiting response from Mo-Sys). It does not close that question by itself —
see §6.

## 1. The two questions

1. Do the Brown-Conrady tangential coefficients `p1, p2` (OpenTrackIO's native
   `q1,q2` / `h1,h2` depending on direction) have units of mm⁻¹ or mm⁻²?
2. When converting OpenCV's (dimensionless) tangential coefficients to
   OpenTrackIO's, should the formula divide by `f` or `f²`?

These are the same question twice: whichever unit is correct forces the
matching power of `f` in the conversion, because OpenCV's `p1,p2` are
dimensionless (OpenCV works entirely in normalised/unitless image
coordinates) and `f` (mm) is the only quantity available to fix the units.

## 2. Dimensional analysis of the distortion formula itself

Every one of the four sources below (manuscript, spec, code, Lean) uses the
same tangential term shape, components with `ε` or `x_U,y_U` or `x_D,y_D` in
**millimetres**:

```
τ(μ1, μ2, v, w) = 2·μ1·v·w + μ2·(v² + w² + 2v²)        [= 2μ1vw + μ2(3v²+w²)]
```

added directly to a millimetre-valued coordinate (`x_D = ϱ(...)·x_U + τ(...)`,
or OpenLensIO's `U_x(ε) = R·εx + 2p1·εx·εy + p2·(r²+2εx²)` — same shape with
`p1↔μ1`, `p2↔μ2`). Since `v·w`, `v²`, `w²`, `r²` all carry mm², and the whole
expression must carry mm (it's added to an mm-valued coordinate), **μ1 and μ2
must have units of mm⁻¹, not mm⁻²** — by contrast with the *radial*
coefficients, which multiply a `1+...` ratio (dimensionless) and so correctly
carry mm⁻²/mm⁻⁴/mm⁻⁶ for `r²/r⁴/r⁶` to cancel to a pure number.

This is the full argument; §3–§5 check it against each source in turn.

## 3. What each source says

| Source | Formula | Stated/implied units for tangential coefficients | Consistent with §2? |
|---|---|---|---|
| OpenLensIO spec, official, `docs/OpenLensIO_v1-0-1.pdf` p.7, §4.1 Eq (16)–(17) | `U(ε) = diag[R+2p1εy+p2(r²/εx+2εx), R+2p2εx+p1(r²/εy+2εy)]·ε` (expands to the §2 shape) | Text immediately below Eq (17): **"`p_n` are the decentering coefficients in units of `mm⁻²`"** | **No** — Eq (16) itself requires mm⁻¹ |
| OpenCV→OpenTrackIO conversion paper, official, `docs/OpenCV_to_OpenTrackIO.pdf` p.3 | `p1·x'·y' = q1·ε'x,u·ε'y,u = q1·F·x'·F·y' ⟹ q1 = p1/F²` (and `q2 = p2/F²` by the analogous step just above it) | Implies mm⁻² (dividing dimensionless `p1` by `F²`) | **No** — same error, see §4 |
| `otrk_math` manuscript (this session's reference clone), `reference/opentrackio/doc/OpenTrackIO_Mathematics.tex:415` (`τ` definition), `:440-441` (stated units), `:960-969` (conversion derivation) | Same `τ` shape as §2; text: "Units for the coefficients are mm⁻ᵏ with k=2 for λ1,λ2,μ1,μ2..."; derives `h1 = p̄1/f²` by `p̄1·x̄'·ȳ' = h1·x_U·y_U = h1·f·x̄'·f·ȳ' ⟹ h1=p̄1/f²` | mm⁻² (stated explicitly, and implied by the `/f²` conversion) | **No** — same error, see §4 |
| `otrk_math` C++, `reference/opentrackio/lens.cpp:25-30` | `t.x = tan.at(0)*(2.0*xy) + tan.at(1)*(2.0*xx+rr); ... return u*f+t+distort_offset;` operating on `u.x,u.y` in mm | Not stated anywhere in code — but the formula *requires* mm⁻¹ for `tan.at(0)`,`tan.at(1)` to produce an mm-valued `t` | — (code doesn't assert a unit, see §4 for what happens when you feed it mm⁻² values) |
| Our Lean, `openlensio_semantics/DistortionModel.lean:26-30` / `:38-42` (`undistortX`/`undistortY`) | Identical shape to Eq (16), confirmed by direct expansion (§5) | Not stated — Lean's `ℝ` fields carry no units | — |
| Our Lean, `opencv_opentrackio_proofs/DistortionConversion.lean:71-95` (`tangential_q1_conversion`, `tangential_q2_conversion`) | Faithful formalization of the **paper's own** stated condition `p1·x'·y' = q1·(Fx')·(Fy')` | Proves `q1=p1/F²` *from that hypothesis* — the proof is correct, the hypothesis is the thing in question | Hypothesis **not** dimensionally grounded; see §4 |
| Our Lean, `opencv_opentrackio_proofs/DistortionConversionCorrected.lean:42-71` (`tangential_q1_conversion_physical`, `tangential_q2_conversion_physical`) | Corrected condition `F·(p1·x'·y') = q1·(Fx')·(Fy')` | Proves `q1 = p1/F` | **Yes** — matches §2 independently |

Three independently-dated documents (the OpenLensIO spec, the OpenCV
conversion paper, and the `otrk_math` manuscript) all assert the mm⁻²/`F²`
form. This is **not** three independent confirmations, though: `Hendrik
Fehlis` co-authored both the OpenLensIO spec (`docs/OpenLensIO_v1-0-1.pdf`
title page: "Key authors: Martin Parsley, Robert North, Hendrik Fehlis, James
Uren") and the `otrk_math` manuscript
(`reference/opentrackio/doc/OpenTrackIO_Mathematics.tex:19`), and the OpenCV
conversion paper is from the same SMPTE RIS working group addressed by the
existing SQ-CV-06 email to James Uren (also an OpenLensIO co-author). All
three most likely inherit the same original error rather than independently
re-deriving and confirming it — common ancestry, not independent replication.

## 4. Where the error enters (both documents, same step)

Both the OpenCV conversion paper and the `otrk_math` manuscript make the
identical algebraic move: they equate the OpenCV tangential term (computed in
**dimensionless, normalized** coordinates `x',y'`) directly to the
OpenTrackIO term (computed in **millimetre** coordinates `ε_x,u = F·x'`),
with no leading factor of `F`:

```
p1 · x' · y'            =   q1 · (F·x') · (F·y')          [paper's step, both docs]
```

But the two sides are the displacements of *different-unit* copies of the
same point: OpenCV's distorted point is `x'' = x' + (tangential term in x')`,
and OpenTrackIO's is `ε_x,d = F·x'' = F·x' + F·(tangential term in x')`.
Since `ε_x,u = F·x'`, the OpenTrackIO displacement is
`ε_x,d − ε_x,u = F·(tangential term in x')` — i.e. the **OpenCV-side**
displacement needs one explicit factor of `F` before being equated to the
OpenTrackIO-side displacement:

```
F · (p1 · x' · y')      =   q1 · (F·x') · (F·y')          [corrected]
⟹  F·p1 = q1·F²  ⟹  q1 = p1/F
```

This is exactly `docs/specification-questions.md` SQ-CV-06's derivation and
exactly `DistortionConversionCorrected.lean`'s hypothesis — this
investigation reaches it independently, starting from pure dimensional
bookkeeping (§2) rather than from re-deriving the pixel pipeline.

The *radial* conversion is unaffected because it is multiplicative, not
additive — `k1·r²` is itself dimensionless (it's a correction to a ratio),
so no extra factor of `F` is missing. Only the additive tangential term is
affected. This is the same distinction the existing SQ-CV-06 entry already
draws; this investigation adds the direct Eq-(16)-vs-stated-units
contradiction in the OpenLensIO spec itself as new supporting evidence for
*why* the error exists (the OpenLensIO spec's own units line most likely
seeded it).

## 5. Formula-shape confirmation (not just units)

Before trusting the units argument, confirmed the three distortion-term
*formula shapes* agree (not just that they're dimensionally similar):

- Spec Eq (16) `U(ε) = diag[R+2p1εy+p2(r²/εx+2εx), ...]·ε`, multiplied through
  by `εx`, gives `U_x = R·εx + 2p1·εx·εy + p2·(r²+2εx²)`.
- `openlensio_semantics/DistortionModel.lean:26-30` (`undistortX`):
  `radialTerm k r h * ε.x + 2 * p.p1 * ε.x * ε.y + p.p2 * (r^2 + 2*ε.x^2)` —
  identical term-for-term.
- `otrk_math` manuscript `τ(g1,g2,x,y) = 2g1·xy + g2·(3x²+y²)`
  (`doc/OpenTrackIO_Mathematics.tex:415`); since `3x²+y² = r²+2x²`, this is
  the same expression with `g1↔p1, g2↔p2`.
- `lens.cpp:28-29`: `t.x = tan.at(0)*(2.0*xy) + tan.at(1)*(2.0*xx+rr)` —
  same, with `tan.at(0)↔p1 (or g1/h1), tan.at(1)↔p2 (or g2/h2)`.

All four agree on the formula. The disagreement is purely about what number
goes into `p1`/`q1`/`h1` when converting from OpenCV — i.e. exactly the units
question in §1–§4, not a second, independent error.

## 6. Numerical counterexample, run against the unmodified reference C++

Built a small driver (preserved at
`battery-tester/otrk_math_cross_check/tangential_single_example/`) that
links directly against the **unmodified** `reference/opentrackio/lens.cpp`
and `image.cpp` and calls the real `lens::distort()` — no reimplementation of
the formula, the actual reference code computes the result.

Setup: `f = 10 mm`, OpenCV tangential `p1 = 0.05` (dimensionless), `p2 = 0`,
all radial coefficients zero (isolates the tangential term), point
`x_U = 2 mm, y_U = 1 mm` (i.e. `x' = 0.2, y' = 0.1` normalized).

Ground truth, from OpenCV's own formula entirely in normalized space then
scaled to mm (`x_D = f·x''`, `x'' = x' + 2·p1·x'·y'`):
```
x_D(ground truth) = 10 * (0.2 + 2*0.05*0.2*0.1) = 2.020000 mm
```

Feeding each candidate `h1` into the real `lens::distort()` (zero `h2`,
zero radial, zero distort-offset, so the only active term is `2·h1·x_U·y_U`):

| Conversion used | `h1` value | `lens::distort()` output `x_D` | Error vs. ground truth |
|---|---|---|---|
| Paper / spec / manuscript: `h1 = p1/f²` | `0.00050000 mm⁻²` | `2.002000 mm` | **`-0.018000 mm`** |
| Dimensionally-derived: `h1 = p1/f` | `0.00500000 mm⁻¹` | `2.020000 mm` | `0.000000 mm` (exact) |

The `/f²` form is wrong by exactly a factor of `f` in the tangential
correction itself (`0.002` vs. the correct `0.02`), reproducing the error
magnitude SQ-CV-06 predicts. The `/f` form reproduces the OpenCV ground
truth exactly, run through the actual reference-repo code, with no
reimplementation of the distortion formula on either side of the check.

Driver source, preserved and re-verified reproducible:
`battery-tester/otrk_math_cross_check/tangential_single_example/check_tangential.cpp`
— run via `./run.sh` from that directory, or manually with
`g++ -std=c++11 -I reference/opentrackio check_tangential.cpp reference/opentrackio/lens.cpp reference/opentrackio/image.cpp`.

```
f = 10.000000 mm,  p1 (OpenCV) = 0.050000
xU = 2.000000 mm, yU = 1.000000 mm

Ground truth (OpenCV formula, scaled to mm): x_D = 2.020000 mm

Candidate h1 = p1/f^2 = 0.00050000 mm^-2  ->  lens::distort x_D = 2.002000 mm  (error = -0.018000 mm)
Candidate h1 = p1/f   = 0.00500000 mm^-1  ->  lens::distort x_D = 2.020000 mm  (error = -0.000000 mm)
```

## 7. A secondary, separate unit-statement problem (same paragraph, noted but not chased)

`docs/OpenLensIO_v1-0-1.pdf` p.7's units sentence — "radial distortion
coefficients k1,3,5 in units of mm⁻ⁿ⁻¹, k2,4,6 in units of mm⁻ⁿ" — is also
inconsistent with Eq (17) for `n>1`: matching `k1·r²` next to `k2·r²` inside
the same `1+...` sum forces `k1` and `k2` to carry the *same* power (mm⁻²),
not `mm⁻ⁿ⁻¹` vs. `mm⁻ⁿ`. This wasn't chased further here (it's about radial,
not tangential, coefficients, and isn't what this investigation was asked to
resolve) but is worth flagging as evidence that the spec's "units" paragraph
as a whole is loosely checked, which is additional circumstantial support
for §4's claim that the tangential mm⁻² statement is an error rather than an
intentional convention.

## 8. Status and what this does / doesn't establish

- **Established** (by independent dimensional derivation in §2, confirmed
  against the real reference-repo C++ in §6): the physically/dimensionally
  consistent conversion is `q1 = p1/F`, `q2 = p2/F` — matching
  `DistortionConversionCorrected.lean` exactly, not
  `DistortionConversion.lean`'s faithful-to-paper `/F²` result.
- **Not established**: that the published OpenLensIO/OpenTrackIO ecosystem
  as a whole treats `p1,p2`/`q1,q2` as mm⁻¹ in practice — the spec, the
  conversion paper, and the `otrk_math` manuscript all currently *state*
  mm⁻²/`F²`, and (per §3) likely share one original error rather than being
  independent confirmations of anything. SQ-CV-06 remains open pending a
  reply from the spec authors; this file adds supporting evidence, it does
  not substitute for that reply.
- **Not done** (per this task's scope): no change to
  `DistortionConversion.lean`, `DistortionConversionCorrected.lean`,
  `docs/specification-questions.md`, or any upstream/reference file. If this
  evidence is judged sufficient to act on, the next step would be updating
  SQ-CV-06's status and/or escalating with this reference-implementation
  cross-check attached — a decision left to the user.

**Update:** the single hand-picked example in §6 was extended into a
systematic sweep against the real, compiled `cv2.projectPoints` (not a
reimplementation) across 5 focal lengths, independently-signed `p1,p2`
pairs, simultaneous radial distortion, and asymmetric off-axis points — see
[`opencv-projectpoints-cross-check.md`](opencv-projectpoints-cross-check.md).
