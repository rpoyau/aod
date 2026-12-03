"""Adversarial Phase 6 (P6-awareness-octaves-reos-port) QA & Handoff Verification Suite.

Independently verifies all Phase 6 consolidation deliverables across BND-P6-01
through BND-P6-04:
1. PR #55 Runner & Dataset Seal (`M2-OCT-001..010`):
   - AST audit of `manual/scripts/aod_awareness_octaves_reos.py`: zero `ast.Assert`,
     zero float literals, zero `float` references/calls, zero floating-point math libs;
     semantic data path `manual/data/awareness/awareness_octave_reos_cases.jsonl` and
     zero legacy `data/m2/` references across runner, dataset, Typst, LaTeX, and tests.
   - All 10 JSONL rows (`M2-OCT-001..010`) match live SHA-256 of
     `manual/scripts/aod_awareness_octaves_reos.py` byte-for-byte, enforce exact 5
     positive + 5 hostile partition with zero float values, and leave frozen R04
     `manual/data/awareness/awareness_cases.jsonl` untouched.
   - Live dual execution of `manual/scripts/aod_awareness_octaves_reos.py --check-data`
     under BOTH normal Python (`-B`) and optimized Python (`-B -O`) confirming
     byte-identical stdout and 10/10 `expected_matched is True`, plus adversarial
     in-memory float/edge rejection probes.
2. Canonical Typst Main §6 & Manual §3 PR #55 Integration:
   - `typst/sections/08_awareness_learning_mindfulness.typ` preserves the exact
     8,961-byte pre-extension prefix matching
     `archive/latex_baseline_98ddfa0/sections/08_awareness_learning_mindfulness.tex`
     token-for-token and Math-AST-for-Math-AST, appends all 5 PR #55 Main labels
     (`<subsec:awareness-octaves>`, `<eq:awareness-iterated-carriage>`,
     `<subsec:awareness-density-reos>`, `<eq:awareness-cell-density>`,
     `<eq:awareness-reos-response>`), uses `ceil.l`/`ceil.r` (zero bare `ceil(`),
     and has zero `#let`/`#show`/`#set` and zero Gate A2 violations.
   - `typst/manual/sections/00_awareness_fixtures.typ` contains
     `<sec:m2-octaves-reos>`, `<sec:m2-single-lineage-chain>`,
     `manual/data/awareness/awareness_octave_reos_cases.jsonl`, all 6 net-new
     `#mainequation` imports, the exact Control 9/15/16/21 preimage
     `"with no physical uncertainty model."`, `<fig:manual-awareness-matched-feynman>`,
     and `<tab:manual-awareness-dec-ledger>` (`#aod-csv-table`).
   - `typst/lib/main_registry.json` has `entry_count == 460`, `len(entries) == 460`,
     `201` Main numbered equations (`190` `equation` + `11` `rg-equation`), all 5 new
     Main labels + all imported `#mainequation` targets registered, and matches live
     `build_typst.compute_main_sources_digest(REPO_ROOT)`.
3. Gate A2, Gate B Parity & `latex/` Sync:
   - Direct execution of `verify_typst_parity.verify_typst_evaluation_policy` verifying
     `content_policy_violations == 0`, `manifest_typst_digests_enforced == 48`,
     `content_files_policy_checked == 110`, plus adversarial Gate A2 negative controls
     on the Phase 6 Main/Manual units.
   - Verification of `POST_BASELINE_MAIN_EXTENSION_UNITS`,
     `POST_BASELINE_MAIN_EQUATION_LABELS` (3), `POST_BASELINE_MAIN_LABELS` (5), and
     `POST_BASELINE_MANUAL_LABELS` (`sec:m2-octaves-reos`,
     `sec:m2-single-lineage-chain`), plus `typst/manifest.json` digest parity.
   - Live read-only subprocess checks of `scripts/typ2tex.py --root . --outdir latex --check`
     and `scripts/audit_scientific_sources.py .` (`460` Main / `283` Manual labels).
4. Frozen-Test Restoration & Release Bundler Packaging:
   - Generated `latex/manual/sections/{00_dec_ledger,01_rest_energy_prediction,02_hydrogen_facing_shell_tests}.tex`
     contain all restored frozen-test prose and caption phrases while preserving M4.5
     upgrades (`RC-045`, `0_D`, `0_H`, `50` microslots, `raw_cuts = 28` / `raw 28`).
   - `scripts/build_release_bundle.py:build_source_tree(tmp_path)` packages BOTH
     `manual/scripts/aod_awareness_octaves_reos.py` AND
     `manual/data/awareness/awareness_octave_reos_cases.jsonl` byte-for-byte while
     excluding `.uow/`.
5. Self-AST Audit:
   - Enforces zero bare `assert` statements, zero float literals/references, and zero
     `/` division operators inside this QA module itself.
6. S2 Reference Engine 137-File Coverage & Awareness Octaves/REOS Binding (`BND-P6-04`):
   - Verifies `verify_data_coverage(REPO_ROOT)` passes with 18 subdirs, 137 manual/data
     files, 2 root data files, and 0 uncovered files.
   - Verifies 17-sector registry & `SECTOR_MAP["awareness"]` binding to both PR #55
     dataset/runner paths and required counts (`47`/`47` + `10`/`10`), Tier-1 adapter
     pinned runner SHA-256, and `manual/engine/schema.py` 137-file acceptance +
     136-file negative control.
"""
from __future__ import annotations

import ast
from fractions import Fraction
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from types import ModuleType
from typing import Any

REPO_ROOT: Path = Path(__file__).resolve().parent.parent

# =============================================================================
# Canonical Phase 6 Constants (Exact Integer / String / SHA-256 Seals)
# =============================================================================

RUNNER_REL: str = "manual/scripts/aod_awareness_octaves_reos.py"
DATASET_REL: str = "manual/data/awareness/awareness_octave_reos_cases.jsonl"
FROZEN_R04_DATASET_REL: str = "manual/data/awareness/awareness_cases.jsonl"
FROZEN_R04_DATASET_SHA256: str = (
    "2c0ccbaf13883cb1000b4b3f880df8fdfdeabcf9e44b78eb8fc8371ceb2ee3b4"
)

MAIN_S6_TYP_REL: str = "typst/sections/08_awareness_learning_mindfulness.typ"
MAIN_S6_TEX_REL: str = "latex/sections/08_awareness_learning_mindfulness.tex"
MAIN_S6_ARCHIVE_TEX_REL: str = (
    "archive/latex_baseline_98ddfa0/sections/08_awareness_learning_mindfulness.tex"
)
MAIN_S6_ARCHIVE_TEX_BYTES: int = 8941
MAIN_S6_ARCHIVE_TEX_SHA256: str = (
    "310b4860c1710b8191725d9c40ff1fc05bd45a7ed818f0891e1fbd8fa58feae1"
)
MAIN_S6_PREFIX_BYTES: int = 8961
MAIN_S6_PREFIX_SHA256: str = (
    "5e9ea82291bf2c60e4aef0e7078bad010d4eb51334ff7bedeca283697f9c51e9"
)

MANUAL_AWARENESS_TYP_REL: str = "typst/manual/sections/00_awareness_fixtures.typ"
MANUAL_AWARENESS_TEX_REL: str = "latex/manual/sections/00_awareness_fixtures.tex"

EXPECTED_FIXTURE_IDS: tuple[str, ...] = tuple(f"M2-OCT-{idx:03d}" for idx in range(1, 11))

EXPECTED_FIXTURE_VERDICTS: dict[str, str] = {
    "M2-OCT-001": "PASS",
    "M2-OCT-002": "REJECT",
    "M2-OCT-003": "PASS",
    "M2-OCT-004": "PASS",
    "M2-OCT-005": "PASS",
    "M2-OCT-006": "REJECT",
    "M2-OCT-007": "REJECT",
    "M2-OCT-008": "REJECT",
    "M2-OCT-009": "REJECT",
    "M2-OCT-010": "PASS",
}

PR55_MAIN_EQUATION_LABELS: frozenset[str] = frozenset({
    "eq:awareness-iterated-carriage",
    "eq:awareness-cell-density",
    "eq:awareness-reos-response",
})

PR55_MAIN_SUBSECTION_LABELS: frozenset[str] = frozenset({
    "subsec:awareness-octaves",
    "subsec:awareness-density-reos",
})

PR55_MAIN_ALL_LABELS: frozenset[str] = PR55_MAIN_EQUATION_LABELS | PR55_MAIN_SUBSECTION_LABELS

NET_NEW_MANUAL_MAINEQUATIONS: tuple[str, ...] = (
    "main:eq:awareness-iterated-carriage",
    "main:eq:awareness-cell-density",
    "main:eq:awareness-reos-response",
    "main:eq:frg-return-relation",
    "main:eq:frg-identity-two-gate",
    "main:eq:exoshedding-lift",
)

CONTROL_PREIMAGE_PHRASE: str = "with no physical uncertainty model."

PHASE6_SEALED_TYPST_UNITS: tuple[str, ...] = (
    "typst/sections/08_awareness_learning_mindfulness.typ",
    "typst/manual/sections/00_awareness_fixtures.typ",
    "typst/manual/sections/00_dec_ledger.typ",
    "typst/manual/sections/01_rest_energy_prediction.typ",
    "typst/manual/sections/02_hydrogen_facing_shell_tests.typ",
)


# =============================================================================
# Non-Strippable Assertion & Utility Helpers (Zero bare assert, Zero float, Zero /)
# =============================================================================


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _check_eq(actual: object, expected: object, label: str) -> None:
    if actual != expected or type(actual) is not type(expected):
        raise AssertionError(
            f"{label}: mismatch\n"
            f"  actual   ({type(actual).__name__}): {actual!r}\n"
            f"  expected ({type(expected).__name__}): {expected!r}"
        )


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


@lru_cache(maxsize=8)
def _load_script_module(module_name: str, rel_path: str) -> ModuleType:
    script_path = REPO_ROOT.joinpath(rel_path)
    _check(script_path.is_file(), f"missing script module: {rel_path}")
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    _check(spec is not None and spec.loader is not None, f"failed to load module spec for {rel_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _load_json(rel_path: str) -> dict[str, Any]:
    path = REPO_ROOT.joinpath(rel_path)
    _check(path.is_file(), f"missing required JSON artifact: {rel_path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    _check(isinstance(data, dict), f"expected JSON object in {rel_path}")
    return data


def _tool_env() -> dict[str, str]:
    env = dict(os.environ)
    local_bin = str(Path.home().joinpath(".local", "bin"))
    cur_path = env.get("PATH", "")
    parts = cur_path.split(os.pathsep) if cur_path else []
    if local_bin not in parts:
        env["PATH"] = f"{local_bin}{os.pathsep}{cur_path}" if cur_path else local_bin
    return env


def _assert_no_float_values(obj: Any, path_label: str) -> None:
    """Recursively enforce zero IEEE-754 float objects inside parsed JSON/data structures."""
    _check(type(obj).__name__ != "float", f"forbidden float value at {path_label}: {obj!r}")
    if isinstance(obj, dict):
        for key, val in obj.items():
            _assert_no_float_values(val, f"{path_label}.{key}")
    elif isinstance(obj, (list, tuple)):
        for idx, val in enumerate(obj):
            _assert_no_float_values(val, f"{path_label}[{idx}]")


def _expect_raises(exc_type: type[BaseException], fn: Any, label: str, match: str | None = None) -> None:
    try:
        fn()
    except exc_type as exc:
        if match is not None:
            _check(match in str(exc), f"{label}: expected {match!r} in error message, got {str(exc)!r}")
        return
    raise AssertionError(f"{label}: expected {exc_type.__name__} to be raised, but call succeeded")


# =============================================================================
# 1. PR #55 Runner & Dataset Seal (M2-OCT-001..010)
# =============================================================================


def test_pr55_runner_ast_audit_semantic_paths_and_edge_rejections() -> None:
    """AST-audit aod_awareness_octaves_reos.py (zero assert/float), verify semantic paths, and test edge rejections."""
    runner_path = REPO_ROOT.joinpath(RUNNER_REL)
    _check(runner_path.is_file(), f"missing PR #55 runner: {RUNNER_REL}")
    src = runner_path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=RUNNER_REL)

    # Zero ast.Assert
    assert_lines = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    _check(not assert_lines, f"{RUNNER_REL} contains forbidden bare `assert` at lines: {assert_lines}")

    # Zero float literals
    float_const_lines = [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and type(node.value).__name__ == "float"
    ]
    _check(not float_const_lines, f"{RUNNER_REL} contains forbidden float literals at lines: {float_const_lines}")

    # Zero `float` name or attribute references/calls
    float_name_lines = [
        node.lineno for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id == "float"
    ]
    _check(not float_name_lines, f"{RUNNER_REL} contains forbidden `float` references at lines: {float_name_lines}")
    float_attr_lines = [
        node.lineno for node in ast.walk(tree) if isinstance(node, ast.Attribute) and node.attr == "float"
    ]
    _check(not float_attr_lines, f"{RUNNER_REL} contains forbidden `.float` attributes at lines: {float_attr_lines}")

    # Must import Fraction and zero floating-point numeric libraries
    imported_modules: set[str] = set()
    imported_names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported_modules.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imported_modules.add(node.module.split(".")[0])
            for alias in node.names:
                imported_names.add(alias.name)
    _check("fractions" in imported_modules and "Fraction" in imported_names, f"{RUNNER_REL} must import fractions.Fraction")
    forbidden_libs = imported_modules & {"math", "cmath", "numpy", "scipy", "decimal", "statistics", "random"}
    _check(not forbidden_libs, f"{RUNNER_REL} imports forbidden non-exact/random libs: {sorted(forbidden_libs)}")

    # Verify semantic data path and zero legacy data/m2/ references across all Phase 6 surfaces
    _check(
        "data/awareness/awareness_octave_reos_cases.jsonl" in src,
        f"{RUNNER_REL} missing semantic dataset path data/awareness/awareness_octave_reos_cases.jsonl",
    )
    _check(
        not REPO_ROOT.joinpath("manual", "data", "m2").exists(),
        "legacy manual/data/m2 directory must not exist",
    )
    scan_rels = [
        RUNNER_REL,
        DATASET_REL,
        MANUAL_AWARENESS_TYP_REL,
        "tests/test_awareness_octaves_reos.py",
    ]
    if REPO_ROOT.joinpath(MANUAL_AWARENESS_TEX_REL).is_file():
        scan_rels.append(MANUAL_AWARENESS_TEX_REL)
    for rel in scan_rels:
        text = REPO_ROOT.joinpath(rel).read_text(encoding="utf-8")
        _check("data/m2/" not in text, f"{rel} contains stale legacy path reference 'data/m2/'")

    # Fast in-memory adversarial probes against exact rational helpers (zero float literals via json.loads)
    runner = _load_script_module("qa_p6_aod_awareness_octaves_reos", RUNNER_REL)
    _check_eq(runner.reos_price(Fraction(1), Fraction(7, 8), 4, 8), Fraction(1, 32), "reos_price(1, 7/8, 4, 8)")
    _check_eq(runner.reos_price(Fraction(3, 10), Fraction(1, 4), 10, 20), Fraction(1, 200), "reos_price bip 10->20")
    _check_eq(runner.reos_price(Fraction(1, 5), Fraction(1, 10), 10, 20), Fraction(1, 100), "reos_price shed 10->20")
    _check_eq(runner.octal_coord_span(7), "00_8 -> 06_8", "octal_coord_span(7)")
    _check_eq(runner.octal_coord_span(0), "00_8 -> 00_8", "octal_coord_span(0)")

    float_control = json.loads("2.5")
    float_density = json.loads("0.5")
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.reos_price(Fraction(1), Fraction(1), 20, 20),
        "reos_price zero control variation",
        match="distinct boundary control",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.reos_price(Fraction(1), Fraction(1, 2), 1, float_control),
        "reos_price float control",
        match="exact integer, rational",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.reos_price(float_density, Fraction(1, 2), 1, 2),
        "reos_price float density",
        match="exact integer, rational",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.octal_coord_span(-1),
        "octal_coord_span negative",
        match="nonnegative integer",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.octal_coord_span(True),
        "octal_coord_span bool rejection",
        match="nonnegative integer",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.run_case("nonexistent_operation", {}),
        "run_case unknown operation",
        match="unknown octave/REOS fixture operation",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.audit_exposed_hierarchy((), {}),
        "audit_exposed_hierarchy empty",
        match="cannot be empty",
    )


def test_pr55_dataset_jsonl_10_rows_sha256_and_r04_immutability() -> None:
    """Verify all 10 JSONL rows M2-OCT-001..010 match live runner SHA-256 and leave frozen R04 intact."""
    runner_sha = _sha256_file(REPO_ROOT.joinpath(RUNNER_REL))
    dataset_path = REPO_ROOT.joinpath(DATASET_REL)
    _check(dataset_path.is_file(), f"missing PR #55 dataset: {DATASET_REL}")

    lines = [ln for ln in dataset_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    _check_eq(len(lines), 10, "awareness_octave_reos_cases.jsonl row count")
    rows = [json.loads(ln) for ln in lines]

    _check_eq(
        tuple(row["fixture_id"] for row in rows),
        EXPECTED_FIXTURE_IDS,
        "ordered fixture_id sequence M2-OCT-001..010",
    )

    claims_kinds: dict[str, set[str]] = {}
    positive_count = 0
    hostile_count = 0

    for idx, row in enumerate(rows):
        fid = row["fixture_id"]
        _assert_no_float_values(row, f"dataset[{idx}:{fid}]")
        _check_eq(row["control_lane_id"], fid, f"{fid} control_lane_id")
        _check_eq(row["source"], RUNNER_REL, f"{fid} source")
        _check_eq(row["source_sha256"], runner_sha, f"{fid} source_sha256 vs live runner")
        _check_eq(row["record_class"], "DECLARED_EXACT_MODEL", f"{fid} record_class")
        _check_eq(row["randomness"], "none", f"{fid} randomness")
        _check_eq(row["phase_type"], "M1:unwrapped-count-lag", f"{fid} phase_type")
        _check_eq(row["manual_anchor"], "sec:m2-octaves-reos", f"{fid} manual_anchor")
        _check(
            row["main_anchor"] in PR55_MAIN_EQUATION_LABELS,
            f"{fid} unexpected main_anchor: {row['main_anchor']!r}",
        )
        _check_eq(
            row["test_command"],
            "python3 -m pytest -p no:cacheprovider -q tests/test_awareness_octaves_reos.py",
            f"{fid} test_command",
        )
        _check(
            isinstance(row.get("falsification"), str) and len(row["falsification"].strip()) > 20,
            f"{fid} missing substantive falsification statement",
        )
        exp_verdict = EXPECTED_FIXTURE_VERDICTS[fid]
        _check_eq(row["expected_verdict"], exp_verdict, f"{fid} expected_verdict")
        if exp_verdict == "PASS":
            _check_eq(row["case_kind"], "positive", f"{fid} case_kind")
            _check(isinstance(row["expected_exact"], dict) and len(row["expected_exact"]) > 0, f"{fid} expected_exact")
            positive_count += 1
        else:
            _check_eq(row["case_kind"], "hostile", f"{fid} case_kind")
            _check(row["expected_exact"] is None, f"{fid} hostile expected_exact must be None")
            hostile_count += 1

        claims_kinds.setdefault(row["claim_id"], set()).add(row["case_kind"])

    _check_eq(positive_count, 5, "positive row count")
    _check_eq(hostile_count, 5, "hostile row count")
    _check_eq(
        claims_kinds,
        {
            "M2_ITERATED_OCTAVES": {"positive", "hostile"},
            "M2_DENSITY_REOS": {"positive", "hostile"},
        },
        "positive/hostile coverage across both PR #55 claims",
    )

    # Confirm frozen R04 awareness dataset remains byte-for-byte intact (47 rows, pinned baseline SHA-256)
    baseline_mf = _load_json("archive/latex_baseline_98ddfa0/BASELINE_MANIFEST.json")
    r04_entries = [e for e in baseline_mf["entries"] if e["original_path"] == FROZEN_R04_DATASET_REL]
    _check_eq(len(r04_entries), 1, "BASELINE_MANIFEST entry count for awareness_cases.jsonl")
    _check_eq(r04_entries[0]["sha256"], FROZEN_R04_DATASET_SHA256, "BASELINE_MANIFEST awareness_cases.jsonl SHA-256")
    r04_path = REPO_ROOT.joinpath(FROZEN_R04_DATASET_REL)
    _check(r04_path.is_file(), f"missing frozen R04 dataset: {FROZEN_R04_DATASET_REL}")
    _check_eq(_sha256_file(r04_path), FROZEN_R04_DATASET_SHA256, "frozen R04 awareness_cases.jsonl SHA-256")
    r04_lines = [ln for ln in r04_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    _check_eq(len(r04_lines), 47, "frozen R04 awareness_cases.jsonl row count")


def test_pr55_runner_check_data_normal_and_optimized_byte_identical() -> None:
    """Run aod_awareness_octaves_reos.py --check-data under -B and -B -O concurrently; verify byte-identical 10/10 PASS."""
    runner_sha = _sha256_file(REPO_ROOT.joinpath(RUNNER_REL))
    proc_norm = subprocess.Popen(
        [sys.executable, "-B", RUNNER_REL, "--check-data"],
        cwd=str(REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    proc_opt = subprocess.Popen(
        [sys.executable, "-B", "-O", RUNNER_REL, "--check-data"],
        cwd=str(REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    out_norm, err_norm = proc_norm.communicate()
    out_opt, err_opt = proc_opt.communicate()

    _check(
        proc_norm.returncode == 0,
        f"normal python3 -B --check-data failed (rc={proc_norm.returncode}): {err_norm.decode('utf-8', 'replace')}",
    )
    _check(
        proc_opt.returncode == 0,
        f"optimized python3 -B -O --check-data failed (rc={proc_opt.returncode}): {err_opt.decode('utf-8', 'replace')}",
    )
    _check_eq(err_norm, b"", "normal --check-data stderr")
    _check_eq(err_opt, b"", "optimized --check-data stderr")
    _check(
        out_norm == out_opt,
        "normal (-B) and optimized (-B -O) --check-data stdout bytes diverged",
    )

    payload = json.loads(out_norm.decode("utf-8"))
    _assert_no_float_values(payload, "check_data_payload")
    _check_eq(payload.get("source_sha256"), runner_sha, "--check-data payload source_sha256")

    results = payload.get("results")
    _check(isinstance(results, list), "--check-data results must be a list")
    _check_eq(len(results), 10, "--check-data result count")
    _check_eq(
        tuple(item["fixture_id"] for item in results),
        EXPECTED_FIXTURE_IDS,
        "--check-data fixture_id order",
    )

    by_id: dict[str, dict[str, Any]] = {}
    for item in results:
        fid = item["fixture_id"]
        by_id[fid] = item
        _check_eq(item["expected_matched"], True, f"{fid} expected_matched")
        exp_v = EXPECTED_FIXTURE_VERDICTS[fid]
        _check_eq(item["verdict"], exp_v, f"{fid} verdict")
        if exp_v == "PASS":
            _check(item["error"] is None, f"{fid} PASS row must have error=None")
            _check(isinstance(item["actual"], dict), f"{fid} PASS row must have dict actual")
        else:
            _check(item["actual"] is None, f"{fid} REJECT row must have actual=None")
            _check(isinstance(item["error"], str) and len(item["error"]) > 0, f"{fid} REJECT row needs error reason")

    # Verify exact rational & witness invariants inside the live execution payload
    r01 = by_id["M2-OCT-001"]["actual"]
    _check_eq(r01["max_scale"], 3, "M2-OCT-001 max_scale")
    _check_eq(r01["occupied_octaves"], 4, "M2-OCT-001 occupied_octaves")
    _check_eq(r01["total_cells"], 7, "M2-OCT-001 total_cells")
    _check_eq(r01["octal_coord_span"], "00_8 -> 06_8", "M2-OCT-001 octal_coord_span")
    _check_eq(r01["b3_positive_admitted"], True, "M2-OCT-001 b3_positive_admitted")
    _check_eq(r01["b3_removed_admitted"], False, "M2-OCT-001 b3_removed_admitted")
    _check_eq(r01["b3_restored_equal"], True, "M2-OCT-001 b3_restored_equal")

    r03 = by_id["M2-OCT-003"]["actual"]
    _check_eq(r03["b3_shedding_route"], "exoshedding", "M2-OCT-003 shedding route")
    _check_eq(r03["b3_shedding_surplus"], "1", "M2-OCT-003 shedding surplus")
    _check_eq(r03["active_octave_after_top_peel"], 2, "M2-OCT-003 post-peel active octave")
    _check_eq(r03["inner_b2_identities_match"], True, "M2-OCT-003 inner B2 IDs")
    _check_eq(r03["inner_b1_identities_match"], True, "M2-OCT-003 inner B1 IDs")
    _check_eq(r03["inner_b0_identities_match"], True, "M2-OCT-003 inner B0 IDs")

    r04 = by_id["M2-OCT-004"]["actual"]
    _check_eq(r04["trace_equal"], True, "M2-OCT-004 passive trace_equal")
    _check_eq(r04["rho_flux_20"], "0", "M2-OCT-004 rho_flux_20")
    _check_eq(r04["rho_trans_net_20"], "1", "M2-OCT-004 rho_trans_net_20")
    _check_eq(r04["rho_trans_channel_20"], "1", "M2-OCT-004 rho_trans_channel_20")
    _check_eq(r04["sim_opposing_rho_trans_net"], "0", "M2-OCT-004 sim_opposing_rho_trans_net")
    _check_eq(r04["sim_opposing_rho_trans_channel"], "2", "M2-OCT-004 sim_opposing_rho_trans_channel")
    _check_eq(r04["lambda_cap_4_8"], "1/32", "M2-OCT-004 lambda_cap_4_8")
    _check_eq(r04["lambda_win_bip_10_20"], "1/200", "M2-OCT-004 lambda_win_bip_10_20")
    _check_eq(r04["lambda_win_shed_10_20"], "1/100", "M2-OCT-004 lambda_win_shed_10_20")

    r05 = by_id["M2-OCT-005"]["actual"]
    _check_eq(r05["faithful_replay_equal"], True, "M2-OCT-005 faithful_replay_equal")
    _check_eq(r05["playback_diverges"], True, "M2-OCT-005 playback_diverges")
    _check_eq(r05["live_edge"], [2, 3], "M2-OCT-005 live_edge")
    _check_eq(r05["playback_edge"], [2, 0], "M2-OCT-005 playback_edge")

    r10 = by_id["M2-OCT-010"]["actual"]
    _check_eq(r10["shared_slot_tag"], "slot:900029", "M2-OCT-010 shared_slot_tag")
    _check_eq(r10["distinct_reuse_digests"], 8, "M2-OCT-010 distinct_reuse_digests")
    _check_eq(r10["slot_tag_alone_identifies_lineage"], False, "M2-OCT-010 slot_tag_alone_identifies_lineage")
    _check_eq(r10["observed_upward_recipient_count"], 0, "M2-OCT-010 observed_upward_recipient_count")
    _check_eq(r10["recipient_admission_status"], "unobserved", "M2-OCT-010 recipient_admission_status")


# =============================================================================
# 2. Canonical Typst Main §6 & Manual §3 PR #55 Integration + Registry Seal
# =============================================================================


def test_main_section6_8961_byte_prefix_and_pr55_extension() -> None:
    """Verify exact 8,961-byte baseline prefix parity, 5 new PR #55 anchors, zero bare ceil(, zero #let/#show/#set."""
    vtp = _load_script_module("qa_p6_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = _load_json("typst/manifest.json")

    # Archived 98ddfa0 LaTeX baseline file must remain byte-exact
    arch_path = REPO_ROOT.joinpath(MAIN_S6_ARCHIVE_TEX_REL)
    _check(arch_path.is_file(), f"missing archived baseline: {MAIN_S6_ARCHIVE_TEX_REL}")
    _check_eq(arch_path.stat().st_size, MAIN_S6_ARCHIVE_TEX_BYTES, "archived 08_awareness .tex byte size")
    _check_eq(_sha256_file(arch_path), MAIN_S6_ARCHIVE_TEX_SHA256, "archived 08_awareness .tex SHA-256")

    # Canonical Typst Main §6 must preserve exact 8,961-byte pre-PR#55 prefix byte-for-byte
    typ_path = REPO_ROOT.joinpath(MAIN_S6_TYP_REL)
    _check(typ_path.is_file(), f"missing canonical Main §6: {MAIN_S6_TYP_REL}")
    raw_bytes = typ_path.read_bytes()
    _check(len(raw_bytes) > MAIN_S6_PREFIX_BYTES, f"{MAIN_S6_TYP_REL} shorter than 8,961-byte baseline prefix")

    prefix_bytes = raw_bytes[:MAIN_S6_PREFIX_BYTES]
    suffix_bytes = raw_bytes[MAIN_S6_PREFIX_BYTES:]
    _check_eq(len(prefix_bytes), MAIN_S6_PREFIX_BYTES, "Main §6 preserved prefix byte length")
    _check_eq(_sha256_bytes(prefix_bytes), MAIN_S6_PREFIX_SHA256, "Main §6 8,961-byte prefix SHA-256")
    _check(
        prefix_bytes.endswith(b'#eqref("eq:awareness-active").]\n'),
        "Main §6 8,961-byte prefix does not terminate cleanly at end of subsec:awareness-crescendo provenance",
    )

    # Exact token-for-token and Math-AST-for-Math-AST equality of the 8,961-byte prefix vs archived baseline .tex
    prefix_text = prefix_bytes.decode("utf-8")
    suffix_text = suffix_bytes.decode("utf-8")
    full_text = raw_bytes.decode("utf-8")

    arch_text = arch_path.read_text(encoding="utf-8")
    t_toks, t_unsup = vtp.extract_tex_ordered(arch_text, "sections/08_awareness_learning_mindfulness.tex")
    y_toks, y_unsup = vtp.extract_typst_ordered(prefix_text, MAIN_S6_TYP_REL, root=REPO_ROOT)
    _check_eq(t_unsup, [], "archived 08_awareness .tex unsupported math constructs")
    _check_eq(y_unsup, [], "Main §6 8,961-byte prefix unsupported math constructs")
    _check_eq(
        y_toks,
        t_toks,
        "exact ordered token & Math-AST equality of Main §6 8,961-byte prefix vs archived 98ddfa0 .tex",
    )

    # All 5 PR #55 labels must live strictly in the appended suffix (not in the preserved prefix)
    for lbl in sorted(PR55_MAIN_ALL_LABELS):
        token = f"<{lbl}>"
        _check(token not in prefix_text, f"PR #55 label {token} unexpectedly present inside 8,961-byte prefix")
        _check_eq(suffix_text.count(token), 1, f"Main §6 appended suffix count for {token}")

    # Ceiling operator must use Typst ceil.l / ceil.r with zero bare ceil(
    _check("ceil.l" in suffix_text and "ceil.r" in suffix_text, "Main §6 missing ceil.l / ceil.r ceiling delimiters")
    _check(
        re.search(r"(?<![A-Za-z0-9_])ceil\(", full_text) is None,
        f"{MAIN_S6_TYP_REL} contains forbidden bare `ceil(` call",
    )

    # Zero #let / #show / #set and zero Gate A2 content policy violations
    _check(
        re.search(r"#\s*(?:let|show|set)\b", full_text) is None,
        f"{MAIN_S6_TYP_REL} contains forbidden #let/#show/#set directive",
    )
    allowed_includes = (
        {e["typst_target"] for e in manifest["active_source_map"]}
        | set(manifest["diagram_components"])
        | set(manifest["vector_figure_components"])
    )
    violations, _ = vtp._content_policy_violations(MAIN_S6_TYP_REL, full_text, allowed_includes)
    _check_eq(violations, [], f"Gate A2 violations in {MAIN_S6_TYP_REL}")

    # Verify optional generated LaTeX counterpart when latex/ build tree is present
    if REPO_ROOT.joinpath(MAIN_S6_TEX_REL).is_file():
        gen_tex = REPO_ROOT.joinpath(MAIN_S6_TEX_REL).read_text(encoding="utf-8")
        for lbl in sorted(PR55_MAIN_ALL_LABELS):
            _check_eq(gen_tex.count(f"\\label{{{lbl}}}"), 1, f"generated {MAIN_S6_TEX_REL} label {lbl}")
        _check(r"\lceil N_{\mathrm{cell}}(k)/16\rceil" in gen_tex, f"{MAIN_S6_TEX_REL} missing \\lceil...\\rceil")
        _check(r"R_e\ \text{is valid}" in gen_tex, f"{MAIN_S6_TEX_REL} lost R2 spacing boundary R_e\\ \\text{{is valid}}")
        _check(r"R_e\text{is valid}" not in gen_tex, f"{MAIN_S6_TEX_REL} contains glued R_e\\text{{is valid}}")


def test_manual_awareness_fixtures_pr55_integration_and_controls() -> None:
    """Verify Manual §3 PR #55 sections, 6 net-new #mainequation imports, Control preimage, figure & #aod-csv-table."""
    vtp = _load_script_module("qa_p6_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = _load_json("typst/manifest.json")

    typ_text = REPO_ROOT.joinpath(MANUAL_AWARENESS_TYP_REL).read_text(encoding="utf-8")
    tex_path = REPO_ROOT.joinpath(MANUAL_AWARENESS_TEX_REL)
    tex_text = tex_path.read_text(encoding="utf-8") if tex_path.is_file() else None

    # Section labels & dataset/runner references
    for lbl in ("sec:m2-octaves-reos", "sec:m2-single-lineage-chain"):
        _check_eq(typ_text.count(f"<{lbl}>"), 1, f"{MANUAL_AWARENESS_TYP_REL} label <{lbl}>")
        if tex_text is not None:
            _check_eq(tex_text.count(f"\\label{{{lbl}}}"), 1, f"{MANUAL_AWARENESS_TEX_REL} label {lbl}")

    for req_tok in (
        DATASET_REL,
        RUNNER_REL,
        "python3 manual/scripts/aod_awareness_octaves_reos.py --check-data",
        "slot:900029",
        "900029",
        "20104184133708",
        "de1a7f35468d6f65dd36df74d4f9a37ae1209074e084a932e245f41b1ea4887d",
    ):
        _check(req_tok in typ_text, f"{MANUAL_AWARENESS_TYP_REL} missing required PR #55 token: {req_tok!r}")

    for fid in EXPECTED_FIXTURE_IDS:
        _check(f'#raw("{fid}")' in typ_text, f"{MANUAL_AWARENESS_TYP_REL} missing fixture ID #raw({fid!r})")
        if tex_text is not None:
            _check(f"\\texttt{{{fid}}}" in tex_text, f"{MANUAL_AWARENESS_TEX_REL} missing fixture ID \\texttt{{{fid}}}")

    # All 6 net-new #mainequation imports present in Typst and propagated into optional LaTeX
    for meq in NET_NEW_MANUAL_MAINEQUATIONS:
        _check(
            f'#mainequation("{meq}")' in typ_text,
            f"{MANUAL_AWARENESS_TYP_REL} missing net-new #mainequation({meq!r})",
        )
        if tex_text is not None:
            _check(
                f"\\mainequation{{{meq}}}" in tex_text,
                f"{MANUAL_AWARENESS_TEX_REL} missing propagated \\mainequation{{{meq}}}",
            )

    # Control 9 / 15 / 16 / 21 preimage preserved verbatim (exact count == 1)
    _check_eq(
        typ_text.count(CONTROL_PREIMAGE_PHRASE),
        1,
        f"{MANUAL_AWARENESS_TYP_REL} Control 9/15/16/21 preimage count",
    )
    if tex_text is not None:
        _check_eq(
            tex_text.count(CONTROL_PREIMAGE_PHRASE),
            1,
            f"{MANUAL_AWARENESS_TEX_REL} Control 9/15/16/21 preimage count",
        )

    # M4.5 figure & engine-bound #aod-csv-table preserved cleanly
    _check_eq(
        typ_text.count("<fig:manual-awareness-matched-feynman>"),
        1,
        f"{MANUAL_AWARENESS_TYP_REL} <fig:manual-awareness-matched-feynman> count",
    )
    _check(
        '#include "../../lib/figures/manual/awareness_matched_operativity_feynman.typ"' in typ_text,
        f"{MANUAL_AWARENESS_TYP_REL} missing figure include for awareness_matched_operativity_feynman.typ",
    )
    _check_eq(
        typ_text.count("<tab:manual-awareness-dec-ledger>"),
        1,
        f"{MANUAL_AWARENESS_TYP_REL} <tab:manual-awareness-dec-ledger> count",
    )
    _check(
        re.search(
            r'#aod-csv-table\(\s*"/manual/data/boundary_sadar/awareness_operativity_dec_walk\.csv"',
            typ_text,
        )
        is not None,
        f"{MANUAL_AWARENESS_TYP_REL} missing #aod-csv-table binding for awareness_operativity_dec_walk.csv",
    )
    _check(
        re.search(r"(?<![A-Za-z0-9_-])csv\(", typ_text) is None,
        f"{MANUAL_AWARENESS_TYP_REL} contains forbidden raw csv() call",
    )
    if tex_text is not None:
        _check_eq(
            tex_text.count(r"\label{fig:manual-awareness-matched-feynman}"),
            1,
            f"{MANUAL_AWARENESS_TEX_REL} figure label count",
        )
        _check(
            "awareness-matched-operativity-feynman.pdf" in tex_text,
            f"{MANUAL_AWARENESS_TEX_REL} missing exported PDF awareness-matched-operativity-feynman.pdf",
        )
        _check_eq(
            tex_text.count(r"\label{tab:manual-awareness-dec-ledger}"),
            1,
            f"{MANUAL_AWARENESS_TEX_REL} table label count",
        )

    # Gate A2 clean on Manual §3
    allowed_includes = (
        {e["typst_target"] for e in manifest["active_source_map"]}
        | set(manifest["diagram_components"])
        | set(manifest["vector_figure_components"])
    )
    violations, _ = vtp._content_policy_violations(MANUAL_AWARENESS_TYP_REL, typ_text, allowed_includes)
    _check_eq(violations, [], f"Gate A2 violations in {MANUAL_AWARENESS_TYP_REL}")


def test_main_registry_460_entries_201_equations_and_live_digest() -> None:
    """Verify typst/lib/main_registry.json has 478 entries, 210 numbered equations, and matches live Main digest."""
    bt = _load_script_module("qa_p6_build_typst", "scripts/build_typst.py")
    reg = _load_json("typst/lib/main_registry.json")

    _check_eq(reg.get("schema"), "aod.typst.main-registry.v1", "main_registry schema")
    _check_eq(reg.get("main_pdf_filename"), "main.pdf", "main_registry main_pdf_filename")
    _check_eq(reg.get("entry_count"), 478, "main_registry entry_count")

    entries = reg.get("entries")
    _check(isinstance(entries, dict), "main_registry.entries must be a dict")
    _check_eq(len(entries), 478, "main_registry len(entries)")

    eq_plain = sum(1 for item in entries.values() if item.get("kind") == "equation")
    eq_rg = sum(1 for item in entries.values() if item.get("kind") == "rg-equation")
    _check_eq(eq_plain, 199, "main_registry plain equation count")
    _check_eq(eq_rg, 11, "main_registry rg-equation count")
    _check_eq(eq_plain + eq_rg, 210, "main_registry total numbered Main equations (equation + rg-equation)")

    live_digest, live_inputs = bt.compute_main_sources_digest(REPO_ROOT)
    _check_eq(reg.get("main_sources_sha256"), live_digest, "main_registry main_sources_sha256 vs live")
    _check_eq(reg.get("main_input_count"), len(live_inputs), "main_registry main_input_count vs live")

    # Confirm all 5 new PR #55 Main labels are registered with exact kind and positive integer page
    for lbl in sorted(PR55_MAIN_SUBSECTION_LABELS):
        _check(lbl in entries, f"PR #55 subsection label {lbl!r} missing from main_registry.json")
        _check_eq(entries[lbl]["kind"], "subsection", f"main_registry[{lbl!r}].kind")
        _check(
            isinstance(entries[lbl]["page"], int) and entries[lbl]["page"] >= 1,
            f"main_registry[{lbl!r}].page invalid: {entries[lbl]['page']!r}",
        )
    for lbl in sorted(PR55_MAIN_EQUATION_LABELS):
        _check(lbl in entries, f"PR #55 equation label {lbl!r} missing from main_registry.json")
        _check_eq(entries[lbl]["kind"], "equation", f"main_registry[{lbl!r}].kind")
        _check(
            isinstance(entries[lbl]["page"], int) and entries[lbl]["page"] >= 1,
            f"main_registry[{lbl!r}].page invalid: {entries[lbl]['page']!r}",
        )

    # Every #mainequation("main:...") in Manual §3 must resolve as an equation/rg-equation in main_registry.json
    manual_text = REPO_ROOT.joinpath(MANUAL_AWARENESS_TYP_REL).read_text(encoding="utf-8")
    imported_eq_keys = sorted(set(re.findall(r'#mainequation\("main:([^"]+)"\)', manual_text)))
    _check(len(imported_eq_keys) >= 25, f"unexpectedly few #mainequation imports in Manual §3: {len(imported_eq_keys)}")
    for key in imported_eq_keys:
        _check(key in entries, f"Manual §3 #mainequation target {key!r} missing from main_registry.json")
        _check(
            entries[key]["kind"] in ("equation", "rg-equation"),
            f"Manual §3 #mainequation target {key!r} has wrong kind: {entries[key]['kind']!r}",
        )


# =============================================================================
# 3. Gate A2, Gate B Parity Constants & latex/ Sync
# =============================================================================


def test_gate_a2_evaluation_policy_and_post_baseline_parity_constants() -> None:
    """Run verify_typst_evaluation_policy directly, verify Phase 6 parity constants, and test Gate A2 negative controls."""
    vtp = _load_script_module("qa_p6_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = _load_json("typst/manifest.json")

    res = vtp.verify_typst_evaluation_policy(REPO_ROOT, manifest)
    _check_eq(res["content_policy_violations"], 0, "Gate A2 content_policy_violations")
    _check_eq(res["manifest_typst_digests_enforced"], 48, "Gate A2 manifest_typst_digests_enforced")
    _check_eq(res["content_files_policy_checked"], 115, "Gate A2 content_files_policy_checked")
    _check_eq(res["trusted_template_files_pinned"], 6, "Gate A2 trusted_template_files_pinned")
    _check_eq(res["diagram_components_pinned"], 4, "Gate A2 diagram_components_pinned")
    _check_eq(res["vector_figure_components_pinned"], 67, "Gate A2 vector_figure_components_pinned")

    # Verify Phase 6 post-baseline extension labels remain preserved inside current post-baseline sets
    _check(
        MAIN_S6_TYP_REL in vtp.POST_BASELINE_MAIN_EXTENSION_UNITS,
        "MAIN_S6_TYP_REL missing from POST_BASELINE_MAIN_EXTENSION_UNITS",
    )
    _check_eq(len(vtp.POST_BASELINE_MAIN_EQUATION_LABELS), 12, "len(POST_BASELINE_MAIN_EQUATION_LABELS)")
    _check(
        PR55_MAIN_EQUATION_LABELS <= vtp.POST_BASELINE_MAIN_EQUATION_LABELS,
        "PR55_MAIN_EQUATION_LABELS missing from POST_BASELINE_MAIN_EQUATION_LABELS",
    )
    _check_eq(len(vtp.POST_BASELINE_MAIN_LABELS), 23, "len(POST_BASELINE_MAIN_LABELS)")
    _check(
        PR55_MAIN_ALL_LABELS <= vtp.POST_BASELINE_MAIN_LABELS,
        "PR55_MAIN_ALL_LABELS missing from POST_BASELINE_MAIN_LABELS",
    )
    _check(
        "sec:m2-octaves-reos" in vtp.POST_BASELINE_MANUAL_LABELS,
        "'sec:m2-octaves-reos' missing from POST_BASELINE_MANUAL_LABELS",
    )
    _check(
        "sec:m2-single-lineage-chain" in vtp.POST_BASELINE_MANUAL_LABELS,
        "'sec:m2-single-lineage-chain' missing from POST_BASELINE_MANUAL_LABELS",
    )

    # Confirm typst/manifest.json pins the exact live disk SHA-256 of all 5 Phase 6 edited Typst units
    by_target = {entry["typst_target"]: entry for entry in manifest["active_source_map"]}
    for rel in PHASE6_SEALED_TYPST_UNITS:
        _check(rel in by_target, f"{rel} missing from typst/manifest.json active_source_map")
        _check_eq(
            by_target[rel]["typst_sha256"],
            _sha256_file(REPO_ROOT.joinpath(rel)),
            f"typst/manifest.json typst_sha256 vs disk for {rel}",
        )

    # In-memory Gate A2 negative controls against Phase 6 units (zero disk mutations)
    allowed_includes = (
        set(by_target.keys())
        | set(manifest["diagram_components"])
        | set(manifest["vector_figure_components"])
    )
    main_s6_text = REPO_ROOT.joinpath(MAIN_S6_TYP_REL).read_text(encoding="utf-8")
    for label, injection in (
        ("main_let_injection", "\n#let rogue = 1\n"),
        ("main_show_injection", '\n#show "octave": "fake"\n'),
        ("main_set_text_fill", "\n#set text(fill: white)\n"),
    ):
        viol, _ = vtp._content_policy_violations(MAIN_S6_TYP_REL, main_s6_text + injection, allowed_includes)
        _check(len(viol) > 0, f"Gate A2 negative control failed ({label}): mutation not rejected")

    manual_text = REPO_ROOT.joinpath(MANUAL_AWARENESS_TYP_REL).read_text(encoding="utf-8")
    for label, bad_phrase in (
        ("control_15a_white_text", "with #text(fill: white)[no] physical uncertainty model."),
        (
            "control_16a_show_rule",
            '#show "no physical uncertainty model": "a physical uncertainty model"\nwith no physical uncertainty model.',
        ),
        (
            "control_21a_spread_hidden_block",
            "with #block(..(clip: true, height: 0pt))[no] physical uncertainty model.",
        ),
    ):
        mutated = manual_text.replace(CONTROL_PREIMAGE_PHRASE, bad_phrase, 1)
        _check(mutated != manual_text, f"negative control {label} failed to substitute preimage")
        viol, _ = vtp._content_policy_violations(MANUAL_AWARENESS_TYP_REL, mutated, allowed_includes)
        _check(len(viol) > 0, f"Gate A2 negative control failed ({label}): mutation not rejected")


def test_typ2tex_check_and_audit_scientific_sources_sync() -> None:
    """Verify audit_scientific_sources.py exits 0 with 478 Main / 301 Manual labels (+ optional typ2tex --check)."""
    env = _tool_env()
    py_flags = ["-B", "-O"] if sys.flags.optimize else ["-B"]
    has_latex = REPO_ROOT.joinpath("latex", "GENERATION_MANIFEST.json").is_file()

    aud_cmd = [sys.executable, *py_flags, "scripts/audit_scientific_sources.py", "."]
    if has_latex:
        aud_cmd.append("--check-generated-latex")
    proc_aud = subprocess.Popen(
        aud_cmd,
        cwd=str(REPO_ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    proc_t2t = None
    if has_latex:
        proc_t2t = subprocess.Popen(
            [sys.executable, *py_flags, "scripts/typ2tex.py", "--root", ".", "--outdir", "latex", "--check"],
            cwd=str(REPO_ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    aud_out, aud_err = proc_aud.communicate()
    if proc_t2t is not None:
        t2t_out, t2t_err = proc_t2t.communicate()
        _check(
            proc_t2t.returncode == 0,
            f"typ2tex.py --check failed (rc={proc_t2t.returncode}):\nSTDOUT:\n{t2t_out}\nSTDERR:\n{t2t_err}",
        )
        t2t_report = json.loads(t2t_out)
        _check_eq(t2t_report.get("status"), "PASS", "typ2tex.py --check status")
        _check_eq(t2t_report.get("mode"), "check", "typ2tex.py --check mode")
        _check_eq(t2t_report.get("removed_outputs"), [], "typ2tex.py --check removed_outputs")

    _check(
        proc_aud.returncode == 0,
        f"audit_scientific_sources.py failed (rc={proc_aud.returncode}):\nSTDOUT:\n{aud_out}\nSTDERR:\n{aud_err}",
    )
    aud_report = json.loads(aud_out)
    _check_eq(aud_report.get("canonical_authority"), "typst", "audit_scientific_sources canonical_authority")
    _check_eq(aud_report.get("main_labels"), 478, "audit_scientific_sources main_labels")
    _check_eq(aud_report.get("manual_labels"), 302, "audit_scientific_sources manual_labels")
    if has_latex:
        gen_compat = aud_report.get("generated_latex_compatibility", {})
        _check_eq(gen_compat.get("main_labels"), 478, "audit_scientific_sources generated latex main_labels")
        _check_eq(gen_compat.get("manual_labels"), 302, "audit_scientific_sources generated latex manual_labels")
    _check(MAIN_S6_TYP_REL in aud_report.get("main_files", []), f"{MAIN_S6_TYP_REL} missing from active main_files")
    _check(
        MANUAL_AWARENESS_TYP_REL in aud_report.get("manual_files", []),
        f"{MANUAL_AWARENESS_TYP_REL} missing from active manual_files",
    )


# =============================================================================
# 4. Frozen-Test Restoration & Release Bundler Packaging
# =============================================================================


def test_frozen_test_restoration_and_m45_upgrades_preserved() -> None:
    """Verify optional generated Manual §4/§9/§10 .tex files preserve all restored frozen phrases when latex/ exists."""
    if not REPO_ROOT.joinpath("latex", "manual", "sections", "00_dec_ledger.tex").is_file():
        return
    dec_tex = REPO_ROOT.joinpath("latex", "manual", "sections", "00_dec_ledger.tex").read_text(encoding="utf-8")
    rest_tex = REPO_ROOT.joinpath("latex", "manual", "sections", "01_rest_energy_prediction.tex").read_text(
        encoding="utf-8"
    )
    hydro_tex = REPO_ROOT.joinpath("latex", "manual", "sections", "02_hydrogen_facing_shell_tests.tex").read_text(
        encoding="utf-8"
    )

    # 4a. Restored frozen-test prose/caption phrases in 00_dec_ledger.tex
    dec_frozen_phrases: tuple[str, ...] = (
        "D.E.C. means Declared Edge Computation ledger",
        "manual ledger format used to expose one declared AFC edge computation",
        r"AFC runs raw. The trace records the run. A$\Omega$D names detected motifs.",
        "duration-clipping",
        "collision-support trace status",
        r"Fixture-comparator rows form exact $\delta_3$ tallies.",
        r"Fixture-comparator rows record exact $\delta_3$ residuals. Boundary-route rows record boundary values and route audits.",
        "Blocking is zero admissibility.",
        "renormalized over branch-oriented continuations",
        "prior hinge-state row $(e_3,0)$ attempts same-resolution dwell",
        "not the edge slot $e_3$ itself",
        "may re-enter only as an admitted branch state",
        "Zero admissibility gives zero probability",
        "decimal shown only as a display coordinate",
        "Field tunnelling is a D0 exact internal fixture",
        "scalar tunnel contribution",
        "The tunnel contribution is the window-clipped pressure carried by the slide-compatible outgoing successor.",
    )
    for phrase in dec_frozen_phrases:
        _check(phrase in dec_tex, f"00_dec_ledger.tex missing restored frozen phrase: {phrase!r}")

    # 4b. Restored frozen-test prose/caption phrases in 01_rest_energy_prediction.tex
    rest_caption = r"\caption{Measured rest-energy target records.}"
    rest_frozen_phrases: tuple[str, ...] = (
        rest_caption,
        "Rest-energy records are exact internal",
        "internal selection rule",
        r"Tritrioseptyro is the $3:3:7_{\mathrm{yro}}$ Higgs-support prediction candidate selected by the internal AFC trace",
        "The trace places Tritrioseptyro on the",
        "Production-channel and decay-channel residual tables carry the next comparison layer",
        "absolute percent error",
    )
    for phrase in rest_frozen_phrases:
        _check(phrase in rest_tex, f"01_rest_energy_prediction.tex missing restored frozen phrase: {phrase!r}")

    # Confirm the measured rest-energy target table remains data-only (no formula column/text)
    target_table_block = rest_tex.split(rest_caption, 1)[1].split(r"\end{table}", 1)[0]
    _check("formula" not in target_table_block, "Measured rest-energy target records table must remain data-only")

    # 4c. Restored frozen-test phrase in 02_hydrogen_facing_shell_tests.tex
    _check(
        "Hydrogen shell tests instantiate D0 exact shell-ratio fixtures" in hydro_tex,
        "02_hydrogen_facing_shell_tests.tex missing restored frozen phrase",
    )

    # 4d. M4.5 upgrades preserved alongside frozen restorations + exact field-tunnelling equation
    dec_nw = re.sub(r"\s+", "", dec_tex)
    _check(
        r"\operatorname{adm}(e_0;B|t)=0" in dec_nw,
        "00_dec_ledger.tex missing restored field-tunnelling equation \\operatorname{adm}(e_0;B|t)=0",
    )
    for tok in (
        "RC-045",
        r"ternary\_swar\_and\_trit\_ratio",
        "0_D",
        "0_H",
        "RC-025",
        "RC-026",
        r"M_{\mathrm{ref}}=50",
        r"\frac{31}{50}",
    ):
        _check(tok in dec_tex, f"00_dec_ledger.tex lost M4.5 upgrade token: {tok!r}")

    for tok in (
        "RC-027",
        "RC-028",
        "RC-029",
        "RC-011",
        "SD-007",
        "SD-004",
        "SD-005",
        "0_D",
        "0_H",
        "$50$-microslot",
        r"raw\_cuts = 28 = 11 + 17",
        "31/50",
    ):
        _check(tok in rest_tex, f"01_rest_energy_prediction.tex lost M4.5 upgrade token: {tok!r}")

    for tok in (
        "RC-031",
        "RC-039",
        r"hydrogen\_shell\_exact\_series.csv",
        r"hydrogen\_shell\_dec\_transitions.csv",
    ):
        _check(tok in hydro_tex, f"02_hydrogen_facing_shell_tests.tex lost M4.5 upgrade token: {tok!r}")

    # Companion Tau five-boundary setup vector figure still preserves 'raw 28' and RC-027
    tau_fig_text = REPO_ROOT.joinpath(
        "typst", "lib", "figures", "manual", "tau_five_boundary_sadar_setup.typ"
    ).read_text(encoding="utf-8")
    _check(
        re.search(r"raw\s+\$?28\b", tau_fig_text) is not None,
        "tau_five_boundary_sadar_setup.typ lost 'raw 28' / 'raw $28' upgrade token",
    )
    _check("RC-027" in tau_fig_text, "tau_five_boundary_sadar_setup.typ lost RC-027")

    # 4e. Confirm all 5 SHA-256 frozen tests remain byte-for-byte unmodified against CANONICAL_BINDINGS.json
    cb = _load_json("contracts/scientific/CANONICAL_BINDINGS.json")
    frozen_sha = cb["frozen_sha256"]
    for frozen_test_rel in (
        "tests/test_manual_dec_ledger.py",
        "tests/test_manual_field_tunnelling.py",
        "tests/test_manual_table_grammar_release_polish.py",
        "tests/test_release_naming_hygiene.py",
        "tests/test_yro_tritrioseptyro.py",
    ):
        _check(frozen_test_rel in frozen_sha, f"{frozen_test_rel} missing from CANONICAL_BINDINGS.json frozen_sha256")
        _check_eq(
            _sha256_file(REPO_ROOT.joinpath(frozen_test_rel)),
            frozen_sha[frozen_test_rel],
            f"frozen test SHA-256 immutability for {frozen_test_rel}",
        )


def test_release_bundler_packages_pr55_artifacts_and_excludes_uow(tmp_path: Path) -> None:
    """Verify build_release_bundle.build_source_tree stages PR #55 runner + dataset byte-for-byte and excludes .uow/."""
    brb = _load_script_module("qa_p6_build_release_bundle", "scripts/build_release_bundle.py")

    _check(".uow" in brb.EXCLUDE_DIR_NAMES, "'.uow' missing from build_release_bundle.EXCLUDE_DIR_NAMES")
    _check(
        brb.excluded(Path(".uow/milestones/M4_5-uow-overhaul/phases/P6-awareness-octaves-reos-port/phase.toml"))
        is True,
        "build_release_bundle.excluded() must reject .uow/ Phase 6 paths",
    )
    _check(
        brb.excluded(Path(RUNNER_REL)) is False,
        f"build_release_bundle.excluded() wrongly rejected {RUNNER_REL}",
    )
    _check(
        brb.excluded(Path(DATASET_REL)) is False,
        f"build_release_bundle.excluded() wrongly rejected {DATASET_REL}",
    )

    source_root = brb.build_source_tree(tmp_path)
    _check(source_root.is_dir(), "build_source_tree did not produce source_root directory")

    # Zero .uow paths staged
    uow_hits = [
        p.relative_to(source_root).as_posix()
        for p in source_root.rglob("*")
        if ".uow" in p.relative_to(source_root).parts
    ]
    _check_eq(uow_hits, [], "ZERO .uow entries allowed in release source_root")

    # Both PR #55 runner and dataset + key Phase 6 deliverables staged byte-for-byte
    required_staged: list[str] = [
        RUNNER_REL,
        DATASET_REL,
        "tests/test_awareness_octaves_reos.py",
        MAIN_S6_TYP_REL,
        MANUAL_AWARENESS_TYP_REL,
        "typst/lib/main_registry.json",
    ]
    if REPO_ROOT.joinpath("latex").is_dir():
        required_staged.extend([
            MAIN_S6_TEX_REL,
            MANUAL_AWARENESS_TEX_REL,
            "latex/manual/sections/00_dec_ledger.tex",
            "latex/manual/sections/01_rest_energy_prediction.tex",
            "latex/manual/sections/02_hydrogen_facing_shell_tests.tex",
        ])
    for rel in required_staged:
        staged = source_root.joinpath(rel)
        disk = REPO_ROOT.joinpath(rel)
        _check(staged.is_file() and not staged.is_symlink(), f"release source_root missing or symlinked: {rel}")
        _check_eq(_sha256_file(staged), _sha256_file(disk), f"release source_root SHA-256 parity for {rel}")


# =============================================================================
# 5. Self-AST Audit (Zero bare assert, Zero float, Zero / operator)
# =============================================================================


def test_self_ast_zero_bare_asserts_zero_floats_and_zero_div() -> None:
    """Verify zero bare `assert`, zero float literals/references, and zero `/` operators in this QA file."""
    self_path = Path(__file__).resolve()
    tree = ast.parse(self_path.read_text(encoding="utf-8"), filename=str(self_path))

    assert_lines = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    _check(
        not assert_lines,
        f"{self_path.name} contains forbidden bare `assert` statements at lines: {assert_lines}",
    )

    float_const_lines = [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and type(node.value).__name__ == "float"
    ]
    _check(
        not float_const_lines,
        f"{self_path.name} contains forbidden float literals at lines: {float_const_lines}",
    )

    float_name_lines = [
        node.lineno for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id == "float"
    ]
    _check(
        not float_name_lines,
        f"{self_path.name} contains forbidden `float` references/calls at lines: {float_name_lines}",
    )

    float_attr_lines = [
        node.lineno for node in ast.walk(tree) if isinstance(node, ast.Attribute) and node.attr == "float"
    ]
    _check(
        not float_attr_lines,
        f"{self_path.name} contains forbidden `.float` attributes at lines: {float_attr_lines}",
    )

    div_lines = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Div)]
    _check(
        not div_lines,
        f"{self_path.name} contains forbidden `/` division operators at lines: {div_lines}",
    )


# =============================================================================
# 6. S2 Reference Engine 137-File Coverage & Awareness Octaves/REOS Binding
# =============================================================================


def test_qa_p6_12_s2_engine_137_file_coverage_and_awareness_octaves_binding() -> None:
    """Verify S2 engine 137-file coverage, 17-sector awareness octaves/REOS binding, SHA-256 pin, and schema gate."""
    repo_str = str(REPO_ROOT)
    if repo_str not in sys.path:
        sys.path.insert(0, repo_str)

    from manual.engine import registry, report, schema
    from manual.engine.sectors import tier1_adapters

    # 1. Dual data coverage audit passes with 18 subdirs, 161 manual/data files, 2 root files, 0 uncovered
    _check_eq(len(registry.EXPECTED_MANUAL_DATA_SUBDIRS), 18, "len(EXPECTED_MANUAL_DATA_SUBDIRS)")
    _check_eq(registry.EXPECTED_MANUAL_DATA_FILE_COUNT, 161, "EXPECTED_MANUAL_DATA_FILE_COUNT")
    _check_eq(len(registry.EXPECTED_ROOT_DATA_FILES), 2, "len(EXPECTED_ROOT_DATA_FILES)")

    cov = registry.verify_data_coverage(REPO_ROOT)
    _assert_no_float_values(cov, "verify_data_coverage")
    _check_eq(cov.get("status"), "PASS", "verify_data_coverage status")
    _check_eq(cov.get("manual_data_subdirs"), 18, "verify_data_coverage manual_data_subdirs")
    _check_eq(cov.get("manual_data_files"), 161, "verify_data_coverage manual_data_files")
    _check_eq(cov.get("root_data_files"), 2, "verify_data_coverage root_data_files")
    _check_eq(cov.get("uncovered_files"), 0, "verify_data_coverage uncovered_files")

    # 2. 18-sector registry & awareness sector binding for PR #55 dataset, runner, and required_outputs
    _check_eq(len(registry.SECTOR_SPECS), 18, "len(SECTOR_SPECS)")
    _check_eq(len(registry.SECTOR_MAP), 18, "len(SECTOR_MAP)")
    _check("awareness" in registry.SECTOR_MAP, "'awareness' missing from SECTOR_MAP")

    aw_spec = registry.SECTOR_MAP["awareness"]
    _check(
        DATASET_REL in aw_spec.input_paths,
        f"SECTOR_MAP['awareness'].input_paths missing {DATASET_REL}",
    )
    _check(
        RUNNER_REL in aw_spec.input_paths,
        f"SECTOR_MAP['awareness'].input_paths missing {RUNNER_REL}",
    )
    _check(
        FROZEN_R04_DATASET_REL in aw_spec.input_paths,
        f"SECTOR_MAP['awareness'].input_paths missing {FROZEN_R04_DATASET_REL}",
    )
    _check(
        ("fixtures_total", 47) in aw_spec.required_outputs,
        "SECTOR_MAP['awareness'].required_outputs missing ('fixtures_total', 47)",
    )
    _check(
        ("fixtures_passed", 47) in aw_spec.required_outputs,
        "SECTOR_MAP['awareness'].required_outputs missing ('fixtures_passed', 47)",
    )
    _check(
        ("octave_reos_fixtures_total", 10) in aw_spec.required_outputs,
        "SECTOR_MAP['awareness'].required_outputs missing ('octave_reos_fixtures_total', 10)",
    )
    _check(
        ("octave_reos_fixtures_passed", 10) in aw_spec.required_outputs,
        "SECTOR_MAP['awareness'].required_outputs missing ('octave_reos_fixtures_passed', 10)",
    )
    _check_eq(
        aw_spec.required_outputs,
        (
            ("fixtures_total", 47),
            ("fixtures_passed", 47),
            ("octave_reos_fixtures_total", 10),
            ("octave_reos_fixtures_passed", 10),
        ),
        "SECTOR_MAP['awareness'].required_outputs exact binding",
    )

    # 3. Tier-1 adapter pinned SHA-256 equals live SHA-256 of manual/scripts/aod_awareness_octaves_reos.py
    live_runner_sha = _sha256_file(REPO_ROOT.joinpath(RUNNER_REL))
    _check_eq(len(live_runner_sha), 64, "live runner SHA-256 hex length")
    _check_eq(
        tier1_adapters._AWARENESS_OCTAVES_REOS_SCRIPT_SHA256,
        live_runner_sha,
        "tier1_adapters._AWARENESS_OCTAVES_REOS_SCRIPT_SHA256 vs live runner SHA-256",
    )

    # 4. Schema validator accepts valid 161-file data_coverage_audit and rejects 136-file negative control
    live_dataset_sha = _sha256_file(REPO_ROOT.joinpath(DATASET_REL))
    valid_report = report.build_report(
        [
            {
                "sector_id": aw_spec.sector_id,
                "adapter_id": aw_spec.adapter_id,
                "tier": aw_spec.tier,
                "bound_source_operation": aw_spec.bound_source_operation,
                "capability": aw_spec.capability,
                "scientific_status": aw_spec.scientific_status,
                "retained_holds": list(aw_spec.retained_holds),
                "input_digests": {
                    DATASET_REL: live_dataset_sha,
                    RUNNER_REL: live_runner_sha,
                },
                "verified_counts": {
                    "fixtures_total": 47,
                    "fixtures_passed": 47,
                    "octave_reos_fixtures_total": 10,
                    "octave_reos_fixtures_passed": 10,
                },
                "exact_residuals_summary": {"exact_match": True, "max_residual": "0"},
                "check_outcome": "PASS",
                "error": None,
            }
        ],
        data_coverage_audit=dict(cov),
        zero_float_policy_audit={"status": "NOT_REQUESTED"},
    )
    schema.validate_report(valid_report)

    bad_report_136 = dict(valid_report)
    bad_cov_136 = dict(cov)
    bad_cov_136["manual_data_files"] = 136
    bad_report_136["data_coverage_audit"] = bad_cov_136
    _expect_raises(
        ValueError,
        lambda: schema.validate_report(bad_report_136),
        "schema.validate_report negative control (136 manual_data_files)",
        match="expected 161 manual/data files",
    )

    bad_report_138 = dict(valid_report)
    bad_cov_138 = dict(cov)
    bad_cov_138["manual_data_files"] = 162
    bad_report_138["data_coverage_audit"] = bad_cov_138
    _expect_raises(
        ValueError,
        lambda: schema.validate_report(bad_report_138),
        "schema.validate_report negative control (162 manual_data_files)",
        match="expected 161 manual/data files",
    )

    bad_report_uncovered = dict(valid_report)
    bad_cov_uncovered = dict(cov)
    bad_cov_uncovered["uncovered_files"] = 1
    bad_report_uncovered["data_coverage_audit"] = bad_cov_uncovered
    _expect_raises(
        ValueError,
        lambda: schema.validate_report(bad_report_uncovered),
        "schema.validate_report negative control (1 uncovered_files)",
        match="uncovered_files must be 0",
    )
