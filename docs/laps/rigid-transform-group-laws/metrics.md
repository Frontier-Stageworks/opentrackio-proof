# LAPS Metrics

<!-- Backfill status: current -->

## Task

- Task slug: rigid-transform-group-laws
- Date: 2026-12-22
- Repo commit: 8fc4043 (at /laps-start invocation)
- LAPS version: n/a (skill version not separately tracked)
- Model: claude-sonnet-5
- Command: laps-start
- Task bucket: theorem proving (group laws), following a conceptual-modeling
  resolution (Lean-Way Model Pass) within the same session

## Outcome

- Final Lean command: `lake env lean camera_pose/RigidTransform.lean` (exit
  0); `lake build` (8415 jobs, success)
- Passed: yes
- No sorry/admit/unauthorized axiom: yes (`#print axioms` →
  `[propext, Classical.choice, Quot.sound]` only, all 6 theorems)
- Proof review passed: yes (accepted, no qualifications)
- Accepted theorem count: 6 (`compose_rot_coe`, `compose_apply`,
  `compose_assoc`, `inverted_compose_self`, `compose_inverted_self`,
  `rotZ90_mem`), plus 2 anti-vacuity `example`s
- Remaining errors: none

## Process

- Lean runs: ~14 (`lake env lean` invocations during Stop 3, per
  proof-run-log.md's 8 logged failure/fix iterations plus intermediate
  re-checks, plus 1 whole-repo `lake build`, plus 1 temporary `#print
  axioms` run)
- Failed tactic attempts: 8, all logged with classification in
  proof-run-log.md (1 missing import, 1 wrong module path, 1 noncomputable
  marker, 2 rewrite-direction/pattern mismatches, 1 wrong tactic for
  structure-equality closing, 1 elaboration-ambiguity on `⁻¹`, 1 cast-lemma
  mismatch)
- Repeated tactic paths: 0 (each failure led to a distinct, classified fix;
  no blind retries of the same tactic)
- Algebra stops: 0 (no two-failure/two-rewrite tripwire triggered — every
  failure was goal-shape/elaboration, resolved by inspection within one
  retry each)
- Proof stops: 0
- Conceptual stops: 0
- Diagnostic stops: 0
- Statement-change stops: 0
- Proof strategy reversals: 0 (one internal realization fix to `inverted`,
  not a strategy reversal — the theorem statements and overall approach
  were unchanged throughout)
- Slice-boundary stops: 0
- Phase-order stops (pre-gate proof planning incidents): 0 — Mathlib
  model-fit lookups (specialOrthogonalGroup, mulVec lemmas) were performed
  as explicitly-allowed Lean-Way Model Pass grounding before the gate, not
  proof-strategy selection; recorded here for transparency, not counted as
  a violation
- Theorem lookup count: 2 targeted greps pre-gate (UnitaryGroup.lean,
  Matrix/Mul.lean) plus ~3 more during Stop 3 (mulVec_neg,
  mem_specialOrthogonalGroup_iff usage, coe-mul/coe-one behavior)
- Artifact rewrites: 1 (metrics.md itself, updated from "pending" to final
  values in this same pass — expected, not a churn signal)
- Human interventions: 1 (user supplied explicit architectural preferences
  — Mathlib-native types, type-carried invariants, proper-rotation/
  reflection distinction, Stagehand/libsurvive forward-compatibility —
  ahead of the Model Pass, which this pass evaluated rather than assumed)
- Human interruptions (user corrections mid-session): 0
- Tokens or transcript length, if available: not tracked
- Wall-clock time, if available: not tracked

## Semantic review

- Statement drift: no
- Definition/model mismatch: no
- Vacuity concern: no (see Anti-Vacuity Audit, proof-capsule.md)
- Proxy property concern: no
- Hidden assumption concern: no — all invariants are type-carried, no
  hidden predicate assumptions

## Lemmas

- Helper lemmas added: 0 so far (none planned beyond the stated theorem
  family — proof-plan.md identifies existing Mathlib lemmas to cite, not
  new project-local helpers)
- Reused later: n/a yet
- Local/private/public appropriate: n/a yet
- Lemma quality notes: n/a yet

## Artifact discipline

- Proof capsule before proof: yes
- Proof plan before tactics: yes
- Run log updated: yes
- Slice checkpoint emitted: yes (below)
- Proof review after final Lean check: yes
- Artifacts stale: no (all updated after the final code change)

## Score

- Outcome: 2 (fully proved, kernel-checked, no placeholders)
- Semantic alignment: 2 (source-text-agreement, no drift, OBJ-002's
  near-definitional status honestly labeled rather than oversold)
- Process discipline: 2 (every failure classified before the next attempt;
  no tripwires triggered; no fake progress)
- Human intervention: 2 (one substantive, productive intervention — the
  user's upfront architectural preferences, evaluated rather than assumed,
  and confirmed correct by concrete Mathlib evidence; not a correction of
  an agent error)
- Lemma quality: 2 (no project-local helper lemmas needed beyond local
  `have`s; all closing facts came from existing Mathlib lemmas, appropriately
  scoped)
- Artifact freshness: 2 (all artifacts updated after the final Lean check,
  in this same pass)
- Total: 12/12

## Exportability Metrics

- Tactic source: Lean 4 core + Mathlib — confirmed (proof-review.md §
  Exportability check)
- Custom tactics introduced: no
- Custom tactics authorized: n/a
- Anti-vacuity audit performed: yes (proof-capsule.md; re-confirmed
  post-proof in proof-review.md §I)
- Concrete witness provided: yes — Lean-checked (`rotZ90_mem` and both
  anti-vacuity `example`s compile)
- Invariant placement reviewed: yes (statement-audit.md)
- Reusable technique documented: yes — "Lift group laws through a Mathlib
  Submonoid/Group subtype" (proof-plan.md)
- Mathlib-only claim: confirmed (proof-review.md)
- Exportability verdict: clean

## Notes

- What worked: direct inspection of the vendored Mathlib source (rather
  than relying on memory of Mathlib's API) found `Matrix.
  specialOrthogonalGroup` and confirmed its free `Group` instance before
  committing to the modeling approach — this substantially de-risked the
  AMB-CP-03/04 decision, and the resulting proofs were short (no file beyond
  ~175 lines, 6 theorems) precisely because the type-level invariant choice
  paid off as predicted.
- What failed: several rewrite-direction and coercion-ambiguity mistakes
  during Stop 3 (see proof-run-log.md) — none were modeling errors; all
  were routine Lean elaboration/lemma-direction issues, resolved by reading
  the exact error and the cited lemma's actual statement rather than
  guessing a second time.
- Candidate LAPS improvement: the proof-plan's assumed direction for
  `Matrix.mulVec_mulVec` was wrong in the prose (plan said "may need `.symm`
  or argument reorder" — the actual issue was a coercion-through-product
  step the plan didn't anticipate). Future proof plans involving a
  `Submonoid`/subtype-wrapped matrix should explicitly flag "coercion must
  be pushed through multiplication before mulVec lemmas apply" as a named
  planning step, not just "find the right lemma."
