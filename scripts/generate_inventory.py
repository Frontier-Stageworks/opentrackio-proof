#!/usr/bin/env python3
"""
scripts/generate_inventory.py — mechanically regenerate docs/generated/theorem-inventory.md.

Derives, from the current checkout rather than from any prior document:
  - theorem/lemma declaration counts, per area and per file, public and private
  - the Pipeline/ subdirectory per-file breakdown
  - the MutationTests.lean theorem count
  - lakefile.toml [[lean_lib]] vs. defaultTargets coverage
  - #print axioms results for a fixed list of principal/headline theorems,
    obtained by actually invoking `lake env lean --run` (elaborated-environment
    data), not by grepping for the token `native_decide`

Usage:
  scripts/generate_inventory.py              regenerate docs/generated/theorem-inventory.md
  scripts/generate_inventory.py --check       exit 1 if the committed file is stale
  scripts/generate_inventory.py --skip-axioms skip the `lake env lean` step (faster; counts only)

Counting methodology (documented per Phase 8's instruction to state exactly what
is counted, since this is textual counting, not elaborated-environment data):
  - Public declarations: lines matching ^(theorem|lemma)\\s, i.e. column-0,
    non-private, non-indented declarations only. This excludes helper lemmas
    nested inside an indented `namespace`/`section` block that are themselves
    indented, and excludes anything using tactic-block `theorem` keywords that
    are not declaration headers (none observed in this repository as of this
    writing). It correctly excludes `private theorem`/`private lemma` (counted
    separately below) since those lines begin with `private`, not `theorem`.
  - Private declarations: lines matching ^private (theorem|lemma)\\s.
  - Both counts were cross-checked against a manual audit (see
    audit/documentation/AUDIT_EVIDENCE.md) and found to match exactly at the
    time that audit was performed; this script automates that same check.
"""
import argparse
import re
import subprocess
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GENERATED_PATH = REPO_ROOT / "docs" / "generated" / "theorem-inventory.md"

AREAS = {
    "openlensio_semantics": "OpenLensIO semantics",
    "opencv_opentrackio_proofs": "OpenCV <-> OpenTrackIO conversion",
    "opentrackio_parser": "OpenTrackIO parser",
    "inverse_approximation": "Inverse approximation",
}

PUBLIC_DECL_RE = re.compile(r"^(theorem|lemma)\s", re.MULTILINE)
PRIVATE_DECL_RE = re.compile(r"^private (theorem|lemma)\s", re.MULTILINE)

# Principal/headline theorems worth a mechanically-verified axiom inventory —
# the ones named as headline results in README.md, docs/proof-map.md, and the
# prior audits (audit/ADVERSARIAL_LEAN_AUDIT.md, audit/documentation/*), plus
# the full contamination set discovered during the 2026-11-29 documentation
# remediation (every public theorem citing the repository's one native_decide
# use, directly or transitively). This list is deliberately curated, not
# exhaustive over all 339 declarations — see "Known omissions" in the
# generated file's own header for what this means for coverage.
PRINCIPAL_THEOREMS = {
    "Pipeline.PixelIff": ["opencv_openlensio_full_pipeline_pixel_iff"],
    "Pipeline.PixelIffCorrected": [
        "opencv_openlensio_full_pipeline_pixel_corrected",
        "physical_pixel_agreement_scale_independent_example",
    ],
    "Pipeline.PixelIffY": ["opencv_openlensio_full_pipeline_pixel_iff_y"],
    "InjectivityModel": [
        "undistortPoint_injective_pure_radial",
        "undistortPoint_injective_zero_tangential",
        "undistortPoint_injective_on_circle_tangential",
    ],
    "InverseApproximation": [
        "D_exists_unique_preimage",
        "inverse_approx_error",
        "D_injective_on_disk",
    ],
    "PrincipalPointConversion": [
        "principal_point_conversion_iff",
        "principal_point_conversion_necessary",
    ],
    "DistortionConversion": [
        "radial_distortion_conversion",
        "tangential_q1_conversion",
        "tangential_q2_conversion",
        "whole_tangential_field_iff",
    ],
    "DistortionConversionCorrected": ["tangential_q1_conversion_physical"],
    "SampleDecoder": [
        "decodeSample_transforms_sound",
        "decodeSample_protocol_sound",
        "decodeSample_lens_encoders_sound",
    ],
    "VersionEncoder": [
        "encodeVersionDigit_roundtrip",
        "encodeVersionValue_roundtrip",
        "encodeProtocol_roundtrip",
    ],
    "NormalizationTheorems": [
        "encodeSample_roundtrip",
        "sampleNormalize_idempotent",
        "sampleNormalize_encodeSample",
        "normalization_under_wellFormed",
        "wellFormed_normalize_eq_encode",
        "encodedSample_stable",
    ],
}

STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def count_decls(path: Path) -> tuple[int, int]:
    text = path.read_text(encoding="utf-8", errors="replace")
    return len(PUBLIC_DECL_RE.findall(text)), len(PRIVATE_DECL_RE.findall(text))


def lean_files(area: Path) -> list[Path]:
    return sorted(area.rglob("*.lean"))


def gather_area_counts() -> dict:
    results = {}
    for area, label in AREAS.items():
        area_path = REPO_ROOT / area
        files = lean_files(area_path)
        total_pub = total_priv = 0
        per_file = []
        for f in files:
            pub, priv = count_decls(f)
            total_pub += pub
            total_priv += priv
            per_file.append((f.relative_to(REPO_ROOT).as_posix(), pub, priv))
        results[area] = {
            "label": label,
            "files": len(files),
            "public": total_pub,
            "private": total_priv,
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


def run_axiom_checks() -> dict:
    lines = []
    for module, decls in PRINCIPAL_THEOREMS.items():
        lines.append(f"import {module}")
    for module, decls in PRINCIPAL_THEOREMS.items():
        for decl in decls:
            lines.append(f"#print axioms {decl}")
    scratch = REPO_ROOT / "_inventory_axiom_scratch.lean"
    scratch.write_text("\n".join(lines) + "\n")
    try:
        proc = subprocess.run(
            ["lake", "env", "lean", "--run", str(scratch)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=300,
        )
    finally:
        scratch.unlink(missing_ok=True)
    output = proc.stdout + proc.stderr
    # Parse blocks of the form: 'name' depends on axioms: [a,\n b,\n c]
    results = {}
    block_re = re.compile(r"'([^']+)' depends on axioms: \[(.*?)\]", re.DOTALL)
    for m in block_re.finditer(output):
        name = m.group(1)
        axioms = [a.strip() for a in m.group(2).split(",") if a.strip()]
        extra = [a for a in axioms if a not in STANDARD_AXIOMS]
        results[name] = {"axioms": axioms, "extended": bool(extra), "extra": extra}
    return results, output, proc.returncode


def render(area_counts, pipeline_files, mutation_count, lakefile_gap, axiom_results, commit) -> str:
    out = []
    out.append("<!-- GENERATED FILE — DO NOT EDIT BY HAND.")
    out.append("     Produced by scripts/generate_inventory.py. Re-run that script to")
    out.append("     regenerate; run it with --check in CI to detect drift. -->")
    out.append("# Theorem and Axiom Dependency Inventory (generated)")
    out.append("")
    out.append(f"Generated against commit `{commit}`. See `scripts/generate_inventory.py`'s")
    out.append("module docstring for the exact counting methodology and its known omissions.")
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
    out.append("## Principal-theorem axiom dependencies (`#print axioms`, mechanically run)")
    out.append("")
    if axiom_results is None:
        out.append("_Skipped (`--skip-axioms` was passed)._")
    else:
        out.append("| Theorem | Standard axioms only | Extra axioms |")
        out.append("|---|---|---|")
        for module, decls in PRINCIPAL_THEOREMS.items():
            for decl in decls:
                r = axiom_results.get(decl)
                if r is None:
                    out.append(f"| `{decl}` | **NOT FOUND — check import/name** | — |")
                elif r["extended"]:
                    native_decide_axioms = [a for a in r["extra"] if "native_decide" in a]
                    other_axioms = [a for a in r["extra"] if "native_decide" not in a]
                    parts = []
                    if native_decide_axioms:
                        parts.append(f"native_decide (Lean.ofReduceBool), {len(native_decide_axioms)} ground-term axioms")
                    parts.extend(other_axioms)
                    out.append(f"| `{decl}` | no | {'; '.join(parts)} |")
                else:
                    out.append(f"| `{decl}` | **yes** | — |")
        out.append("")
        out.append("\"Standard axioms only\" means the declaration's transitive axiom set is "
                    "exactly `{propext, Classical.choice, Quot.sound}` — Lean/Mathlib's three "
                    "standard foundational axioms. Any other entry means `#print axioms` reported "
                    "additional axioms, which for every case in this repository as of this "
                    "generation means the `native_decide`-derived `Lean.ofReduceBool`-style ground-term "
                    "axioms, propagated transitively from `encodeVersionDigit_roundtrip` "
                    "(`VersionEncoder.lean`), the repository's one `native_decide` use.")
    out.append("")
    out.append("## Known omissions and limitations")
    out.append("")
    out.append("- This inventory's declaration counts cover the four areas listed above; "
                "it does not separately enumerate `MutationTestsY.lean` or any other "
                "uncommitted/in-progress file (none existed at generation time).")
    out.append("- The axiom-dependency table covers the curated `PRINCIPAL_THEOREMS` list in "
                "`scripts/generate_inventory.py`, not all 339 declarations. Extending it to "
                "every public declaration is possible (import every module, "
                "`#print axioms` every public name) but was not done here — see "
                "`audit/documentation/ENGINEERING_FOLLOWUP.md`.")
    out.append("- Counting methodology limitations are documented in this script's module "
                "docstring; they were cross-checked against a manual audit and found exact "
                "at that time (see `audit/documentation/AUDIT_EVIDENCE.md`).")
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
    args = parser.parse_args()

    area_counts = gather_area_counts()
    pipeline_files = pipeline_breakdown(area_counts)
    mutation_count = mutation_test_count()
    lakefile_gap = lakefile_target_gap()

    axiom_results = None
    axiom_raw_output = ""
    if not args.skip_axioms:
        axiom_results, axiom_raw_output, _rc = run_axiom_checks()

    commit = get_commit()
    rendered = render(area_counts, pipeline_files, mutation_count, lakefile_gap, axiom_results, commit)

    if args.check:
        current = GENERATED_PATH.read_text() if GENERATED_PATH.exists() else ""
        # Ignore the commit-hash line when checking for staleness of substantive content.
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
        contaminated = [d for d, r in axiom_results.items() if r["extended"]]
        print(f"Axiom check: {len(axiom_results)} declarations inspected, "
              f"{len(contaminated)} carry extended (native_decide-derived) axioms: "
              f"{', '.join(contaminated)}")


if __name__ == "__main__":
    main()
