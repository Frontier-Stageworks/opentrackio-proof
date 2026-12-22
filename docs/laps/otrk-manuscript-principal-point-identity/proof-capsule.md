# Proof Capsule: `otrk-manuscript-principal-point-identity`

## Context

Phase 3 (LAPS execution) of a 4-phase investigation into remaining findings
from `docs/reference-index-otrk-math.md` §6, specifically item 2's
principal-point half (the tangential half was already closed in
`docs/tangential-units-cross-check.md` / `docs/opencv-projectpoints-cross-check.md`).
Plan: `docs/otrk-math-remaining-findings-plan.md`, "Finding 2" section.

This capsule is deliberately **separate** from the existing
`docs/laps/principal-point-conversion/` capsule (which covers
`opencv_opentrackio_proofs/PrincipalPointConversion.lean` itself). Nothing
in that file or capsule is imported, read as a dependency, or modified here.

## Target theorem (plain English)

The `otrk_math` reference manuscript
(`reference/opentrackio/doc/OpenTrackIO_Mathematics.tex:917-928`) writes the
OpenCV→OpenTrackIO principal-point conversion, for the x-axis, as:

```
s_x = a_x * (c̄_x / b_x - 1/2)
```

Our already-proven, already-audited theorem
`opencv_opentrackio_proofs/PrincipalPointConversion.lean`'s
`principal_point_conversion_necessary` concludes, among other things:

```
ΔPx = (w / w_shader) * (cx - w_shader / 2)
```

Phase 1 of this investigation (numeric, `docs/otrk-math-remaining-findings-plan.md`)
already confirmed by direct floating-point evaluation that these two
expressions agree at a concrete data point, and both disagree sharply with
the known-buggy formula `ΔPx = (w/w_shader)*cx` (missing the `-w_shader/2`
term) that `PrincipalPointConversion.lean` itself already refutes
(`buggy_principal_point_conversion_inconsistent`).

What this capsule adds: an **exact**, machine-checked statement of that
algebraic identity — not a floating-point coincidence at one data point —
using the same variable correspondence (`a_x↔w`, `b_x↔w_shader`, `c̄_x↔cx`,
`s_x↔ΔPx`).

## Copied target theorem

```lean
theorem manuscript_principal_point_formula_matches_corrected
    (a b c : ℝ) (hb : b ≠ 0) :
    a * (c / b - 1 / 2) = (a / b) * (c - b / 2) := by
  field_simp
  ring
```

## Objects and parameters

- `a : ℝ` — sensor width in mm (manuscript's `a_x`; `PrincipalPointConversion.lean`'s `w`)
- `b : ℝ` — pixel/shader width (manuscript's `b_x`; `w_shader`)
- `c : ℝ` — OpenCV principal-point x-coordinate, upper-left origin (manuscript's `c̄_x`; `cx`)
- `hb : b ≠ 0` — only hypothesis needed (division well-defined)

## Conclusion

`a * (c/b - 1/2) = (a/b) * (c - b/2)` — the manuscript's literal written
form on the left, the corrected-theorem's conclusion's shape on the right.

## Definitions expected

None. No new types, no new definitions — plain `ℝ` arithmetic.

## Load-bearing definitions

None (see above).

## Validation predicates / decoders / models expected

None — this is not a decoder, model, or protocol task.

## Theorem families expected

Exactly one theorem. No family.

## Executable/packaging artifacts expected

None required by this task. (The corresponding *numeric* check was already
done in Phase 1 using plain Python arithmetic, not Lean — kept as
illustration, not duplicated here as an executable artifact.)
