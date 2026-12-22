# Ambiguity Register: `otrk-manuscript-principal-point-identity`

## Candidate ambiguities considered

1. **Which exact variable correspondence to use (a↔w vs. a↔w_shader, etc.)?**
   Resolved before any Lean code: the manuscript's own derivation
   (tex:917-928) and `PrincipalPointConversion.lean`'s docstring both state
   the correspondence explicitly (`a_x`=sensor mm width ↔ `w`; `b_x`=pixel
   width ↔ `w_shader`; `c̄_x`=OpenCV principal point ↔ `cx`; `s_x`=projection
   offset ↔ `ΔPx`). No ambiguity — both documents name the same quantities
   under different symbols, not different quantities.

2. **Should this theorem import `PrincipalPointConversion.lean` to refer to
   its conclusion directly, rather than restating the shape inline?**
   Not ambiguous — resolved by explicit user instruction: keep this
   separate from the existing proof suite, do not import or modify that
   file. The capsule and statement-audit record the correspondence in
   prose/comments instead.

3. **Should the y-axis analogue (`s_y`, `ΔPy`) also be stated?**
   Considered and deferred, not ambiguous: the manuscript's y-axis formula
   (tex: `s_y = a_y(c̄_y/b_y - 1/2)`) is the same shape with different
   variable names — proving it would be a near-duplicate of the x-axis
   theorem, not a new mathematical question, and the Phase 2 plan scoped
   this capsule to "one small Lean lemma" for the x-axis case as
   representative. Not pursued further per "do not formalize unnecessarily."

No ambiguity pressure arose during implementation (single tactic block,
no surprises, no need to split slices).
