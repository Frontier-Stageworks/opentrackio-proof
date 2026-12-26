# Ambiguity Register — Quaternion ↔ Rotation-Matrix Equivalence

Slug: `quaternion-rotation-equivalence`. Date: 2026-12-23.

Pointer to `docs/laps/camera-pose-orientation/ambiguity-register.md` (the
parent register) and carries one item forward concretely.

## AMB-CP-01 (quaternion Re/Im convention) — carried forward, re-applied here

Already resolved (documentation-only typo). This objective's `conjAction`
and any axis-angle quaternion constructor must use the code-correct
convention `Re(q)=cos(α/2)`, `Im(q)=sin(α/2)·a` — re-confirmed at the exact
manuscript location during this slice's `statement-audit.md` composition-
order check. No new action needed beyond citing it correctly.

## AMB-QR-01 (new): homomorphism vs. quotient-isomorphism scope

**Status: resolved for this capsule, per explicit user evaluation request**

See `statement-audit.md` for the full analysis. Resolution: target a
rotation-preserving homomorphism plus sign-equivalence (§1-§3); defer
injectivity-up-to-sign, surjectivity, and the literal quotient-group
object. Offered as a recommendation per the user's "evaluate" instruction,
not a unilateral final decision — open to revision if the user disagrees
before `first-slice-contract.md`'s slice is implemented.

## AMB-QR-02 (new): no explicit 9-entry quaternion-to-matrix formula in either source

**Status: open — to be resolved by direct derivation plus numeric
cross-check, not by citing an unverified external formula**

Neither the manuscript nor `algebra.h` states a precomputed closed-form
3×3 matrix in terms of a quaternion's four components — `algebra.h`
computes the rotation via live quaternion multiplication
(`q * ṽ * q.inverted()`) at each call, never materializing a matrix. Any
closed-form formula used in this objective's proofs must be derived (or
cited from standard literature) and then numerically cross-checked against
`algebra.h`'s actual `rotate()` output before being trusted — recorded as
a required completion condition in `first-slice-contract.md`, not an
optional nicety.

## Carry-forward status of other camera-pose-orientation ambiguities

Not touched by this objective: AMB-CP-02 (pan/tilt/roll sign convention,
deferred), AMB-CP-05 (entrance-pupil frame, deferred to OBJ-006), AMB-CP-06
(mounting offset, resolved by OBJ-005), AMB-CP-07 (proper rotation vs.
reflection, resolved by OBJ-001 — reused here unchanged, `ProperRotation3`
is not redefined).
