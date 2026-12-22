# LAPS Audit: overscan-asymmetry

## Audit Target

- Lean file: `investigations/overscan_asymmetry/OverscanAsymmetry.lean`
- LAPS artifact directory: `docs/laps/overscan-asymmetry/`
- Audit date: 2026-12-22 (follow-up session)
- Audit mode:
  - semantic audit
  - definition/model audit
  - artifact freshness audit
  - anti-spiral audit (n/a — no proof churn occurred)

## Files Inspected

| File | Status | Notes |
|---|---|---|
| `investigations/overscan_asymmetry/OverscanAsymmetry.lean` | present | 165 lines, 2 theorems, 3 definitions, 1 private helper |
| `docs/laps/overscan-asymmetry/proof-capsule.md` | current | theorem statements match the Lean file verbatim (diffed directly) |
| `docs/laps/overscan-asymmetry/statement-audit.md` | current | matches current theorem scope |
| `docs/laps/overscan-asymmetry/proof-plan.md` | current | matches the actual proof shapes used |
| `docs/laps/overscan-asymmetry/proof-review.md` | current | both theorem names present |
| `docs/laps/overscan-asymmetry/proof-run-log.md` | current | both theorem names present, final command recorded |
| `docs/laps/overscan-asymmetry/ambiguity-register.md` | current | item 1's scoping decision (no universal theorem) directly informs finding 3 below |
| `docs/laps/overscan-asymmetry/audit-report.md` | created (this file) | — |

## Lean Check

Command:

```sh
lake build OverscanAsymmetry
```

Result: pass — `Build completed successfully (3293 jobs)` (re-run fresh in this
audit session, not taken from the prior session's record).

Forbidden construct scan:

```sh
grep -nE "sorry|admit|native_decide|unsafe|partial" investigations/overscan_asymmetry/OverscanAsymmetry.lean
```

Result: no matches.

## Definition Inventory Check

| Definition | Intended meaning | Invariants encoded | Invariants deferred | Status |
|---|---|---|---|---|
| `scaleSensorPoint` | scalar multiplication of a `SensorPoint`, models the `1/Ω` step common to Eq 7/8/14/15 | none needed — pure arithmetic wrapper | n/a | pass |
| `fovOverscanCoord_literal` | Eq (15) exactly as printed (unprimed `ε_d`, explicit `−ΔP`) | matches the PDF's literal symbol usage (re-verified against `docs/OpenLensIO_v1-0-1.pdf` p.7 in this audit — see below) | n/a | pass |
| `fovOverscanCoord_selfConsistent` | what Eq (15) would read if it used Eq (10)'s own primed convention | matches Eq (10)'s literal form (`U(ε'_d−ΔC)+ΔC`, minus the `+ΔC` since this is the overscan-scaled variant with no add-back, consistent with how Eq(8) drops Eq(4)'s add-back) | n/a | pass |

Independent re-verification of the PDF source (this audit re-opened
`docs/OpenLensIO_v1-0-1.pdf` pages 6-7 rather than trusting the prior
session's transcription): Eq (15) reads `ε'_{Ω'} = (1/Ω')(U(ε_d−ΔC−ΔP))`,
confirmed unprimed `ε_d` and explicit `−ΔP`, matching `fovOverscanCoord_literal`
exactly. Eq (10) reads `ε'_u = U(ε'_d−ΔC)+ΔC`, confirmed primed `ε'_d`, no
`ΔP`, matching `fovOverscanCoord_selfConsistent`'s inner argument exactly
(the `+ΔC` add-back is correctly omitted in the overscan variant, mirroring
Eq(8)'s omission of Eq(4)'s add-back — not an inconsistency, see
`docs/overscan-asymmetry-investigation.md` §4(a)).

## Theorem Inventory Check

| Item | Result |
|---|---|
| Theorem count in Lean file | 2 |
| Theorem count in artifacts | 2 (both named in every artifact) |
| Names match artifacts | yes |
| Classifications match artifacts | n/a (no DC/FD/CD/PS classification scheme used for this capsule) |
| Newly added theorems reviewed | n/a — no theorems added since last review |
| Final Lean check recorded after last code change | yes — re-run fresh in this audit, no code changed since |

## Semantic Audit Summary

| Check | Result | Notes |
|---|---|---|
| Statement laundering | pass | neither theorem proves a proxy property — see findings below |
| Definition-model mismatch | pass | both new definitions re-verified against the primary PDF source directly in this audit (not just trusting the prior transcription) |
| Comment/formal mismatch | pass | docstrings match proved content; no comment claims a stronger property than what's proved |
| Vacuity | pass, with evidence — see Finding 1 | empirically confirmed, not merely argued |
| Weakened claims | pass | Theorem 2's scope limitation (witness, not universal) is explicitly documented in `statement-audit.md` and `ambiguity-register.md`, not a silent weakening |
| Proxy properties | pass | — |
| Over-strong hypotheses | pass | no hypothesis beyond what each proof needs (checked: `Ω'` carries no unused positivity hypothesis in Theorem 1; `ha`/`hb` in Theorem 2 are exactly the needed domain evidence) |
| Automation hiding hard step | pass | Theorem 1's hard step (`distortion_center_translation_commutes`) is explicit, not hidden in `simp`/`aesop`; Theorem 2's hard step (`Real.sq_sqrt`) is explicit |
| Runtime failure replacing proof | pass | n/a — no runtime constructs in this file |
| Forbidden constructs | pass | none found (see scan above) |

## Material Findings

### Finding 1 — Theorem 1's load-bearing step confirmed empirically, not vacuous

Severity: **informational (no action — confirms acceptance)**

Evidence: attempted `rfl` directly on the isolated claim
`subSensorPoints (subSensorPoints (addSensorPoints ε'_d ΔP) ΔC) ΔP = subSensorPoints ε'_d ΔC`
in a scratch file against the real `FovModel` import:

```
error: Tactic `rfl` failed: The left-hand side
  subSensorPoints (subSensorPoints (addSensorPoints ε'_d ΔP) ΔC) ΔP
is not definitionally equal to the right-hand side
  subSensorPoints ε'_d ΔC
```

Risk: none — this is the desired result. It confirms
`distortion_center_translation_commutes` is genuinely load-bearing in
Theorem 1's proof (actual field arithmetic is required to equate the two
`SensorPoint` arguments), not a decorative citation papering over a
`rfl`-trivial fact. Theorem 1 is **not vacuous**.

Required action: none.

### Finding 2 — Theorem 2's comparison point independently re-verified as the true rectangle maximum, not merely a representative corner

Severity: **informational (strengthens the case for the requested follow-up theorem)**

Evidence: re-derived by hand, independently of the prior session's claim.
For `k=(1,0,0,0,0,0)`, `p=0`: `f(x,y) = (1+x²+y²)·x`. `∂f/∂x = 1+3x²+y² > 0`
for all real `x,y` — `f` is **strictly increasing in `x`** for any fixed
`y`, so over `x∈[-2,2]` the maximum of `f` (for `x≥0`) occurs at `x=2` for
*every* `y`, not only at corners. At `x=2`: `f(2,y)=(5+y²)·2`, strictly
increasing in `y²`, maximized at `|y|=1`. So `(2,±1)` is the **global**
maximum of `|f|` over the *entire* rectangle `[-2,2]×[-1,1]`, not merely
the largest among the four corners (which, by the symmetry `f(-x,y)=-f(x,y)`,
`f(x,-y)=f(x,y)`, are all tied at `±12` as the prior session claimed — now
independently confirmed rather than taken on faith).

Risk: none to the existing theorem — if anything, this strengthens it: the
witness `a=(2,1)` is not just "a corner that happens to work" but the
actual extremal point of the whole domain. This directly supports — and
de-risks — the user's requested strengthening (a whole-rectangle bound
theorem), since the bound `≤12` will be *tight*, not merely safe.

Required action: proceed with the requested strengthening theorem (see
`docs/laps/overscan-asymmetry/proof-plan.md`'s addendum, separate task).

### Finding 3 — ΔC=0 simplification in Theorem 2 is legitimate and, now, empirically checked for robustness (previously only argued)

Severity: **low** (process-evidence improvement, not a correctness defect)

Evidence: the prior session's reasoning that "ΔC, shared identically by the
naive and correct computations, does not by itself introduce the kind of
bounding-box asymmetry that ΔP does" was *argued* but not *tested* before
this audit. This audit ran a fresh numeric check (not reusing any
prior-session script output) varying `ΔC` over `{(0,0), (3,−1.5), (10,5),
(−8,4)}` with the full richer parameters (`w≠h`, nonzero tangential,
`ΔP=(4,−2.5)`):

```
DC=(0.0, 0.0):  Omega_naive=1.0963  Omega_correct=1.3786  UNDERCOVERS
DC=(3.0, -1.5): Omega_naive=1.1393  Omega_correct=1.4428  UNDERCOVERS
DC=(10.0, 5.0): Omega_naive=1.2638  Omega_correct=1.5724  UNDERCOVERS
DC=(-8.0, 4.0): Omega_naive=1.1627  Omega_correct=1.2990  UNDERCOVERS
```

The undercoverage finding is robust across every tested nonzero `ΔC` — the
`ΔC=0` simplification used in the committed Lean witness is not
cherry-picked to a special case that happens to work only at `ΔC=0`.

Risk: this is 4 sample points, not a proof of invariance under all `ΔC` —
neither the investigation doc nor the Lean file claims more than this, so
there is no overclaiming to correct (`docs/overscan-asymmetry-investigation.md:153`
explicitly labels `ΔC=(0,0)` as isolating `ΔP`'s effect, a scoped
simplification, not a hidden assumption). The only gap is that this
robustness check did not previously exist as a recorded artifact.

Required action: fold this numeric check into the findings update (handled
as part of this session's documentation task, not a Lean change).

## No other material findings.

Checked and found no issues: statement laundering, definition-model
mismatch beyond what's noted above, comment/formal mismatch, hypothesis
dumping, tactic soup (both proofs are short and each step's role is
recorded in `proof-plan.md`/`proof-run-log.md`), opaque automation success
(no bare `simp_all`/`aesop`/`grind` closing either theorem — `proof-run-log.md`
names the exact tactics and their role), exportability gap (no custom
tactics; `undistortPoint_congr'` is a documented, necessary local
restatement of an unimportable `private` lemma, its role recorded in
`proof-plan.md`).

## Notes

| Note | Suggested Cleanup |
|---|---|
| `metrics.md` does not exist for this capsule | Task was medium-sized per the original `/laps-start` classification but not flagged as requiring metrics at the time; not required retroactively — no action unless a future evaluation run needs it |

## Artifact Status

- Proof capsule current: yes
- Statement audit current: yes
- Proof plan current: yes
- Proof run log current: yes
- Proof review current: yes
- Work queue current, if applicable: n/a
- First-slice contract current, if applicable: n/a
- Ambiguity register current, if applicable: yes
- Final Lean command recorded after last code change: yes
- Artifact theorem count matches Lean file: yes
- Artifact theorem names match Lean file: yes
- Artifact classifications match across files: n/a (no classification scheme in use)
- Load-bearing definitions match documented intent: yes (re-verified against primary PDF source directly, not just the prior transcription)

## Verdict

**accepted with notes**

## Recommended Next Action

Proceed with the user's requested strengthening: add a new, additional
theorem proving the bound holds over the *entire* naive rectangle (not
just corners), per Finding 2's independent confirmation that the existing
witness is already the domain's true maximum — this makes the
strengthening theorem provable with a tight, non-lossy bound. No repair of
either existing theorem is needed; both are accepted as-is.
