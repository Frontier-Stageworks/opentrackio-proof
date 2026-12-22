# Investigation Plan: Remaining `otrk_math` Findings (§6 of `reference-index-otrk-math.md`)

Phase 2 of a 4-phase investigation (Discovery → Planning → LAPS execution →
Findings). Covers the four items in
[`reference-index-otrk-math.md`](reference-index-otrk-math.md) §6 that
weren't already resolved by
[`tangential-units-cross-check.md`](tangential-units-cross-check.md) /
[`opencv-projectpoints-cross-check.md`](opencv-projectpoints-cross-check.md)
(those two already fully covered §6 item 2's tangential-conversion half).

## Phase 1 summary (full detail in `otrk-math-remaining-findings.md` §1–4)

| # | Finding | Discovery-phase result |
|---|---|---|
| 1 | Quaternion `Re/Im` sin/cos swap in manuscript prose | Confirmed as a documentation-only typo. The code (`algebra.h:444-449`) implements the standard, correct convention; verified numerically (right-hand rule, norm preservation, composition homomorphism all hold). Quantified what the manuscript's literal prose would silently produce if followed: a rotation by `(180°−θ)` instead of `θ` — confirmed exactly at `θ=60°`. |
| 2 | Principal-point conversion, manuscript vs. our corrected proof | Confirmed agreement. The manuscript's literal formula (tex:917-928) is algebraically identical to `PrincipalPointConversion.lean`'s corrected form, and to the official `OpenCV_to_OpenTrackIO.pdf`'s "corrected version as of 2025-09-02" — all three agree to floating-point precision on a numeric example, and all three clearly disagree with the buggy (pre-correction) formula our proof refuted. |
| 3 | Overscan rigor gap | Not a discrepancy — a scope gap the manuscript doesn't claim to fill. Re-reading the actual OpenLensIO spec equations (8) vs (15) pinpoints `SQ-OL-02`'s asymmetry more precisely than the existing entry does (Eq 15, the FOV-model overscan equation, uses the *projection-matrix* model's `ε_d − ΔC − ΔP` argument instead of its own section's `ε'_d − ΔC` convention established two equations earlier — most likely a copy/paste slip between Eq 8 and Eq 15, not a principled difference). The manuscript's own `σ̄/σ̂` max-of-two-forms treatment solves a different, already-proven-equivalent folded/unfolded question and does not resolve this. |
| 4 | `M4⁻¹` is an approximation, not an exact inverse | Confirmed and quantified. Running the real `lens.cpp` with the standard first-order series-inverse coefficients (`k=−l, g=−h`) at realistic magnitudes (OpenCV-style `k1=0.02, k2=−0.004, p1=0.003, p2=−0.0015` at `F=25mm`) shows the round-trip gap `M4⁻¹(M4(x))−x` growing monotonically from `~7×10⁻⁸mm` at `r=1mm` to `~0.012mm` at `r=24mm` — small near the axis, non-negligible at the field edge, consistent with a higher-order (not exact) inverse. |

## Phase 2 — per-finding disposition

### Finding 1 (quaternion convention): **no formalization**

- **Classification**: documentation error (manuscript prose), not a code bug
  and not a gap in any existing proof.
- **Why no Lean work**: the claim at stake — "is there a typo" — is already
  settled by direct textual comparison plus the numerical check in Phase 1.
  There is no existing Lean model of 3D camera pose/quaternions in this
  repository to check the claim *against* (`reference-index-otrk-math.md`
  §5: "`M1`/`M2`/`M7`/`M8` ... not covered by any existing proof"). Building
  one — a full quaternion-rotation algebra with a composition-homomorphism
  theorem — would be a substantial new formalization project answering a
  *different*, much bigger question ("is `otrk_math`'s whole pose pipeline
  correct") than the one actually flagged ("is this one sentence a typo").
  Per the task's "do not formalize claims unnecessarily," that larger
  project is out of scope here; it would need its own capsule if ever
  undertaken, motivated by its own need, not retrofitted onto a documentation
  typo.
- **Success criterion met**: numeric confirmation (Phase 1, `check_quaternion.cpp`)
  that the code is self-consistent and standard, and a concrete
  demonstration of what follows from the manuscript's literal prose.
  Nothing further needed.

### Finding 2 (principal-point conversion): **one small Lean lemma, via LAPS**

- **Classification**: substantive-but-small mathematical question — does an
  external, independently-written document's specific formula match our
  already-proven general theorem — with a crisp, provable, bounded claim.
- **Claim to formalize**: the manuscript's literally-written formula
  `s_x = a·(c/b − 1/2)` is algebraically identical to our
  `PrincipalPointConversion.lean`'s corrected-theorem conclusion
  `ΔPx = (a/b)·(c − b/2)`, for `b ≠ 0` — i.e. a transcription-fidelity
  check between two syntactically different but intended-equal expressions,
  not a rederivation of the conversion itself (that's already proven).
- **Necessary definitions/assumptions**: none beyond `ℝ` and `b ≠ 0`
  (division well-defined). No new structures — reuses the existing
  `PrincipalPointConversion.lean` statement shape as the target to match,
  without importing or modifying that file (kept separate per the task's
  instructions).
- **Supporting lemmas**: none — this closes by `field_simp`/`ring` in one
  step; flagging it explicitly here so LAPS's own process doesn't have to
  rediscover that it's a one-step algebra fact and over-invest tactics.
- **Numerical test**: already done in Phase 1 (inline arithmetic), later
  preserved as `battery-tester/otrk_math_cross_check/principal_point_numeric/check_principal_point.py`
  — included as a companion sanity check alongside the proof, not a
  substitute for it.
- **Priority**: low effort, high clarity value — gives reviewers a
  machine-checked "the manuscript's specific written formula is NOT the
  known-buggy one" statement instead of an eyeballed comparison.
- **Success criteria**: a single theorem compiles (standard Mathlib axioms
  only, no `sorry`, no `native_decide`), stated and proved in a **new** file
  outside every existing `lean_lib` target's directory, so it cannot be
  mistaken for part of the audited proof suite.

### Finding 3 (overscan): **no formalization — explicitly excluded by existing policy**

- **Classification**: scope gap / specification ambiguity, already tracked.
- **Why no Lean work**: `docs/specification-questions.md` SQ-OL-02 already
  states, in the repository's own words, "No overscan theorems are
  attempted in this repository until this asymmetry is resolved by the
  specification." Formalizing `otrk_math`'s overscan definitions now would
  contradict that standing decision, and would not actually resolve SQ-OL-02
  — the manuscript's `σ̄/σ̂` construction answers a different, already-settled
  question (folded vs. unfolded `M3`/`M5`, proven equivalent) rather than
  OpenLensIO's own Eq-8-vs-Eq-15 inconsistency. The refined
  characterization of that inconsistency (Phase 1, item 3) is offered as
  supporting context for whoever eventually revisits SQ-OL-02 — not acted on
  here, and SQ-OL-02's status is left untouched as instructed.
- **Numerical test**: none planned; there is no candidate correct formula to
  validate yet (that's precisely what's blocked on the spec authors).

### Finding 4 (`M4⁻¹` approximate inverse): **no new formalization — numerical evidence only**

- **Classification**: already a substantive open question, but already
  formally tracked (`SQ-OL-07`, open; `docs/laps/nonconstructive-left-inverse/`).
- **Why no new Lean work**: formalizing "the round-trip gap is `O(r^4)`" (or
  any sharper bound) for the *general* 6-radial/2-tangential Brown-Conrady
  series would be new infrastructure duplicating/extending
  `nonconstructive-left-inverse`'s existing scope, which is already the
  right home for it if and when it's tackled — not something to bolt onto
  this reference-repo cross-check. Opening a second, parallel investigation
  of the same open question under a different name would fragment, not
  strengthen, the evidence trail.
- **What this investigation adds instead**: a concrete, reproducible,
  realistically-scaled numerical measurement (Phase 1, item 4) of the
  round-trip gap using the real `lens.cpp`, giving SQ-OL-07 a quantified
  illustration to cite instead of only a qualitative "approximation, not
  exact inverse" statement. Filed as numerical evidence, not a proof.

## Dependencies and ordering

- Finding 2's Lean lemma has no dependency on any other finding; it can be
  executed immediately via LAPS.
- Findings 1, 3, 4 have no Lean deliverable in this pass — their Phase 3 is
  "none," and Phase 4 reports the Phase 1 numerical evidence directly.

## Overall success criteria for this investigation

- Every one of the four §6 items has an explicit, justified disposition
  (formalize / don't), not a default "formalize everything" sweep.
- The one Lean deliverable (finding 2) is produced via the existing LAPS
  skill/process, not an ad hoc proof script, and lives outside the existing
  proof suite's directories.
- No existing proof, spec document, or upstream/reference file is modified.
- `docs/specification-questions.md` statuses are unchanged (SQ-OL-02,
  SQ-OL-07, SQ-CV-06 all untouched).
