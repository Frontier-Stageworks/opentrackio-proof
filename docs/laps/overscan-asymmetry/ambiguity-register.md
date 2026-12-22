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
