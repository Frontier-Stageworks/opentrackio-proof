#!/usr/bin/env python3
"""
scripts/generate_inventory.py — mechanically regenerate docs/generated/theorem-inventory.md.

Derives, from the current checkout rather than from any prior document:
  - theorem/lemma declaration counts, per area and per file, public and private
  - the Pipeline/ subdirectory per-file breakdown
  - the MutationTests.lean theorem count
  - lakefile.toml [[lean_lib]] vs. defaultTargets coverage
  - the transitive axiom set of EVERY project-owned theorem/lemma declaration
    (public and private), obtained by actually invoking `lake env lean --run`
    against a generated Lean file that calls `Lean.collectAxioms` directly on
    each declaration's resolved kernel `Name` — not by emitting `#print axioms
    <bare-name>` commands (which cannot resolve `private` declarations from
    outside their defining file, and misresolve names declared inside a
    `namespace` block unless the exact qualification is known in advance).

Fail-closed contract (the reason this script exists in this form):
  - A process failure (`lake`/`lean` crashes, times out, or exits nonzero),
    an inspection result that is missing, incomplete, empty, or malformed, a
    declaration that cannot be found in the elaborated environment, or any
    axiom dependency not on the explicit expected-extension allowlist below —
    each is a hard failure (nonzero exit), never silently treated as "no
    finding" or skipped. See `verify_axiom_results()`.
  - `sorryAx` anywhere, on any declaration, is always a hard failure,
    independent of the allowlist.
  - The temporary Lean file this script generates to drive `lake env lean
    --run` is created via `tempfile` with a random suffix inside the repo
    root, never a fixed filename, and is removed in a `finally` block so a
    crash mid-run cannot leave it behind or collide with a real file the user
    may have created.

Usage:
  scripts/generate_inventory.py              regenerate docs/generated/theorem-inventory.md
  scripts/generate_inventory.py --check       exit 1 if the committed file is stale
  scripts/generate_inventory.py --skip-axioms skip the `lake env lean` step (faster; counts only)

Declaration-discovery methodology (regex over source, same mechanism used by
every count in this file — see "Known limitations" below for exactly what
this does and does not catch):
  - A declaration line is `^(private\\s+)?(theorem|lemma)\\s+<ident>`, where
    `<ident>` is `[A-Za-z0-9_'.?!]+` (Lean identifiers may end in `?`/`!`;
    earlier revisions of this script omitted those characters, which silently
    truncated names like `lookup?_some_implies_field_present` to `lookup` and
    caused two distinct declarations to collide under one wrong name — see
    `audit/ASSURANCE_INFRASTRUCTURE_HARDENING.md` for how this was found).
  - `namespace Foo` / `end` blocks are tracked per file (a flat stack; this
    repository never nests namespaces more than one level deep) so a
    declaration's expected fully-qualified leaf name includes its enclosing
    namespace, e.g. `PipelineEquivalence.radial_ratio_scaled_eq`.
  - This regex-derived name is only ever used as the *expected* leaf name to
    search for inside one specific project module's elaborated constants
    (see `LEAN_INSPECTION_TEMPLATE`). The Lean side independently enumerates
    every `thmInfo` constant actually originating from that module (via
    `Environment.getModuleIdxFor?`, not regex) and keeps only the one whose
    name — after stripping the compiler's `_private.<Module>.<k>.` mangling
    prefix, if present — exactly equals the expected leaf. This hybrid design
    was chosen after prototyping a pure-elaborated-metadata approach and
    finding it needed the regex-derived name anyway: filtering `env.constants`
    by `ConstantInfo.thmInfo` alone also matches compiler-generated auxiliary
    equation lemmas (`.eq_1`, `.match_1.eq_2`, `._simp_1_3`, `._sparseCasesOn_N`)
    that are not source-level `theorem`/`lemma` declarations at all. Relying on
    elaborated metadata alone, with no independent name to filter against,
    would silently inflate the inventory with these synthetic lemmas; relying
    on regex alone (the prior approach) cannot resolve `private` or
    namespace-qualified names correctly. Using both and requiring them to
    agree gets the soundness benefit of the elaborator (exact kernel identity,
    correct for `private`/namespaced declarations) without the noise.
"""
import argparse
import re
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GENERATED_PATH = REPO_ROOT / "docs" / "generated" / "theorem-inventory.md"

AREAS = {
    "openlensio_semantics": "OpenLensIO semantics",
    "opencv_opentrackio_proofs": "OpenCV <-> OpenTrackIO conversion",
    "opentrackio_parser": "OpenTrackIO parser",
    "inverse_approximation": "Inverse approximation",
}

# Lean identifiers may end in `?` or `!` (e.g. `lookup?_some_implies_field_present`).
# Omitting these from the character class silently truncates such names — see the
# module docstring and audit/ASSURANCE_INFRASTRUCTURE_HARDENING.md.
DECL_LINE_RE = re.compile(r"^(private\s+)?(theorem|lemma)\s+([A-Za-z0-9_'.?!]+)")
PUBLIC_DECL_RE = re.compile(r"^(theorem|lemma)\s", re.MULTILINE)
PRIVATE_DECL_RE = re.compile(r"^private (theorem|lemma)\s", re.MULTILINE)
NS_OPEN_RE = re.compile(r"^namespace\s+(\S+)")
NS_CLOSE_RE = re.compile(r"^end(?:\s+\S+)?\s*$")

STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

# The one `native_decide` use in the repository (VersionEncoder.lean), and the
# exact ground-term axiom names it is mechanically known to generate. `#print
# axioms`/`Lean.collectAxioms` in this Lean version (4.29.0) reports these as
# ten synthetic per-use axioms named after the theorem, NOT as a shared axiom
# literally named `Lean.ofReduceBool` — a wording inaccuracy that existed in
# docs/maps/correctness-assurance.md § 7 prior to this hardening pass (the
# *mechanism* — native-compiler trust via `native_decide` — was correctly
# identified; only the literal axiom name was wrong). See that file's current
# § 7 for the corrected wording.
NATIVE_DECIDE_SOURCE = "encodeVersionDigit_roundtrip"
KNOWN_NATIVE_DECIDE_AXIOMS = frozenset(
    f"{NATIVE_DECIDE_SOURCE}._native.native_decide.ax_1_{i}" for i in range(1, 11)
)

# The declarations mechanically confirmed (REC-001, and re-confirmed by this
# script's full-coverage run) to carry the native_decide extension, as
# `<module>::<leaf>`. This is an *allowlist of expected extension*, not a
# curated inspection scope — every one of the 373 project declarations is
# still inspected; this set only controls whether an extension found on a
# given declaration is expected (no action) or unexpected (hard failure).
# A new declaration appearing here would need this list updated deliberately,
# which is the point: silent scope creep of the trust base is exactly what
# must not happen automatically.
EXPECTED_NATIVE_DECIDE_DECLS = frozenset({
    "VersionEncoder::encodeVersionDigit_roundtrip",
    "VersionEncoder::encodeVersionValue_roundtrip",
    "VersionEncoder::encodeProtocol_roundtrip",
    "SampleEncoder::encodeSample_roundtrip",
    "NormalizationTheorems::sampleNormalize_idempotent",
    "NormalizationTheorems::sampleNormalize_encodeSample",
    "NormalizationTheorems::normalization_under_wellFormed",
    "NormalizationTheorems::encodedSample_stable",
})


@dataclass(frozen=True)
class Decl:
    area: str
    file: str       # repo-relative path
    module: str      # dotted Lean import name, e.g. "Pipeline.PixelIffHelpers"
    leaf: str        # dotted name relative to the module, e.g. "PipelineEquivalence.radial_ratio_scaled_eq"
    is_private: bool

    @property
    def decl_id(self) -> str:
        return f"{self.module}::{self.leaf}"


def module_name(path: Path, area_path: Path) -> str:
    rel = path.relative_to(area_path).with_suffix("")
    return rel.as_posix().replace("/", ".")


def lean_files(area: Path) -> list[Path]:
    return sorted(area.rglob("*.lean"))


def discover_decls() -> list[Decl]:
    """Single source of truth for every theorem/lemma declaration in the
    repository's four proof areas. Every count and every axiom-inspection
    target in this script derives from this one scan."""
    decls: list[Decl] = []
    for area in AREAS:
        area_path = REPO_ROOT / area
        for f in lean_files(area_path):
            mod = module_name(f, area_path)
            rel = f.relative_to(REPO_ROOT).as_posix()
            ns_stack: list[str] = []
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                m = NS_OPEN_RE.match(line)
                if m:
                    ns_stack.append(m.group(1))
                    continue
                if NS_CLOSE_RE.match(line):
                    if ns_stack:
                        ns_stack.pop()
                    continue
                m = DECL_LINE_RE.match(line)
                if m:
                    is_priv = bool(m.group(1))
                    bare = m.group(3)
                    leaf = ".".join(ns_stack + [bare]) if ns_stack else bare
                    decls.append(Decl(area, rel, mod, leaf, is_priv))
    return decls


def gather_area_counts(decls: list[Decl]) -> dict:
    results = {}
    for area, label in AREAS.items():
        area_path = REPO_ROOT / area
        files = lean_files(area_path)
        area_decls = [d for d in decls if d.area == area]
        per_file = []
        for f in files:
            rel = f.relative_to(REPO_ROOT).as_posix()
            fd = [d for d in area_decls if d.file == rel]
            pub = sum(1 for d in fd if not d.is_private)
            priv = sum(1 for d in fd if d.is_private)
            per_file.append((rel, pub, priv))
        results[area] = {
            "label": label,
            "files": len(files),
            "public": sum(1 for d in area_decls if not d.is_private),
            "private": sum(1 for d in area_decls if d.is_private),
            "per_file": per_file,
        }
    return results


def pipeline_breakdown(area_counts: dict) -> list[tuple[str, int]]:
    out = []
    for fname, pub, _priv in area_counts["opencv_opentrackio_proofs"]["per_file"]:
        if "/Pipeline/" in fname:
            out.append((Path(fname).name, pub))
    return sorted(out)


def mutation_test_count() -> int:
    path = REPO_ROOT / "opencv_opentrackio_proofs" / "MutationTests.lean"
    text = path.read_text()
    return len(re.findall(r"^theorem ", text, re.MULTILINE))


def lakefile_target_gap() -> tuple[list[str], list[str]]:
    data = tomllib.loads((REPO_ROOT / "lakefile.toml").read_text())
    lib_names = sorted(lib["name"] for lib in data.get("lean_lib", []))
    default_targets = sorted(data.get("defaultTargets", []))
    missing_from_default = sorted(set(lib_names) - set(default_targets))
    extra_in_default = sorted(set(default_targets) - set(lib_names))
    return missing_from_default, extra_in_default


LEAN_INSPECTION_TEMPLATE = r'''
def stripPrivatePrefix (modStr : String) (n : Name) : String :=
  let full := n.toString
  let prefixStr := s!"_private.{modStr}."
  if full.startsWith prefixStr then
    let rest : String := (full.drop prefixStr.length).toString
    -- `rest` starts with "<k>." where k is the compiler's private-scope index.
    match rest.splitOn "." with
    | _k :: tl => tl.foldl (fun acc s => if acc == "" then s else acc ++ "." ++ s) ""
    | [] => rest
  else
    full

def isThm (ci : ConstantInfo) : Bool :=
  match ci with
  | .thmInfo _ => true
  | _ => false

#eval show MetaM Unit from do
  let env ← getEnv
  let mut byModule : Std.HashMap Name (Array Name) := {}
  for (n, ci) in env.constants.toList do
    if isThm ci then
      match env.getModuleIdxFor? n with
      | some idx =>
        let m := env.header.moduleNames[idx.toNat]!
        byModule := byModule.insert m ((byModule.getD m #[]).push n)
      | none => pure ()
  let mut foundCount := 0
  let mut notFoundCount := 0
  for d in expectedDecls do
    let candidates := byModule.getD d.module #[]
    let modStr := d.module.toString
    let leafStr := d.leaf.toString
    let mut found : Option Name := none
    let mut ambiguous := false
    for c in candidates do
      let stripped := stripPrivatePrefix modStr c
      if stripped == leafStr then
        if found.isSome then ambiguous := true
        found := some c
    if ambiguous then
      IO.println s!"RESULT|{d.declId}|AMBIGUOUS||"
    else
    match found with
    | some actualName =>
      foundCount := foundCount + 1
      let axs ← Lean.collectAxioms actualName
      let axStr := ",".intercalate (axs.toList.map toString)
      IO.println s!"RESULT|{d.declId}|FOUND|{actualName}|{axStr}"
    | none =>
      notFoundCount := notFoundCount + 1
      IO.println s!"RESULT|{d.declId}|NOTFOUND||"
  IO.println s!"SUMMARY|found={foundCount}|notfound={notFoundCount}|total={expectedDecls.size}"

-- `lake env lean --run` always attempts to invoke `main` after elaborating the
-- file, independent of whether the file's own top-level commands (the #eval
-- above) already ran and succeeded. A scratch file with no `main` in scope
-- (and none reachable via its own narrow, decl-only import list — unlike a
-- file that happens to import a module defining one) fails this step with
-- "(interpreter) unknown declaration 'main'" and exit code 1, even though
-- every diagnostic line above was already printed correctly. Without this
-- no-op `main`, that artifact would be indistinguishable from a genuine
-- process failure under this script's fail-closed nonzero-exit check — this
-- was found and fixed during this hardening pass itself; see
-- audit/ASSURANCE_INFRASTRUCTURE_HARDENING.md § 3.
def main : IO Unit := pure ()
'''


def build_scratch_lean(decls: list[Decl]) -> str:
    modules = sorted({d.module for d in decls})
    lines = [f"import {m}" for m in modules]
    lines.append("")
    lines.append("open Lean Elab Meta")
    lines.append("")
    lines.append("structure ExpectedDecl where")
    lines.append("  module : Name")
    lines.append("  leaf : Name")
    lines.append("  declId : String")
    lines.append("")
    lines.append("def expectedDecls : Array ExpectedDecl := #[")
    entries = [f"  ⟨`{d.module}, `{d.leaf}, \"{d.decl_id}\"⟩" for d in decls]
    lines.append(",\n".join(entries))
    lines.append("]")
    lines.append(LEAN_INSPECTION_TEMPLATE)
    return "\n".join(lines) + "\n"


class AxiomInspectionError(RuntimeError):
    """Raised for any fail-closed condition in the axiom-inspection pipeline.
    Every raise site here is a condition that must produce a nonzero exit
    from main() — never a silently-accepted 'no finding'."""


@dataclass
class DeclResult:
    decl_id: str
    actual_name: str
    axioms: tuple[str, ...]

    @property
    def extra_axioms(self) -> tuple[str, ...]:
        return tuple(a for a in self.axioms if a not in STANDARD_AXIOMS)

    @property
    def is_axiom_free(self) -> bool:
        return len(self.axioms) == 0

    @property
    def is_standard_only(self) -> bool:
        return len(self.extra_axioms) == 0


RESULT_RE = re.compile(r"^RESULT\|([^|]*)\|([A-Z]+)\|([^|]*)\|(.*)$")
SUMMARY_RE = re.compile(r"^SUMMARY\|found=(\d+)\|notfound=(\d+)\|total=(\d+)$")


def run_axiom_checks(decls: list[Decl], timeout: int = 600) -> dict[str, DeclResult]:
    """Run the full-coverage axiom inspection. Raises AxiomInspectionError for
    every fail-closed condition described in the module docstring; never
    returns a result set silently missing a declaration that was expected."""
    scratch_fd, scratch_name = tempfile.mkstemp(
        dir=REPO_ROOT, prefix=".inventory_axiom_scratch_", suffix=".lean"
    )
    scratch_path = Path(scratch_name)
    try:
        with open(scratch_fd, "w", encoding="utf-8") as fh:
            fh.write(build_scratch_lean(decls))
        try:
            proc = subprocess.run(
                ["lake", "env", "lean", "--run", str(scratch_path)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired as e:
            raise AxiomInspectionError(
                f"lake env lean --run timed out after {timeout}s inspecting "
                f"{len(decls)} declarations. Partial output:\n"
                f"{(e.stdout or '')[-2000:]}"
            ) from e
    finally:
        scratch_path.unlink(missing_ok=True)

    if proc.returncode != 0:
        raise AxiomInspectionError(
            f"lake env lean --run exited {proc.returncode} (process failure, "
            "not an inspection finding). stderr tail:\n"
            f"{proc.stderr[-4000:]}\nstdout tail:\n{proc.stdout[-2000:]}"
        )

    output = proc.stdout
    if not output.strip():
        raise AxiomInspectionError(
            "lake env lean --run produced no output at all (exit 0, empty "
            "stdout) while inspecting a nonempty declaration set — an "
            "unexpectedly empty inspection result. Refusing to treat this as "
            "a clean run."
        )

    results: dict[str, DeclResult] = {}
    missing: list[str] = []
    ambiguous: list[str] = []
    summary = None
    for line in output.splitlines():
        m = RESULT_RE.match(line)
        if m:
            decl_id, status, actual_name, axiom_blob = m.groups()
            if status == "FOUND":
                axioms = tuple(a for a in axiom_blob.split(",") if a)
                results[decl_id] = DeclResult(decl_id, actual_name, axioms)
            elif status == "NOTFOUND":
                missing.append(decl_id)
            elif status == "AMBIGUOUS":
                ambiguous.append(decl_id)
            else:
                raise AxiomInspectionError(
                    f"Malformed RESULT line (unknown status {status!r}): {line!r}"
                )
            continue
        m = SUMMARY_RE.match(line)
        if m:
            summary = {
                "found": int(m.group(1)),
                "notfound": int(m.group(2)),
                "total": int(m.group(3)),
            }

    if summary is None:
        raise AxiomInspectionError(
            "No SUMMARY line found in lake env lean --run output — the "
            "inspection script did not run to completion (malformed/"
            "truncated inspection result). Full output:\n" + output[-4000:]
        )

    if missing:
        raise AxiomInspectionError(
            f"{len(missing)} declaration(s) expected from source could not be "
            f"found in the elaborated environment: {', '.join(missing)}. This "
            "means either a declaration was renamed/removed since the "
            "regex-based discovery scan, or the module-name/namespace "
            "derivation is wrong for it — either way, inspection coverage is "
            "incomplete and must not be reported as passing."
        )
    if ambiguous:
        raise AxiomInspectionError(
            f"{len(ambiguous)} declaration(s) matched more than one candidate "
            f"constant in their module: {', '.join(ambiguous)}. Name "
            "resolution is not unique; manual disambiguation is required "
            "before this script can trust its own result for them."
        )

    expected_total = len(decls)
    if summary["total"] != expected_total:
        raise AxiomInspectionError(
            f"Inspection script's own declared total ({summary['total']}) does "
            f"not match the number of declarations this script asked it to "
            f"inspect ({expected_total}) — malformed inspection result."
        )
    if len(results) != summary["found"]:
        raise AxiomInspectionError(
            f"Parsed {len(results)} FOUND result lines but the SUMMARY line "
            f"claims found={summary['found']} — malformed/truncated output, "
            "parsing and self-reported counts disagree."
        )
    if summary["found"] + summary["notfound"] != summary["total"]:
        raise AxiomInspectionError(
            f"SUMMARY line is internally inconsistent: found={summary['found']} "
            f"+ notfound={summary['notfound']} != total={summary['total']}."
        )
    if len(results) != expected_total:
        # Reachable only if the above checks somehow pass with missing==[] and
        # counts differing — kept as an explicit belt-and-suspenders check
        # rather than trusting the arithmetic above alone.
        raise AxiomInspectionError(
            f"Incomplete inspection coverage: {len(results)} of {expected_total} "
            "expected declarations have a result."
        )

    return results


def verify_axiom_results(results: dict[str, DeclResult]) -> None:
    """The fail-closed gate. Raises AxiomInspectionError on:
      - sorryAx anywhere (unconditional, regardless of allowlist)
      - any axiom dependency not on the explicit expected-extension allowlist
      - an allowlisted declaration whose extension doesn't match the exact
        known native_decide pattern (a *different* unexpected axiom, not the
        one this repository already discloses)
    Does NOT fail on an allowlisted declaration that turns out to be clean
    (axiom-free or standard-only) — that is a strict improvement, reported
    but not blocking.
    """
    sorry_decls = [d for d, r in results.items() if "sorryAx" in r.axioms]
    if sorry_decls:
        raise AxiomInspectionError(
            f"sorryAx found in {len(sorry_decls)} declaration(s): "
            f"{', '.join(sorry_decls)}. This means an incomplete/admitted proof "
            "exists despite the repository's documented zero-sorry claim. "
            "This is always a hard failure, independent of any allowlist."
        )

    unexpected: list[str] = []
    for decl_id, r in results.items():
        if r.is_standard_only:
            continue
        extra = set(r.extra_axioms)
        if decl_id in EXPECTED_NATIVE_DECIDE_DECLS:
            if extra != KNOWN_NATIVE_DECIDE_AXIOMS:
                unexpected.append(
                    f"{decl_id}: expected exactly the known native_decide "
                    f"extension, found {sorted(extra)}"
                )
        else:
            unexpected.append(f"{decl_id}: unexpected extra axioms {sorted(extra)}")

    if unexpected:
        raise AxiomInspectionError(
            "Unexpected axiom dependency on declaration(s) not covered by "
            "docs/maps/correctness-assurance.md § 7's trusted-base disclosure:\n  "
            + "\n  ".join(unexpected)
            + "\nIf this is a genuine, reviewed change to the trust base, "
            "update EXPECTED_NATIVE_DECIDE_DECLS in this script (and § 7) "
            "deliberately — this script will not do so silently."
        )

    healed = [
        d for d in EXPECTED_NATIVE_DECIDE_DECLS
        if d in results and results[d].is_standard_only
    ]
    if healed:
        print(
            f"NOTE: {len(healed)} declaration(s) on the native_decide "
            f"allowlist are now clean (no longer carry the extension): "
            f"{', '.join(healed)}. This is an improvement, not a failure — "
            "if intentional, remove them from EXPECTED_NATIVE_DECIDE_DECLS "
            "and update docs/maps/correctness-assurance.md § 7.",
            file=sys.stderr,
        )


def render(area_counts, pipeline_files, mutation_count, lakefile_gap, decls, axiom_results, commit) -> str:
    out = []
    out.append("<!-- GENERATED FILE — DO NOT EDIT BY HAND.")
    out.append("     Produced by scripts/generate_inventory.py. Re-run that script to")
    out.append("     regenerate; run it with --check in CI to detect drift. -->")
    out.append("# Theorem and Axiom Dependency Inventory (generated)")
    out.append("")
    out.append(f"Generated against commit `{commit}`. See `scripts/generate_inventory.py`'s")
    out.append("module docstring for the exact counting/discovery methodology and its known limitations.")
    out.append("")
    out.append("## Declaration counts by area")
    out.append("")
    out.append("| Area | Lean files | Public theorem/lemma | Private theorem/lemma |")
    out.append("|---|---|---|---|")
    total_files = total_pub = total_priv = 0
    for area, data in area_counts.items():
        out.append(f"| `{area}/` | {data['files']} | {data['public']} | {data['private']} |")
        total_files += data["files"]
        total_pub += data["public"]
        total_priv += data["private"]
    out.append(f"| **Total** | **{total_files}** | **{total_pub}** | **{total_priv}** |")
    out.append("")
    out.append("## `opencv_opentrackio_proofs/Pipeline/` per-file breakdown")
    out.append("")
    out.append(f"{len(pipeline_files)} files, {sum(c for _, c in pipeline_files)} declarations.")
    out.append("")
    out.append("| File | Public declarations |")
    out.append("|---|---|")
    for fname, count in pipeline_files:
        out.append(f"| `{fname}` | {count} |")
    out.append("")
    out.append("## Mutation-test theorem count")
    out.append("")
    out.append(f"`opencv_opentrackio_proofs/MutationTests.lean`: **{mutation_count}** theorems "
                "(matched via `^theorem `).")
    out.append("")
    out.append("## Lakefile target coverage")
    out.append("")
    missing, extra = lakefile_gap
    if not missing and not extra:
        out.append("All `[[lean_lib]]` targets are included in `defaultTargets`. No gap.")
    else:
        if missing:
            out.append(f"**Missing from `defaultTargets`:** {', '.join(missing)}")
        if extra:
            out.append(f"**In `defaultTargets` but not a declared `[[lean_lib]]`:** {', '.join(extra)}")
    out.append("")
    out.append("## Full-coverage axiom dependencies (`Lean.collectAxioms`, mechanically run)")
    out.append("")
    if axiom_results is None:
        out.append("_Skipped (`--skip-axioms` was passed)._")
    else:
        extended = [d for d in decls if d.decl_id in axiom_results and not axiom_results[d.decl_id].is_standard_only]
        axiom_free = [d for d in decls if d.decl_id in axiom_results and axiom_results[d.decl_id].is_axiom_free]
        out.append(
            f"**{len(decls)} of {len(decls)} project-owned theorem/lemma declarations inspected** "
            f"(every declaration discovered by this script's own source scan — public and private, "
            f"across all {len(area_counts)} proof areas). "
            f"**{len(extended)}** carry axioms beyond Lean's three standard foundational axioms "
            f"(`propext`, `Classical.choice`, `Quot.sound`); **{len(axiom_free)}** are axiom-free "
            f"(a strictly stronger property than \"standard axioms only\"); the remainder depend on "
            f"some nonempty subset of the three standard axioms only. Zero `sorryAx` dependencies "
            f"found anywhere (verified, not merely absent-by-grep)."
        )
        out.append("")
        if extended:
            out.append("### Declarations carrying extended (non-standard) axioms")
            out.append("")
            out.append("| Declaration | File | Extra axioms |")
            out.append("|---|---|---|")
            for d in extended:
                r = axiom_results[d.decl_id]
                native = [a for a in r.extra_axioms if "native_decide" in a]
                other = [a for a in r.extra_axioms if "native_decide" not in a]
                parts = []
                if native:
                    parts.append(f"native_decide-derived, {len(native)} ground-term axioms (source: `{NATIVE_DECIDE_SOURCE}`)")
                parts.extend(other)
                out.append(f"| `{d.decl_id}` | `{d.file}` | {'; '.join(parts)} |")
            out.append("")
            out.append(
                f"This is the complete set found by inspecting all {len(decls)} declarations directly — "
                "not a curated subset extrapolated via citation-graph search. It matches the "
                f"{len(EXPECTED_NATIVE_DECIDE_DECLS)}-declaration set this script's "
                "`EXPECTED_NATIVE_DECIDE_DECLS` allowlist expects; any declaration outside that "
                "allowlist carrying an extension, or any allowlisted declaration carrying a "
                "*different* extension than expected, fails this script's `--check`/generation run "
                "(see `verify_axiom_results()`), rather than being silently included here."
            )
        else:
            out.append("No declaration carries any axiom beyond the standard three.")
    out.append("")
    out.append("## Known limitations")
    out.append("")
    out.append(f"- Declaration discovery (`discover_decls()`) is regex-based over source text. It has "
                "been cross-checked, for every declaration it finds, against the Lean elaborator's own "
                "environment metadata (module origin, exact kernel name including `private`-mangling and "
                "namespace qualification) during axiom inspection — a discovery mismatch (a regex-found "
                "name the elaborator cannot locate, or more than one elaborated candidate matching it) is "
                "a hard failure of this script, not a silently-dropped row. It could still miss a "
                "declaration written in a style this repository does not currently use, e.g. multiple "
                "declarations on one line, or a `theorem`/`lemma` keyword appearing inside a block comment "
                "or string literal that happens to start a line (none observed as of this writing).")
    out.append("- `mutation_test_count()` and `lakefile_target_gap()` are intentionally narrow, single-purpose "
                "checks (one file; one TOML table) and are not derived from `discover_decls()`.")
    out.append("- Axiom inspection now covers every declaration `discover_decls()` finds — public and "
                "private — rather than a hand-curated principal-theorem list. This closes the gap "
                "described in the pre-hardening revision of this file and in "
                "`audit/documentation/ENGINEERING_FOLLOWUP.md` item 8.")
    out.append("")
    return "\n".join(out) + "\n"


def get_commit() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return "unknown"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if committed file is stale")
    parser.add_argument("--skip-axioms", action="store_true", help="skip the lake env lean step")
    parser.add_argument("--timeout", type=int, default=600, help="seconds allowed for the lake env lean step")
    args = parser.parse_args()

    decls = discover_decls()
    area_counts = gather_area_counts(decls)
    pipeline_files = pipeline_breakdown(area_counts)
    mutation_count = mutation_test_count()
    lakefile_gap = lakefile_target_gap()

    axiom_results = None
    if not args.skip_axioms:
        try:
            axiom_results = run_axiom_checks(decls, timeout=args.timeout)
            verify_axiom_results(axiom_results)
        except AxiomInspectionError as e:
            print(f"AXIOM INSPECTION FAILED: {e}", file=sys.stderr)
            sys.exit(2)

    commit = get_commit()
    rendered = render(area_counts, pipeline_files, mutation_count, lakefile_gap, decls, axiom_results, commit)

    if args.check:
        current = GENERATED_PATH.read_text() if GENERATED_PATH.exists() else ""
        strip_commit = lambda s: re.sub(r"against commit `[0-9a-f]+`", "against commit `HEAD`", s)
        if strip_commit(current) != strip_commit(rendered):
            print("STALE: docs/generated/theorem-inventory.md does not match current source.",
                  file=sys.stderr)
            print("Run scripts/generate_inventory.py to regenerate.", file=sys.stderr)
            sys.exit(1)
        print("OK: docs/generated/theorem-inventory.md is current.")
        return

    GENERATED_PATH.parent.mkdir(parents=True, exist_ok=True)
    GENERATED_PATH.write_text(rendered)
    print(f"Wrote {GENERATED_PATH.relative_to(REPO_ROOT)}")
    if axiom_results is not None:
        extended = [d for d in decls if d.decl_id in axiom_results and not axiom_results[d.decl_id].is_standard_only]
        print(f"Axiom check: {len(decls)} declarations inspected (full coverage), "
              f"{len(extended)} carry extended axioms: "
              f"{', '.join(d.decl_id for d in extended)}")


if __name__ == "__main__":
    main()
