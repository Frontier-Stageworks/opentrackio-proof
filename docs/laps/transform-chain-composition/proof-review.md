# Proof Review — Transform-Chain Composition

Slug: `transform-chain-composition`. Date: 2026-12-22. Self-review per
LAPS Stop 4.

## A. Scope-appropriate verification command

Scope: single-file acceptance for `camera_pose/TransformChain.lean`, plus
whole-repo regression check (not re-reviewing the four existing proof
projects or the already-reviewed `RigidTransform.lean`).

- `lake env lean camera_pose/TransformChain.lean` — exit 0, no warnings.
- `lake build` — `Build completed successfully (8417 jobs)`.

Both recorded in `proof-run-log.md`.

## B. Final classification consistency

Known and recorded, not "unknown." Final classification: plain
**accepted**.

## C. Required Action split

- Semantic proof action: none.
- Verification/build action: none.
- Process evidence action: none.

## D. Executable command evidence

```sh
lake env lean camera_pose/TransformChain.lean
lake build
grep -REn --include="*.lean" --exclude-dir=".lake" "sorry|admit|set_option warn\.sorry|^unsafe|^partial" camera_pose/
git status --short
```

All run, results in `proof-run-log.md`.

## E. Exhaustive theorem audit

- Exact inventory method: direct enumeration of the file.
- Exact declaration count: **12 theorems** (`RigidTransform.compose_id`,
  `RigidTransform.id_compose`, `RigidTransform.apply_id`,
  `RigidTransform.mul_def`, `RigidTransform.one_def`,
  `RigidTransform.inv_def`, `chainApply`, `chain_split`,
  `RigidTransform.rotX90_mem`, `RigidTransform.compose_not_comm_witness`,
  `RigidTransform.rotated_translation_witness`,
  `RigidTransform.chain_reversal_witness`); **4 instances** (`Mul`, `One`,
  `Inv`, `Group` on `RigidTransform`); **4 defs/abbrevs**
  (`RigidTransform.rotX90`, `RigidTransform.pZ`, `RigidTransform.pX`,
  `TransformChain`).
- Exact file count: 1 (`camera_pose/TransformChain.lean`).
- Declaration kinds: as listed; no `private`, no generated/test
  declarations.

## F. Epistemic and semantic classification

- `formal-status`: **proved** (all 12 theorems; axioms confirmed
  `[propext, Classical.choice, Quot.sound]` only).
- `semantic-status`: **accepted**. `chainApply`/`chain_split` directly
  formalize the manuscript's n-fold composition claim (L188-203), with the
  list-ordering convention explicitly verified (not assumed) against both
  the manuscript and `main.cpp` in `statement-audit.md`. The three witness
  theorems directly formalize the user's explicit request to distinguish
  correct composition from reversed/incorrectly-accumulated alternatives.
- Epistemic role: `chainApply`/`chain_split` are `formalized-existing-result`
  (manuscript/code both state this construction, now kernel-checked); the
  order-sensitivity witnesses are `consistency-check`-flavored mutation
  tests (showing a plausible wrong alternative diverges), not claims about
  a cited external result.
- Evidence scope: `source-text-agreement` (manuscript L188-203,
  `main.cpp:370-379`) for `chainApply`/`chain_split`; `internal-formal-
  consistency` for the witness theorems (concrete counterexamples checked
  against this slice's own definitions, not an external source).

## G. Kernel status, forbidden constructs, statement/definition changes

- Kernel status: all 12 theorems proved; no `sorry`/`admit`.
- Forbidden constructs: none (`grep` confirmed). No custom tactics,
  `unsafe`, `partial`, unauthorized `axiom`.
- Unauthorized statement changes: none — all theorem statements match
  `proof-capsule.md`'s Formal Statement section in shape (the final `Mul`/
  `One`/`Inv`/`Group` instance structure and the `mul_def`/`one_def`/
  `inv_def` bridging lemmas were implementation-detail additions
  discovered necessary during Stop 3 — see proof-run-log.md items 1-2 —
  not anticipated verbatim in the capsule's Lean sketch, but within the
  capsule's explicitly "Allowed Changes" list, which named the `Group`
  instance and its prerequisites).
- Unauthorized definition changes: none. `camera_pose/RigidTransform.lean`
  confirmed untouched (§D, `git status`).

## H. Hypothesis justification, load-bearing definition alignment, hard step

- No hypotheses beyond typing in the structural theorems (by design,
  continuing OBJ-001's pattern); witness theorems are existentials/
  inequalities with no preconditions.
- Load-bearing definitions align exactly with their names: `TransformChain`
  is literally `List RigidTransform`, no hidden invariant; the `Group`
  instance's fields are exactly OBJ-001's already-reviewed theorems,
  re-exposed, not re-derived differently.
- The hard step: `chainApply`'s `cons` case (bridging `*` back to
  `compose` before `compose_apply` could apply) and the witness theorems'
  concrete numeric matrix/vector evaluations — both correctly anticipated
  in the proof plan's "expected hard step" fields, not hidden behind broad
  automation (`simp only` with named lemmas; `simp`/`norm_num`-style
  evaluation only on the bounded, finite 3×3/3-vector witness
  computations, never on the general structural theorems).
- `chain_split := List.prod_append` is a direct citation, explicitly
  labeled as such in both the proof plan and the source comment — not
  presented as new proof work.

## I. Anti-vacuity audit (re-confirmed post-proof)

1. `compose_not_comm_witness`: kernel-checked — `pZ` (90°-about-z) and
   `pX` (90°-about-x) are both genuine, independently-verified proper
   rotations (`rotZ90_mem` from the prior slice, `rotX90_mem` new here),
   and their composition is shown to differ by order at the concrete
   matrix entry `(0,2)`.
2. `rotated_translation_witness`: kernel-checked — the correct `compose`
   and the "unrotated sum" alternative differ at coordinate `0` of the
   translation component for a concrete nonzero rotation and translation.
3. `chain_reversal_witness`: kernel-checked — reuses witness 1 directly,
   confirming `[pZ,pX].prod ≠ [pZ,pX].reverse.prod`.
4. No hypothesis implies `False` (none present).
5. No conclusion is trivially `True` (all are specific inequalities between
   distinct, computed values).

## Anti-pattern scan

- No broad automation hiding a hard step.
- No helper lemma added as an escape hatch — `mul_def`/`one_def`/`inv_def`
  were anticipated needs (bridging typeclass notation to concrete
  definitions), not speculative scaffolding, and each has an explicit,
  stated role.
- No proxy property proved in place of the intended one.
- `Multiset.prod` was deliberately avoided (would have silently assumed
  commutativity) — confirmed by inspection that only `List.prod` is used
  throughout.
- No test/executable output treated as proof.

## Exportability check

- Tactic source: Lean 4 core + Mathlib (`simp`, `rw`, `exact`, `induction`,
  `ext`, `fin_cases`, `congrArg`, `congrFun`, `norm_num`-adjacent `simp`
  evaluations). No custom tactic declarations in the file (confirmed by
  inspection — only `import`, `open`, `namespace`, `abbrev`, `def`/
  `noncomputable def`, `instance`/`noncomputable instance`, `theorem`).
- **Mathlib-only claim: confirmed.**

## Required Action

- Semantic proof action: none.
- Verification/build action: none.
- Process evidence action: none.

## Final Classification

**Accepted.**
