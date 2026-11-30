"""
scripts/test_generate_inventory.py
Regression tests for generate_inventory.py's fail-closed axiom-inspection
pipeline (audit/ASSURANCE_INFRASTRUCTURE_HARDENING.md).

Most tests here mock `subprocess.run` so they exercise exactly the parsing/
validation logic this hardening pass added, without paying the cost of a
real `lake env lean --run` invocation (~1-3 minutes). The one exception is
`test_real_repository_state_passes`, which runs the actual tool against this
checkout and is the "normal valid repository state passes all checks" case
the task brief asks to validate — it is slow and requires a built `lake`
environment.

Run with: python -m pytest scripts/test_generate_inventory.py -v
Run only the fast tests: python -m pytest scripts/test_generate_inventory.py -v -m "not slow"
"""
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_inventory as gi  # noqa: E402


def make_decl(module="Mod", leaf="foo", is_private=False, area="opentrackio_parser", file="Mod.lean"):
    return gi.Decl(area=area, file=file, module=module, leaf=leaf, is_private=is_private)


def fake_completed(stdout="", stderr="", returncode=0):
    return subprocess.CompletedProcess(args=["lake"], returncode=returncode, stdout=stdout, stderr=stderr)


def standard_result_line(decl_id, actual_name=None):
    actual_name = actual_name or decl_id.split("::")[-1]
    return f"RESULT|{decl_id}|FOUND|{actual_name}|propext,Classical.choice,Quot.sound"


# ── Rejects: process failure ──────────────────────────────────────────────

def test_rejects_failed_lean_invocation():
    decls = [make_decl()]
    with patch("subprocess.run", return_value=fake_completed(stdout="", stderr="elaboration error", returncode=1)):
        with pytest.raises(gi.AxiomInspectionError, match="exited 1"):
            gi.run_axiom_checks(decls)


def test_rejects_timeout():
    decls = [make_decl()]
    with patch("subprocess.run", side_effect=subprocess.TimeoutExpired(cmd="lake", timeout=600)):
        with pytest.raises(gi.AxiomInspectionError, match="timed out"):
            gi.run_axiom_checks(decls)


# ── Rejects: unexpectedly empty inspection result ─────────────────────────

def test_rejects_empty_output():
    decls = [make_decl()]
    with patch("subprocess.run", return_value=fake_completed(stdout="   \n", returncode=0)):
        with pytest.raises(gi.AxiomInspectionError, match="no output"):
            gi.run_axiom_checks(decls)


# ── Rejects: a nonexistent theorem (missing declaration) ──────────────────

def test_rejects_nonexistent_theorem():
    decls = [make_decl(module="Mod", leaf="doesNotExist")]
    output = "\n".join([
        "RESULT|Mod::doesNotExist|NOTFOUND||",
        "SUMMARY|found=0|notfound=1|total=1",
    ])
    with patch("subprocess.run", return_value=fake_completed(stdout=output, returncode=0)):
        with pytest.raises(gi.AxiomInspectionError, match="could not be found"):
            gi.run_axiom_checks(decls)


# ── Rejects: incomplete axiom inspection (coverage mismatch) ──────────────

def test_rejects_incomplete_coverage():
    decls = [make_decl(module="Mod", leaf="a"), make_decl(module="Mod", leaf="b")]
    # Only one of two expected declarations reported; SUMMARY lies about it.
    output = "\n".join([
        standard_result_line("Mod::a"),
        "SUMMARY|found=1|notfound=0|total=1",
    ])
    with patch("subprocess.run", return_value=fake_completed(stdout=output, returncode=0)):
        with pytest.raises(gi.AxiomInspectionError, match="own declared total"):
            gi.run_axiom_checks(decls)


def test_rejects_summary_count_mismatch():
    decls = [make_decl(module="Mod", leaf="a")]
    # SUMMARY claims 1 found but zero RESULT|...|FOUND lines are actually present.
    output = "SUMMARY|found=1|notfound=0|total=1"
    with patch("subprocess.run", return_value=fake_completed(stdout=output, returncode=0)):
        with pytest.raises(gi.AxiomInspectionError, match="disagree"):
            gi.run_axiom_checks(decls)


# ── Rejects: malformed inspection results ─────────────────────────────────

def test_rejects_missing_summary_line():
    decls = [make_decl(module="Mod", leaf="a")]
    output = standard_result_line("Mod::a")  # no SUMMARY line at all
    with patch("subprocess.run", return_value=fake_completed(stdout=output, returncode=0)):
        with pytest.raises(gi.AxiomInspectionError, match="No SUMMARY line"):
            gi.run_axiom_checks(decls)


def test_rejects_unknown_result_status():
    decls = [make_decl(module="Mod", leaf="a")]
    output = "\n".join([
        "RESULT|Mod::a|WEIRD||",
        "SUMMARY|found=0|notfound=0|total=1",
    ])
    with patch("subprocess.run", return_value=fake_completed(stdout=output, returncode=0)):
        with pytest.raises(gi.AxiomInspectionError, match="Malformed RESULT"):
            gi.run_axiom_checks(decls)


def test_rejects_ambiguous_match():
    decls = [make_decl(module="Mod", leaf="a")]
    output = "\n".join([
        "RESULT|Mod::a|AMBIGUOUS||",
        "SUMMARY|found=0|notfound=0|total=1",
    ])
    with patch("subprocess.run", return_value=fake_completed(stdout=output, returncode=0)):
        with pytest.raises(gi.AxiomInspectionError, match="matched more than one"):
            gi.run_axiom_checks(decls)


# ── Rejects: unexpected axiom dependency ──────────────────────────────────

def test_rejects_unexpected_axiom_on_unlisted_declaration():
    results = {
        "Mod::clean_theorem": gi.DeclResult(
            "Mod::clean_theorem", "clean_theorem",
            ("propext", "Classical.choice", "Quot.sound", "someSurprisingCustomAxiom"),
        )
    }
    with pytest.raises(gi.AxiomInspectionError, match="not covered by"):
        gi.verify_axiom_results(results)


def test_rejects_wrong_extension_on_allowlisted_declaration():
    # Allowlisted for native_decide, but shows a *different* axiom instead —
    # must not be silently accepted just because the declaration is on the list.
    decl_id = "VersionEncoder::encodeVersionDigit_roundtrip"
    results = {
        decl_id: gi.DeclResult(
            decl_id, "encodeVersionDigit_roundtrip",
            ("propext", "Classical.choice", "Quot.sound", "someOtherAxiom"),
        )
    }
    with pytest.raises(gi.AxiomInspectionError, match="expected exactly the known"):
        gi.verify_axiom_results(results)


def test_accepts_exact_expected_native_decide_extension():
    decl_id = "VersionEncoder::encodeVersionDigit_roundtrip"
    axioms = ("propext", "Classical.choice", "Quot.sound", *gi.KNOWN_NATIVE_DECIDE_AXIOMS)
    results = {decl_id: gi.DeclResult(decl_id, "encodeVersionDigit_roundtrip", axioms)}
    gi.verify_axiom_results(results)  # must not raise


def test_allowlisted_declaration_becoming_clean_does_not_fail():
    decl_id = "VersionEncoder::encodeVersionDigit_roundtrip"
    results = {decl_id: gi.DeclResult(decl_id, "encodeVersionDigit_roundtrip",
                                        ("propext", "Classical.choice", "Quot.sound"))}
    gi.verify_axiom_results(results)  # improvement, not a failure


# ── Rejects: sorryAx anywhere, unconditionally ────────────────────────────

def test_rejects_sorryAx_on_unlisted_declaration():
    results = {"Mod::thm": gi.DeclResult("Mod::thm", "thm", ("propext", "sorryAx"))}
    with pytest.raises(gi.AxiomInspectionError, match="sorryAx"):
        gi.verify_axiom_results(results)


def test_rejects_sorryAx_even_on_allowlisted_declaration():
    decl_id = "VersionEncoder::encodeVersionDigit_roundtrip"
    axioms = ("propext", "Classical.choice", "Quot.sound", "sorryAx", *gi.KNOWN_NATIVE_DECIDE_AXIOMS)
    results = {decl_id: gi.DeclResult(decl_id, "encodeVersionDigit_roundtrip", axioms)}
    with pytest.raises(gi.AxiomInspectionError, match="sorryAx"):
        gi.verify_axiom_results(results)


# ── Classification sanity ─────────────────────────────────────────────────

def test_axiom_free_is_distinguished_from_standard_only():
    free = gi.DeclResult("Mod::a", "a", ())
    standard = gi.DeclResult("Mod::b", "b", ("propext",))
    assert free.is_axiom_free and not standard.is_axiom_free
    assert free.is_standard_only and standard.is_standard_only


# ── Rejects: a stale generated inventory (--check) ────────────────────────

def test_check_rejects_stale_generated_file(tmp_path, monkeypatch):
    stale = tmp_path / "theorem-inventory.md"
    stale.write_text("this is not current\n")
    monkeypatch.setattr(gi, "GENERATED_PATH", stale)
    monkeypatch.setattr(sys, "argv", ["generate_inventory.py", "--check", "--skip-axioms"])
    with pytest.raises(SystemExit) as exc:
        gi.main()
    assert exc.value.code == 1


# ── Positive path: the real repository, for real ──────────────────────────

@pytest.mark.slow
def test_real_repository_state_passes():
    """The normal valid repository state passes all checks — run for real."""
    decls = gi.discover_decls()
    assert len(decls) > 0
    results = gi.run_axiom_checks(decls, timeout=600)
    gi.verify_axiom_results(results)  # must not raise
    extended = {d for d, r in results.items() if not r.is_standard_only}
    assert extended == set(gi.EXPECTED_NATIVE_DECIDE_DECLS)
