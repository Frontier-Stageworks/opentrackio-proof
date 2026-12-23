# LAPS Metrics

<!-- Backfill status: current -->

## Task

- Task slug: transform-chain-composition
- Date: 2026-12-22
- Repo commit: 6dc0a70 (at /laps-start invocation)
- LAPS version: n/a
- Model: claude-sonnet-5
- Command: laps-start
- Task bucket: theorem proving (list-fold semantics over an established group)

## Outcome

- Final Lean command: `lake env lean camera_pose/TransformChain.lean`
  (exit 0); `lake build` (8417 jobs, success)
- Passed: yes
- No sorry/admit/unauthorized axiom: yes (`#print axioms` →
  `[propext, Classical.choice, Quot.sound]` only, all 12 theorems)
- Proof review passed: yes (accepted, no qualifications)
- Accepted theorem count: 12 (compose_id, id_compose, apply_id, mul_def,
  one_def, inv_def, chainApply, chain_split, rotX90_mem,
  compose_not_comm_witness, rotated_translation_witness,
  chain_reversal_witness), plus the Group instance (and Mul/One/Inv)
- Remaining errors: none

## Process

- Lean runs: ~6 (initial draft, 4 classified-failure fixes per
  proof-run-log.md, final clean check, plus `lake build` and a temporary
  `#print axioms` run)
- Failed tactic attempts: 4, all logged with classification in
  proof-run-log.md (2 syntactic-vs-definitional `*`/`1` unfolding
  mismatches, 1 malformed `congrArg` term syntax, 1 manually-mistyped
  `have` goal)
- Repeated tactic paths: 0
- Algebra stops: 0
- Proof stops: 0
- Conceptual stops: 0
- Diagnostic stops: 0
- Statement-change stops: 0
- Proof strategy reversals: 0
- Slice-boundary stops: 0
- Phase-order stops: 0 — pre-gate grounding was limited to inspecting
  Mathlib's `Group`/`List.prod` API (explicitly allowed Lean-Way Model Pass
  grounding), not proof-strategy selection
- Theorem lookup count: 3 pre-gate greps (`Group`/`DivInvMonoid` class
  defs, `List.prod_cons`/`prod_append`/`prod_nil` presence, import
  convention check)
- Artifact rewrites: 0 (this metrics.md update itself, expected)
- Human interventions: 1 (user's detailed scope directive — composition
  order, noncommuting rotations, rotated offsets, mounting transforms,
  mutation tests, representation-independence — shaped the Lean-Way Model
  Pass's `Group`/`List.prod` design directly)
- Human interruptions: 0
- Tokens or transcript length: not tracked
- Wall-clock time: not tracked

## Semantic review

- Statement drift: no
- Definition/model mismatch: no
- Vacuity concern: no (anti-vacuity audit in proof-capsule.md; to be
  re-confirmed post-proof)
- Proxy property concern: no
- Hidden assumption concern: no

## Lemmas

- Helper lemmas added: 6 (`compose_id`, `id_compose`, `apply_id`,
  `mul_def`, `one_def`, `inv_def`) — each with an explicit, stated role
  (identity laws for the Group instance; bridges from typeclass notation
  to concrete definitions)
- Reused later: expected yes (OBJ-003's quaternion `Group` instance will
  reuse this slice's "promote to `Group`" technique, and likely needs
  analogous `mul_def`/`one_def`/`inv_def` bridges of its own)
- Local/private/public appropriate: yes
- Lemma quality notes: `mul_def`/`one_def`/`inv_def` turned out to be
  necessary, not merely convenient — two of the four logged failures
  (proof-run-log.md items 1-2) were exactly the gap these three lemmas
  close; worth recording as a standing pattern whenever a project-local
  `Mul`/`One`/`Inv` instance wraps an existing `def`.

## Artifact discipline

- Proof capsule before proof: yes
- Proof plan before tactics: yes
- Run log updated: yes
- Slice checkpoint emitted: yes (below)
- Proof review after final Lean check: yes
- Artifacts stale: no

## Score

- Outcome: 2 (fully proved, kernel-checked, no placeholders)
- Semantic alignment: 2 (ordering convention explicitly verified against
  two independent sources before any theorem was written, not assumed)
- Process discipline: 2 (every failure classified before the next attempt;
  no tripwires; the plan's anticipated "hard step" matched the actual one)
- Human intervention: 2 (the user's detailed, specific directive — order,
  noncommutativity, rotated offsets, mounting, mutation tests,
  representation-independence — was evaluated and incorporated into the
  design, not merely followed mechanically; it directly produced the
  Group/List.prod insight)
- Lemma quality: 2 (every helper lemma has a stated role; the three
  bridging lemmas were a genuinely reusable pattern, now documented)
- Artifact freshness: 2 (all updated after the final Lean check)
- Total: 12/12

## Exportability Metrics

- Tactic source: Lean 4 core + Mathlib — confirmed
- Custom tactics introduced: no
- Anti-vacuity audit performed: yes (proof-capsule.md; re-confirmed
  post-proof in proof-review.md §I)
- Concrete witness provided: yes — Lean-checked (3 witness theorems compile)
- Invariant placement reviewed: yes (statement-audit.md — no new invariant)
- Reusable technique documented: yes — "promote compose/id/inverted to a
  Group instance for free fold semantics" (proof-plan.md), plus the new
  "bridge Mul/One/Inv instances back to their concrete defs with `:= rfl`
  lemmas" pattern (recorded above)
- Mathlib-only claim: confirmed (proof-review.md)
- Exportability verdict: clean

## Notes

- What worked: packaging `RigidTransform` as a `Group` made `chain_split`
  (the "well-definedness at arbitrary length" claim) a one-line citation
  of `List.prod_append` instead of a from-scratch induction — the design
  choice paid off exactly as planned.
- What failed: underestimated, in the proof plan, how often proofs would
  need to cross the boundary between typeclass notation (`*`, `1`, `⁻¹`)
  and the concrete `compose`/`id`/`inverted` definitions — this cost two
  of the four logged failures and is now captured as a named pattern
  (`mul_def`/`one_def`/`inv_def`) for reuse in OBJ-003.
- Candidate LAPS improvement: when a proof plan proposes wrapping an
  existing `def` in a new typeclass instance (`Mul`, `Group`, etc.), the
  plan should explicitly list "add `:= rfl` bridging lemmas for each new
  instance operation" as a planned step, not something discovered only
  during Stop 3.
