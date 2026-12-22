# Ambiguity Register: `overscan-asymmetry`

## Candidate ambiguities considered

1. **Should Theorem 2 be a universal (∀) statement — "for all `w,h,ΔC,ΔP,k,p`
   with `ΔP≠0`, the naive procedure undercovers" — rather than a concrete
   witness?**
   Considered and rejected before writing any Lean code. A fully general
   statement would need to formalize "the supremum of `|U(·)|` over a
   rectangle" (via `IsGreatest`/`sSup`/compactness arguments establishing
   the max is attained and located at a boundary/corner for this class of
   `U`), which is a substantially larger undertaking than this
   investigation's scope — real-analysis infrastructure not currently
   present anywhere in `openlensio_semantics`, and disproportionate to a
   finding whose purpose is to demonstrate *that a failure mode exists*,
   not to characterize it completely. The concrete witness (Theorem 2 as
   scoped) fully establishes existence without this machinery. Per "do not
   formalize unnecessarily" — explicitly the user's own instruction for
   this task.

2. **Should Theorem 1 also relate Eq (8) to Eq (15), not just Eq (15) to
   Eq (10)'s convention?**
   Not pursued. Eq (8) and Eq (15)-literal are *definitionally* the same
   shape (differ only in which scalar name, `Ω` vs `Ω'`, multiplies the
   identical `U(ε_d−ΔC−ΔP)`) — relating them would be `rfl`-after-renaming,
   not a theorem with content. The content-bearing claim is Theorem 1 as
   scoped: Eq (15)-literal vs. Eq (10)'s own convention.

3. **Should `Ω'` carry a positivity or nonzero hypothesis?**
   Checked during drafting: not needed. The identity holds unconditionally
   (both sides use the identical `1/Ω'` scalar factor, so it cancels out of
   the equality regardless of its value, including the degenerate `Ω'=0`
   case where Lean's total division gives `1/0=0` on both sides equally).
   Not an ambiguity requiring a stop — resolved by inspection before coding.

4. **Can `FovModel.lean`'s `undistortPoint_congr` be imported directly?**
   No — it is declared `private`, scoped to that file only. Resolved by
   writing a local 3-line equivalent (`subst; rfl`) in the new file, per
   the dispatching instructions; this is a restatement of a trivial fact
   Lean's privacy rules block reuse of, not a modification of `FovModel.lean`.

(To be updated after implementation if any ambiguity pressure arises during
tactic work — see `proof-run-log.md` for the actual implementation record.)

## Follow-up: Theorem 3 (`naive_domain_undercovers_entire_rectangle`)

5. **Should the universal bound be generalized beyond the fixed `k=(1,0,0,0,0,0),
   p=zero`, or beyond the specific rectangle `[-2,2]×[-1,1]`?**
   Not pursued, by design — this follow-up is scoped by the `laps-audit`
   that motivated it (Finding 2) to exactly strengthen the *existing*
   witness's specific case, not to produce a fully general
   `∀ k,p,w,h,...` theorem. A fully general version would need the same
   real-analysis/compactness machinery item 1 (above) already excluded.

6. **Should the bound constant (`12`) be stated as a separate named lemma,
   reusable elsewhere?**
   Considered and rejected: `12` is specific to this `k,p` pair and has no
   independent reuse value elsewhere in the file or capsule — kept as a
   local `have` inside the one theorem that needs it, per the Local-First
   Rule, not promoted to a project-level lemma.

(To be updated after implementation if any ambiguity pressure arises during
tactic work for Theorem 3 — see `proof-run-log.md`.)

## Follow-up: Theorems 4-6 (y-axis bounds + exact `Ω` corollary)

7. **Should `naive_rectangle_axis_bounds`'s x-half re-derive the bound
   from scratch, or should `naive_domain_undercovers_entire_rectangle` be
   modified to expose its internal `≤12` fact for reuse?**
   Re-derive from scratch, in the new theorem. Modifying Theorem 3 (even
   just to extract an internal `have` into a reusable lemma) is explicitly
   forbidden by this task's "preserve all existing theorems" instruction —
   the small duplication of the x-half proof is the correct, lower-risk
   choice over touching an already-accepted theorem.

8. **Should the asymmetric correct-rectangle domain (`-3≤q.x≤1`) be
   restated via a symmetric shifted variable (e.g. `q.x+1`, matching
   `|q.x+1|≤2`) to reuse the exact same hint-term shape as the naive
   rectangle's proof?**
   Not pursued — stating the domain directly as `-3≤q.x∧q.x≤1` (matching
   how the rectangle is already described in prose throughout the
   investigation doc and in `naive_domain_undercovers_witness`'s choice of
   `b=(-3,1)`) is clearer for a reader checking the statement against the
   prose, even though it costs slightly different `nlinarith` hint terms
   (`(q.x+3)*(1-q.x)≥0` instead of a reused `(2-q.x)*(2+q.x)≥0` shape).
   Clarity of the statement was prioritized over tactic-proof symmetry.

9. **Should `aspectPreservingOverscan` be stated with a `h≠0` hypothesis?**
   Checked during drafting: not needed for this capsule's use — both
   concrete invocations use `h=2≠0`, and no universal theorem over
   arbitrary `h` is being stated (per the "do not broaden" instruction), so
   there is no call site where `h=0` could arise. Division by zero would
   silently give `0` for such a call under Lean's total division, which
   would be a problem for a *general* theorem but is irrelevant here since
   no such theorem is stated.

(To be updated after implementation if any ambiguity pressure arises during
tactic work for Theorems 4-6 — see `proof-run-log.md`.)
