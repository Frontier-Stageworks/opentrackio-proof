# Proof Review — Slice A (Quaternion ↔ Rotation-Matrix, z-axis)

Slug: `quaternion-rotation-equivalence`. Date: 2026-12-23. Self-review per
LAPS Stop 4. Scope: Slice A only — Slices B/C/D remain unauthorized and
unimplemented, not reviewed here.

## A. Scope-appropriate verification command

- `lake env lean camera_pose/Quaternion.lean` — exit 0, zero warnings
  (proof-run-log.md item 9, resolved before commit), no errors.
- `lake build` — `Build completed successfully (8419 jobs)`.

Both recorded in `proof-run-log.md`, run after the final edit.

## B. Final classification consistency

Known and recorded. Final classification: **accepted**, with zero
warnings (the one stylistic linter note identified during Stop 3 was
resolved before commit — `proof-run-log.md` item 9).

## C. Required Action split

- Semantic proof action: none.
- Verification/build action: none.
- Process evidence action: none.

## D. Executable command evidence

```sh
lake env lean camera_pose/Quaternion.lean
lake build
grep -REn --include="*.lean" --exclude-dir=".lake" "sorry|admit|set_option warn\.sorry|^unsafe|^partial" camera_pose/
git status --short
battery-tester/otrk_math_cross_check/zrotation_quaternion_check/run.sh
```

All run, results in `proof-run-log.md` and
`zrotation_quaternion_check/zrotation_expected_output.txt`.

## E. Exhaustive theorem audit

- Exact inventory method: direct enumeration of `camera_pose/Quaternion.lean`.
- Exact declaration count: **9 theorems** (`unitQuaternion_mul_mem`,
  `unitQuaternion_inv_mem`, `unitQuaternion_neg_mem`,
  `conjAction_sign_invariant`, `zRotMatrix_mem`, `zRotQuat_conjAction_eq`,
  `zRotQuat_mul`, `zRotMatrix_mul`, `zRotQuat_conjAction_hom`); **2
  examples** (anti-vacuity witnesses, unnamed); **4 defs**
  (`pureImag`, `conjAction`, `zRotMatrix`, `zRotQuat`); **4 instances**
  (`Mul`, `One`, `Inv`, `Neg` on `UnitQuaternion`); **1 abbrev**
  (`UnitQuaternion`).
- Exact file count: 1 Lean file, 1 C++ differential-evidence file (not a
  proof, see §F).
- Declaration kinds: as listed; no `private`, no generated/test
  declarations beyond the 2 explicitly-anti-vacuity `example`s.

## F. Epistemic and semantic classification

- `formal-status`: **proved** (all 9 theorems; axioms confirmed Mathlib-
  standard only).
- `semantic-status`: **accepted**, with scope explicitly bounded: this
  slice proves the correspondence/homomorphism/sign-equivalence claims for
  the single-parameter z-axis family only (§1/§2 instance), plus sign-
  equivalence (§3) in full generality. It does **not** establish the
  general-axis case (Slice B), injectivity (Slice C), or surjectivity
  (Slice D) — stated plainly here so this review cannot be mistaken for
  claiming more than it does.
- Epistemic role: `conjAction_sign_invariant` is `formalized-existing-
  result`/`standard-math-domain-application` (the double-cover sign fact
  is standard, general quaternion algebra, not axis-specific — proved here
  for the first time in this repository, not cited from elsewhere in-repo).
  `zRotQuat_conjAction_eq`/`zRotQuat_conjAction_hom` are
  `formalized-existing-result` relative to the manuscript's L227-234
  formula, specialized to one family.
- Evidence scope: `source-text-agreement` (manuscript formula) for the
  Lean theorems; **separately**, `independent-implementation-agreement`
  for the numeric cross-check (`zrotation_quaternion_check/`) — these are
  two different evidence scopes for two different kinds of claims, and
  this review keeps them distinct rather than conflating "the Lean proof
  passed" with "the numeric check matched" into one undifferentiated
  "verified" label (per the user's explicit instruction to maintain this
  distinction).

## G. Kernel status, forbidden constructs, statement/definition changes

- Kernel status: all 9 theorems proved; no `sorry`/`admit`.
- Forbidden constructs: none (`grep` confirmed). No custom tactics,
  `unsafe`, `partial`, unauthorized `axiom`.
- Unauthorized statement changes: none — all theorem statements match
  `first-slice-contract.md`'s 10 included items (the `pureImag` helper and
  the `Neg UnitQuaternion` instance were anticipated as part of item 2's
  "closure" work and item 3's sign-invariance statement, not scope
  additions).
- Unauthorized definition changes: none. `RigidTransform.lean`/
  `TransformChain.lean` confirmed untouched (§D, `git status`).

## H. Hypothesis justification, load-bearing definition alignment, hard step

- No hypotheses beyond typing (continuing the established pattern).
- `UnitQuaternion`'s name matches exactly `‖q‖=1`, nothing more.
  `conjAction`'s name/definition matches the manuscript's formula exactly
  — no claim about its output (SO(3) membership, composition behavior) is
  baked into the definition itself; those are separate, explicit theorems,
  exactly as the semantic contract required.
- The hard step: anticipated correctly in `first-slice-contract.md` as the
  double-angle trigonometric expansion in `zRotQuat_conjAction_eq` — this
  is indeed where the real algebraic content lives (the derivation was
  worked out by hand before writing the Lean proof, confirming the closed
  form `(cosθ·x−sinθ·y, sinθ·x+cosθ·y, z)` is exactly what the quaternion
  conjugation produces — not guessed, derived). Not hidden behind broad
  automation: `simp` unfolds structure, `ring_nf`/`linear_combination`
  close the resulting real-number identities with named hypotheses
  (`hpyth`, `hθ`), not bare `simp`/`aesop` search.
- `noncomm_ring` (not `ring`) was correctly used for the one genuinely
  noncommutative-ring-level identity (`conjAction_sign_invariant`'s
  `(-a)*b*star(-a) = a*b*star a` step) — confirms the Automation Budget's
  planned distinction was actually honored, not just stated.

## I. Anti-vacuity audit (re-confirmed post-proof)

1. `example : conjAction (zRotQuat (π/2)) ![1,0,0] ≠ ![1,0,0]` — kernel-
   checked: a 90° z-rotation genuinely moves the point `(1,0,0)`.
2. `example : zRotQuat π ≠ -(zRotQuat π)` — kernel-checked, using the
   `.imK` component (the `.re` component was tried first and found
   uninformative at this specific angle — see proof-run-log.md item 7;
   this is exactly the kind of check the anti-vacuity audit exists to
   force, and it caught a real near-miss before the proof was trusted).
3. No hypothesis implies `False` (none present in the main theorems).
4. No conclusion trivially `True`: all are specific inequalities/equalities
   between distinct computed values.
5. The numeric cross-check independently confirms non-degeneracy at 6
   further angle/vector pairs (none of which are the identity rotation)
   plus 1 more sign-equivalence instance — differential evidence
   corroborating, not substituting for, items 1-4.

## Anti-pattern scan

- No broad automation hiding a hard step (§H).
- No helper lemma added as an escape hatch — `pureImag` has a stated role
  (fixing an elaboration ambiguity, proof-run-log.md item 1), as do the
  `unitQuaternion_*_mem` lemmas (closure, anticipated in the contract).
- No proxy property proved in place of the intended one.
- Numeric/differential evidence (`zrotation_quaternion_check/`) is clearly
  labeled as such throughout its own README and source comments, never
  presented as a Lean theorem or as part of the kernel-checked result —
  directly satisfying the user's "maintain the distinction" instruction.
- Scope creep check: confirmed no general-axis formula, no injectivity, no
  surjectivity, no quotient construction anywhere in the file (matches
  `first-slice-contract.md`'s Excluded Work exactly).

## Exportability check

- Tactic source: Lean 4 core + Mathlib (`simp`, `rw`, `ext`, `fin_cases`,
  `funext`, `congrArg`, `congrFun`, `ring`/`ring_nf`, `noncomm_ring`,
  `linear_combination`, `nlinarith`, `norm_num`). No custom tactic
  declarations (confirmed by inspection).
- **Mathlib-only claim: confirmed.**

## Required Action

- Semantic proof action: none.
- Verification/build action: none.
- Process evidence action: none.

## Final Classification

**Accepted** (Slice A only; Slices B/C/D remain unauthorized, per
`work-queue.md`).
