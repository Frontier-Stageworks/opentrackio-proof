# Project Orientation — Camera Pose & Spatial Transformation Semantics

Discovery pass date: 2026-12-22. Scope: whether and how to formally verify the
`otrk_math` (TrackMen/Pixotope) camera-pose pipeline (manuscript map `M1`,
`W→C`) and the surrounding rigid-body transform semantics, as a new research
arc alongside this repository's existing lens-distortion and parser proofs.

## Repository Summary

- Project: `opentrackio-proof` — Lean 4 machine-checked proofs for the
  OpenTrackIO camera-tracking metadata ecosystem (lens calibration
  conversion, JSON parser roundtrip, OpenLensIO distortion semantics).
- Inferred purpose: formally verify the mathematical claims in SMPTE's
  OpenTrackIO/OpenLensIO specifications and cross-check them against
  independent reference implementations (camdkit/Python, opentrackio-cpp/Mo-Sys,
  and now `otrk_math`/TrackMen).
- Lean version: `leanprover/lean4:v4.29.0` (`lean-toolchain`).
- Mathlib status: available, vendored and built (`.lake/packages/mathlib`).
  Despite availability, **no existing file in this repository imports
  `Matrix`, `Quaternion`, or `EuclideanSpace` from Mathlib** — all current
  proofs use plain `ℝ`-component structures closed by `ring`/`field_simp`/
  `nlinarith`. This is a deliberate, documented choice (see
  `openlensio_semantics/CoordinateTypes.lean`'s `AMB-OL-004` note: "Design
  choice... lets ring close polynomial identities without matrix
  infrastructure"), not an oversight — important context for the Lean-Way
  Model Pass on any future camera-pose slice (see "Mathlib Infrastructure
  Assessment" below).
- Lake configuration: single `lakefile.toml`, one Mathlib `require`, ~63
  `[[lean_lib]]` targets across 4 sub-projects, all in `defaultTargets`.
- Main Lean libraries/modules: `opencv_opentrackio_proofs/` (lens-conversion
  theorems), `opentrackio_parser/` (JSON decoder/encoder roundtrip),
  `openlensio_semantics/` (Brown-Conrady distortion, exact-real), plus
  `inverse_approximation/` and the standalone `investigations/` directory
  (non-audited, cross-check-only Lean files, each pointed to by its own
  `docs/laps/<slug>/` capsule).
- Executables/scripts/tests: `battery-tester/` (Python/C++/Lean differential
  harness over JSON fixtures), plus ad hoc C++ numeric drivers under
  `battery-tester/otrk_math_cross_check/*` that link directly against the
  unmodified vendored `algebra.h`/`lens.cpp`.

## Existing LAPS Artifacts

| Path | Apparent purpose | Freshness risk |
|---|---|---|
| `docs/laps/{principal-point-conversion, distortion-conversion, pixel-equivalence, y-pixel-equivalence, opencv-openlensio-pipeline-equivalence, tangential-conversion-physical-fix, mutation-tests}/` | OpenCV ↔ OpenLensIO 2D distortion-coefficient conversion proofs | low — unrelated to pose, no overlap |
| `docs/laps/{openlensio-semantics, radial-monotonicity, undistort-invertibility, bounded-domain-invertibility, inverse-existence, inverse-injectivity, inverse-approx-error, bounded-inverse-approximation, nonconstructive-left-inverse, inverse-conjugacy-bridge, overscan-asymmetry}/` | OpenLensIO Brown-Conrady D↔U semantics, injectivity/invertibility | low — unrelated to pose |
| `docs/laps/opentrack-parser-proof/` | JSON parser roundtrip/soundness | low — unrelated to pose; note the parser's `TransformModel.lean` already encodes "rotation is Euler pan/tilt/roll in degrees, no quaternion" (assumption `A9`) — **directly relevant**, see below |
| `docs/laps/otrk-manuscript-principal-point-identity/` | Cross-check of manuscript's principal-point formula against the already-proved corrected form | low; **this is the closest prior-art template** for how a manuscript-cross-check capsule in this repo is structured |
| `docs/laps/{adversarial-audit-p0-p1, whole-repo-review, euroc-conformance-fixture}/` | Repo-wide audits, not theorem-specific | n/a |

No existing LAPS artifact under `docs/laps/` touches camera pose, rigid-body
transforms, quaternions, rotation matrices, or world↔camera coordinate
mapping. This is genuinely new formalization territory for the repository.

**Directly relevant non-pose artifact**: `opentrackio_parser/TransformModel.lean`
already models the *protocol-level* transform record (translation + Euler
pan/tilt/roll) that the camera-pose math would consume as input. Any
integration-layer work connecting new pose math to OpenTrackIO semantics
must reuse this type, not redefine it. Its doc-comment assumption `A9`
("rotation is Euler pan/tilt/roll in degrees. No quaternion. No angle
bounds.") is a parser-level decoding assumption, not a proof about the
*pose semantics* of that representation — the gap this orientation addresses.

## Module / File Map (reference target: `reference/opentrackio/`, vendored C++)

| File or module | Role | Important definitions | Important theorems/claims | Risk |
|---|---|---|---|---|
| `algebra.h` (513 lines) | Vector/quaternion/pose algebra | `vec2`,`vec3`,`vec4`,`quaternion`, `rotation_quaternion`, `rotate`, `pose{r,t}` with `transform`/`inverted`/`compose` | (code, not Lean) `pose::compose`/`inverted` doc-comments derive the exact composition/inversion identities inline | low (small, self-contained, numerically cross-checked) |
| `lens.h`/`lens.cpp` | Projection + distortion | `camera::rasterize/unrasterize`, `lens::project`, `lens::distort`, `lens::distort_image` | M2/M3–M5/M6–M8 glue | n/a to this objective — out of scope for the pose slice |
| `main.cpp` (493 lines) | CLI driver | Builds `cam_to_world` by folding each `transform` CLI arg via `.compose`, then appends the `-90°` x-axis realignment and entrance-pupil translation, then inverts for `world_to_cam` | Assembly order matches manuscript `M1⁻¹` construction (tex:188-203) exactly — confirmed by direct line-by-line comparison below | low |
| `doc/OpenTrackIO_Mathematics.tex` (980 lines) | Manuscript | §"Camera Pose" (L67–252) defines `M1`/`M1⁻¹`, Euler rotation matrices, quaternion form, composition/inversion identities | — | medium: one confirmed documentation-only typo (quaternion Re/Im swap, L230-232), otherwise self-consistent with the code |

## Proof Surface

### Load-bearing definitions (would-be Lean model; none exist yet)

| Definition | File | Intended meaning | Invariants encoded | Invariants deferred | Risk |
|---|---|---|---|---|---|
| Rigid transform `A(R,t)` / `pose` | manuscript L100-203, `algebra.h:478-512` | world↔body affine map `v ↦ R·v + t` | `R ∈ SO(3)` (orthogonal, det=1) — **not yet decided whether encoded in type or deferred to a predicate** | see Mathlib Infrastructure Assessment | high — this is the central modeling decision |
| Unit rotation quaternion | manuscript L227-232, `algebra.h:300-456` | double-cover representation of `SO(3)` rotations | unit norm — same type-vs-predicate question | same | high |
| Euler pan/tilt/roll angles | manuscript L78-96, `main.cpp:371-378` | ordered composition `rot_z(ψ)·rot_x(θ)·rot_y(φ)` | none (angles unconstrained reals, degrees) | range/wrap semantics | medium |
| `-90°` axis-realignment, entrance-pupil translation | manuscript L139-144, 170-203; `main.cpp:456-462` | fixed constants appended once per transform *chain*, not per transform | — | — | low (fixed, not user-supplied) |
| Transform-list composition (`n`-fold) | manuscript L188-203 | arbitrary-length right-to-left fold of per-transform affine blocks | — | associativity/well-definedness of the fold is exactly the generalization target | medium |

### Existing theorem families

None exist for this surface. The closest *pattern* precedent is the already-closed
`otrk-manuscript-principal-point-identity` capsule: a small, standalone,
algebraically-exact Lean file proving the manuscript's literal written formula
equals an already-proved canonical form, living outside the audited suite under
`investigations/`.

## Placeholder / Trust Boundary Scan

Search command used:

```sh
grep -REn --include="*.lean" --exclude-dir=".lake" \
  "sorry|admit|set_option warn\.sorry|^unsafe|^partial|^axiom|^constant" .
```

Not re-run in full for this orientation pass (no camera-pose Lean files exist
yet to scan; the existing repo-wide scan is current as of
`docs/laps/whole-repo-review/` and `docs/laps/adversarial-audit-p0-p1/` and is
unaffected by this discovery pass, which touched no `.lean` files).

- `sorry`: n/a — no new Lean files written in this pass
- `admit`: n/a
- `axiom` / `constant` (project-declared): n/a
- `unsafe`: n/a
- `partial`: n/a
- sorry-warning suppression: n/a
- executable/test-only checks (no backing theorem): the C++ numeric drivers in
  `battery-tester/otrk_math_cross_check/quaternion_and_inverse_gap/` already
  provide *executable* evidence for quaternion correctness (right-hand rule,
  norm preservation, composition homomorphism) — this is differential/numeric
  evidence, not a theorem, and is explicitly named as such in
  `docs/otrk-math-remaining-findings.md` §1's disposition ("no Lean work...
  evidence above is numerical"). Any Lean objective on quaternion/rotation
  correctness formalizes what that driver only sampled.

## Observed Risks

- **Specification risks**: the manuscript's quaternion `Re/Im` convention
  typo (resolved, documentation-only — see Ambiguity Register). Pan/tilt/roll
  sign conventions (positive pan = left, positive tilt = up/sky, positive
  roll = clockwise-from-operator) are physical conventions stated once in
  prose (L78-96) with no independent corroborating source in this repo yet —
  worth a differential check against `libsurvive`/Stagehand conventions if
  that cross-system consistency becomes a later objective (explicitly out of
  scope for the *mathematical* pose-pipeline-correctness objective itself,
  per the user's framing).
- **Definition/model risks**: whether to encode `R ∈ SO(3)` / unit-quaternion
  as a type-level invariant (subtype/structure field) or a `Valid`-style
  predicate is undecided — this is the single highest-leverage modeling
  decision for the whole research arc (see Mathlib Infrastructure Assessment).
  A second risk: whether "pose" is modeled as `(Matrix 3 3 ℝ) × (ℝ³)` or as
  `Quaternion ℝ × (ℝ³)` or as both with a proved equivalence — the manuscript
  itself presents both and explicitly derives the quaternion composition/
  inversion identities as algebraic restatements of the matrix ones (L204-226),
  which is itself a natural first theorem (see Objective Register).
- **Proof engineering risks**: this repository's established style (plain
  `ℝ`-tuples, `ring`/`field_simp` closure) was chosen specifically to avoid
  matrix infrastructure for *polynomial* identities (distortion coefficients).
  Camera pose is a *group-theoretic* domain (SO(3) is a genuine non-abelian
  group; composition/inversion are group operations) where that precedent may
  not transfer cleanly — reusing Mathlib's `Matrix`/`Quaternion` ring and
  group structure directly could be significantly higher-leverage here than
  for the distortion proofs. This is a Lean-Way Model Pass question for the
  first `/laps-start`, not resolved in this orientation pass.
- **Artifact freshness risk**: n/a — no artifacts exist yet for this surface.
- **Module topology risk**: the user's suggestion to create a new
  `camera_pose/` Lean project with a reusable, OpenTrackIO-independent core
  plus a separate OpenTrackIO integration layer is architecturally sound and
  mirrors this repo's existing separation of `openlensio_semantics/` (generic
  lens math) from `opentrackio_parser/` (protocol-specific decoding) — see
  `module-topology.md`.

## Mathlib Infrastructure Assessment

Checked directly against the vendored, built Mathlib tree
(`.lake/packages/mathlib`):

| Need | Mathlib coverage | Notes |
|---|---|---|
| General quaternion algebra over a ring | `Mathlib.Algebra.Quaternion` — `QuaternionAlgebra R c₁ c₂ c₃`, notation `ℍ[R,c₁,c₂,c₃]`; full `Ring`/`Module`/`Algebra`/`Basis (Fin 4)` structure, `conj`, multiplication, scalar action | Covers the algebraic skeleton (`quaternion` class in `algebra.h`) essentially for free — ring laws, distributivity, associativity all come from the `Ring` instance instead of being reproved |
| Normed/metric quaternions, conjugate norm, exponential | `Mathlib.Analysis.Quaternion` | Gives `normSq`, metric space structure; useful for "unit quaternion" as `normSq q = 1` |
| 3×3 real matrices, transpose, multiplication, determinant | `Mathlib.Data.Matrix.*`, `Mathlib.LinearAlgebra.Matrix.Determinant.*` | Standard, complete |
| Orthogonal/unitary matrix group | `Mathlib.LinearAlgebra.UnitaryGroup` (`Matrix.unitaryGroup`, specializes to orthogonal over `ℝ`) | Gives the group structure for `O(n)`; **no dedicated `SO(3)` / "rotation matrix" named type** was found (no `Matrix.SpecialOrthogonalGroup`, no `rotationMatrix` identifier) — would need `det = 1` as an extra conjunct, defined project-locally |
| Quaternion → rotation-matrix double-cover correspondence (the "quaternion/rotation-matrix equivalence" the user asked about) | **Not found.** `Mathlib.GroupTheory.SpecificGroups.Quaternion` is the abstract 8-element quaternion *group* `Q₈`, unrelated to this use. No existing Mathlib theorem connects `Quaternion ℝ` conjugation action to a 3×3 rotation matrix, nor proves the conjugation action is a group homomorphism onto `SO(3)` (or its ±1 kernel) | This is the single largest gap: the user's "quaternion and rotation-matrix equivalence" objective would be substantially new project-local formalization, not a Mathlib lookup. Budget accordingly. |
| Euler-angle composition (pan/tilt/roll as a specific `rot_z·rot_x·rot_y` product) | Not a named Mathlib result (Euler-angle parameterizations of `SO(3)` are not in Mathlib as reusable lemmas) | Would be defined and proved project-locally, analogous to how `RadialPolynomial.lean` defines OpenLensIO's polynomial locally rather than finding it in Mathlib |
| 2D oriented-angle rotation (unrelated dimension, for context) | `Mathlib.Geometry.Euclidean.Angle.Oriented.Rotation` | 2D only; not directly reusable for 3D pose, but the *proof pattern* (rotation as a structure-preserving map with composition/inversion lemmas) may be worth reading as a style reference |

**Implication for the Lean-Way Model Pass (deferred to first `/laps-start`,
not decided here)**: two live options —

1. **Reuse Mathlib's `QuaternionAlgebra`/`Matrix` types directly.** Pro: free
   ring/group laws, less boilerplate, more exportable (fewer project-local
   primitives). Con: departs from this repo's established plain-`ℝ`-tuple
   style; `Matrix (Fin 3) (Fin 3) ℝ` indexing can be verbose for the small,
   fixed-size objects actually needed.
2. **Define project-local `Vec3`/`RotationMatrix`/`UnitQuaternion` structures**
   mirroring `algebra.h`'s own types and this repo's `SensorPoint`-style
   precedent (plain fields, invariants deferred to predicates per `AMB-OL-004`'s
   established pattern). Pro: consistency with existing repo style, tighter
   control over proof shape, easier differential comparison against the C++
   source (same field names, same operations). Con: reproves ring/group laws
   that Mathlib's types would give for free.

Given that camera pose is the first genuinely group-theoretic domain in this
repository, this orientation recommends surfacing both options explicitly at
the next `/laps-start` rather than defaulting silently to the existing
polynomial-identity style.

## Source Code Context (`reference/opentrackio/`, non-Lean C++ source)

- Source language(s): C++11, header-only algebra (`algebra.h`), no external
  dependencies.
- Build system: CMake (`CMakeLists.txt`) or qmake (`otrk_math.pro`).
- Primary modules/packages: `algebra.h` (vectors, quaternions, poses),
  `lens.h`/`lens.cpp` (projection/distortion — out of scope here), `main.cpp`
  (CLI assembly of the transform chain).

### Key algorithms and data structures

| Algorithm / structure | File(s) | Intended invariants | Currently tested? | Verification gap |
|---|---|---|---|---|
| `quaternion` ring ops (`*`, `conjugated`, `inverted`) | `algebra.h:300-335` | unit norm for rotation use (not type-enforced — a `quaternion` can be any length-4 vector) | yes — numeric driver (`quaternion_and_inverse_gap/check_quaternion.cpp`) checks right-hand rule, norm preservation, composition homomorphism, and the predicted-wrong-angle case | No proof that `rotate(q,·)` is an isometry / orthogonal transform for *all* unit `q`, nor that `pose::compose`/`inverted` satisfy the group laws (identity, associativity, left/right inverse) for *all* inputs, not just the sampled cases |
| `pose::compose`/`inverted`/`transform` | `algebra.h:478-512` | affine-group composition/inversion (doc-commented derivation inline) | only indirectly, via the quaternion driver and the example-renders cross-check | No proof `inverted` is a two-sided inverse under `compose`, nor that `compose` is associative, for arbitrary pose chains |
| Transform-chain fold (`cam_to_world.compose(p)` per CLI `transform` arg) | `main.cpp:370-379` | matches manuscript's `n`-fold composition (L188-203) | only for the specific worked examples (`examples/07-09.png`, cross-checked in `docs/otrk-math-example-renders-cross-check.md`) | No proof the fold is well-defined/associative for arbitrary `n`, nor that it matches the manuscript's closed-form `M1⁻¹` expression exactly for all `n` |
| `-90°` realignment + entrance-pupil translation, appended once | `main.cpp:456-462` | fixed, order-sensitive append *after* the user-supplied transform chain, *before* inversion | yes, implicitly, via the worked examples | No proof that appending these two fixed blocks commutes correctly with the inversion step for arbitrary preceding chains |

### Public API and informal contracts

| Function / type | Pre/postconditions | Enforced by: test / assertion / convention / none |
|---|---|---|
| `rotation_quaternion(angle, axis)` | `axis` should be unit length for the result to be a genuine rotation; not checked | convention only (callers in `main.cpp` always pass unit axes) |
| `pose::inverted()` | Assumes `r` (rotation component) is a *unit* quaternion — `inverted()`'s derivation (`ri = conjugated()`) is only a valid rotation inverse when `|r| = 1`; `quaternion::inverted()` (the general ring inverse, dividing by `length_sq()`) exists separately and is *not* what `pose::inverted` calls | convention only; no runtime check anywhere |
| `pose::compose(p)` | None stated; algebraically total for any two poses | none |

### Formalization feasibility

- Lean formalization justified: **yes, for the mathematical pose-pipeline
  layer** (rigid-transform composition/inversion/group laws, quaternion↔matrix
  equivalence, Euler composition order, arbitrary-length chain well-definedness)
  — these are exactly the properties the C++ code *assumes* (e.g., unit-norm
  quaternions) but never checks or proves, and they are genuinely reusable,
  interoperability-relevant claims (same kind of claim this repo already
  formalizes for lens distortion).
- Reason: per the Verification Fit Check below, these are compositional
  algebraic/group-theoretic facts with no numerical-analysis prerequisites
  (unlike, say, surjectivity/continuity of Brown-Conrady undistortion, which
  needed real-analysis machinery this repo currently lacks) — a good fit for
  the proof techniques already proven out in this repository.
- Connection to Verification Fit Check: see inline block below (per
  SKILL.md, required before committing to Lean for a source-code-validation
  task).

```
VERIFICATION FIT CHECK:
- What correctness risk justifies using Lean here? Camera pose errors compose
  multiplicatively through a pipeline with zero tolerance for small drift
  (sub-degree rotation errors or sub-millimeter translation errors visibly
  misalign a virtual camera against an LED volume or live-action plate) — the
  same production-critical framing already used to justify this repo's
  existing proofs. Unlike the distortion work, pose math also involves a
  genuine non-abelian group (SO(3)/quaternions), where composition-order bugs
  are easy to introduce silently and hard to catch with scalar unit tests.
- What cheaper methods already exist? The C++ numeric driver
  (`quaternion_and_inverse_gap/`) already spot-checks right-hand-rule, norm
  preservation, and composition homomorphism at sampled points — this is
  real, existing evidence, not absent.
- What exactly will Lean prove that tests cannot? Universally-quantified
  group laws (associativity, two-sided inverse, identity) over *all* poses/
  quaternions, not sampled ones; exact algebraic equivalence between the
  quaternion and matrix forms for *all* angles/axes, not spot-checked ones;
  and well-definedness of the arbitrary-length transform-chain fold for *all*
  `n`, which no finite test suite can cover by construction.
- What source behavior might be lost or abstracted during the Lean port?
  Floating-point behavior (the C++ uses `float`, not exact reals) — any Lean
  proof is necessarily about the exact-real idealization, same boundary this
  repo already draws explicitly for the distortion model
  (`docs/limitations.md`'s "Float layer not formally connected to exact-real
  layer"). The `-90°`/entrance-pupil constants and CLI parsing are
  implementation detail, not mathematical content, and are out of scope.
- What assumptions are intentionally abstracted away? Unit-norm quaternion
  well-formedness will likely be assumed at first (Stage 1/2 of the
  Algorithm Validation Ladder) rather than derived from a numerical
  normalization step; physical camera-mount tolerances and tracker noise are
  entirely out of scope (that is pose *estimation*, explicitly excluded by
  the user).
- Is this proof about production code, a simplified model, or a
  specification algorithm? A specification algorithm — the manuscript's `M1`
  — cross-checked against one production-style reference (`otrk_math`), same
  framing as the existing OpenLensIO/OpenCV work.
- Expected scale: formal proofs may be much larger than the source; is the
  project prepared for this? `algebra.h`'s pose/quaternion surface is ~70
  lines; a full group-law + quaternion/matrix-equivalence + Euler-composition
  Lean development is very likely 10–30× that in proof lines, consistent with
  this repo's existing distortion-to-proof size ratios. The phased plan below
  is scoped accordingly — small, separately-reviewable slices.
- Verdict: **use Lean**, staged per the Algorithm Validation Ladder (toy/spec
  rigid-transform group laws first, Euler/manuscript-specific composition
  second, full arbitrary-length-chain-with-mounting-offsets production-shape
  port last, if ever reached).
```

## Differential Validation Strategy (against unmodified `otrk_math`)

Following this repository's established pattern
(`battery-tester/otrk_math_cross_check/`, which already links a numeric C++
driver directly against the unmodified vendored `algebra.h`):

1. **Reuse the existing quaternion driver as a baseline, don't replace it.**
   `quaternion_and_inverse_gap/check_quaternion.cpp` already exercises
   right-hand rule, norm preservation, and composition homomorphism
   numerically. Any Lean group-law theorem should have a corresponding
   numeric spot-check added to this driver (same style as
   `principal_point_numeric/`) as a sanity cross-reference, not a
   replacement for the proof.
2. **New executable oracle for pose composition**, mirroring
   `ExecutableSemanticOracle.lean`/`reference_oracle.py`: a small Lean `Float`
   (or `ℝ` with `Real.sqrt`/`Real.cos`/`Real.sin` evaluated at
   `native_decide`-free rational test angles) implementation of `pose.compose`/
   `.inverted`, differentially tested against `algebra.h` compiled directly
   (same "link against the unmodified reference" technique already used,
   not a reimplementation of the reference in a second language).
3. **Chain-length fixtures.** Extend `main.cpp`'s CLI (read-only — do not
   modify the vendored copy; drive it via its existing `transform` argument,
   repeated `n` times) to generate `cam_to_world`/`world_to_cam` dumps
   (`dump` flag already exists, `main.cpp:454-455`) for `n = 1, 2, 3, 5`
   chained transforms with distinct pan/tilt/roll/position values, and check
   the Lean model's fold against each dump — directly tests the
   "arbitrary-length transformation chain" objective against the real
   reference, not just an algebraic argument.
4. **Entrance-pupil and mounting-offset fixtures.** Vary
   `entrance_pupil_distance` across the existing worked examples
   (`examples/07-09.png`'s `transform`/`cuboid` cases already have nonzero
   values) and confirm the Lean composition order (`main.cpp:456-462`) matches
   bit-for-bit (to float precision) at several distances including `0` and
   negative values (behind the flange).
5. **Mutation-test counterexamples** (mirroring `MutationTests.lean`'s 40
   wrong-formula-variant theorems): construct concrete wrong-but-plausible
   pose variants — swapped composition order (`rot_x(θ)·rot_z(ψ)·rot_y(φ)`
   instead of `rot_z·rot_x·rot_y`), reversed chain fold direction (left fold
   instead of right), conjugate-vs-inverse quaternion confusion, and the
   manuscript's own (resolved-typo) swapped `Re/Im` convention — and prove
   each produces a *measurably different* result from the real `otrk_math`
   output on at least one concrete worked example, the same
   discrimination-by-construction technique already validated for the
   distortion conversions.

## Orientation Verdict

- Target is ready for objective selection: **yes**, with one explicit
  human decision deferred to objective selection (see Objective Register's
  "Recommended First Objective") — whether to adopt Mathlib's
  `Matrix`/`QuaternionAlgebra` types or project-local plain structures for
  the core rigid-body model. This orientation does not resolve it; it should
  be the first question answered at `/laps-start`'s Lean-Way Model Pass.
- Human clarification needed before objective selection: confirm the
  recommended first objective and modeling-style preference (see
  `objective-register.md`).
- Recommended next command: `/laps-start` with `OBJ-001` (rigid-transform
  group-law core), once the objective and modeling style are authorized.
