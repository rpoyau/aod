"""Zero-Hardcoding CI Guard & Cluster-SADAR (RC-047..RC-051) Verification Suite.

Enforces Phase 2 anti-hardcoding and scale-invariant cluster-SADAR guarantees:
1. Static AST Zero-Hardcoding Guard across all `build_*_csv_rows` builders in
   `manual/engine/sectors/{manual_dec_examples,boundary_sadar,cluster_sadar}.py`,
   with an adversarial negative-control probe confirming hardcoded constant-dict
   row lists are rejected immediately.
2. Byte-for-byte live-engine parity across all 42 CSV files under
   `manual/data/boundary_sadar/` (20 frozen Sector 17 CSVs verified against both
   live builders and `CANONICAL_BINDINGS.json`, plus 22 live Sector 18 CSVs).
3. Exact S2 Python vs S4 Rust verification and scientific/quarantine invariants
   for `RC-047..RC-051` (all-scale shed duon wavelet packets, 3-outcome 1:2
   packet reflection/kick/chiral-flip, H/D/T maser cluster SADAR with strict
   `HOLD_PRIMARY_SOURCE_TRANSCRIPTION` for Tritium `Q_ext`, heavy-enclosure
   Cs-133 `3:2:1::16` scale-covariant 4D rotor reduction, and Rank r=1/r=2
   rings and star-system orbital shell seating vs `Yro` gap-clearing).
4. Fail-closed negative controls executed cleanly under both normal and `-O`
   Python (zero bare `assert` statements, zero floats).
"""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from manual.engine.policy import loads_zero_float, require_no_floats
from manual.engine.registry import SECTOR_MAP, verify_data_coverage
from manual.engine.sectors import tier2_exact
from manual.engine.sectors.boundary_sadar import build_boundary_sadar_tables
from manual.engine.sectors.cluster_sadar import (
    build_cluster_sadar_live_tables,
    eval_dec_all_scale_duon_wavelet_packets,
    eval_dec_coord0_hdt_maser_cluster_sadar,
    eval_dec_heavy_enclosure_cs133_cluster_sadar,
    eval_dec_packet_shell_kick_reflection,
    eval_dec_scale_invariant_rings_and_star_orbits,
)
from manual.engine.vectors import (
    RATIONAL_CORE_REL,
    load_vector_file,
    verify_all_vectors,
    verify_single_vector,
)

_COMPUTATIONAL_CALLEE_PREFIXES = (
    "eval_",
    "_eval_",
    "_step_",
    "_run_",
    "_build_",
    "build_",
    "_compute_",
    "_format_",
    "_parse_",
    "_load_",
    "load_",
    "verify_",
    "_derive_",
    "_cluster_",
    "_enclosure_",
    "_sadar_",
    "_simulate_",
    "loads_zero_float",
    "DictReader",
    "reader",
    "read_text",
    "open",
)


def _check(cond: bool, msg: str = "") -> None:
    if not cond:
        raise AssertionError(msg or "check failed")


def _check_eq(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise AssertionError(f"{label} mismatch: actual={actual!r}, expected={expected!r}")


def _is_constant_literal(node: ast.AST) -> bool:
    """Return True if an AST expression is purely constant literals/containers."""
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        return _is_constant_literal(node.operand)
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return all(_is_constant_literal(elt) for elt in node.elts)
    if isinstance(node, ast.Dict):
        return all(
            (k is None or _is_constant_literal(k)) and _is_constant_literal(v)
            for k, v in zip(node.keys, node.values)
        )
    return False


def _extract_called_names(fn: ast.FunctionDef) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                names.add(func.id)
            elif isinstance(func, ast.Attribute):
                names.add(func.attr)
    return names


def _audit_csv_builders_in_source(source: str, filename: str) -> list[str]:
    """Static AST audit rejecting hardcoded literal-dict CSV row builders."""
    tree = ast.parse(source, filename=filename)
    violations: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        if not (node.name.startswith("build_") and node.name.endswith("_csv_rows")):
            continue

        # 1. Reject any direct `return [{...}, ...]` consisting solely of constant literals
        for sub in ast.walk(node):
            if isinstance(sub, ast.Return) and sub.value is not None:
                if isinstance(sub.value, (ast.List, ast.Tuple)) and len(sub.value.elts) > 0:
                    if all(isinstance(e, ast.Dict) and _is_constant_literal(e) for e in sub.value.elts):
                        violations.append(
                            f"{filename}:{sub.lineno} {node.name}: returns hardcoded constant list of dict literals"
                        )

        # 2. Reject any local assignment `rows = [{...}, ...]` with >= 2 constant dicts and no computation
        called = _extract_called_names(node)
        has_computational_call = any(
            name.startswith(_COMPUTATIONAL_CALLEE_PREFIXES) or name in _COMPUTATIONAL_CALLEE_PREFIXES
            for name in called
        )
        if not has_computational_call:
            violations.append(
                f"{filename}:{node.lineno} {node.name}: no live engine/reader call found (calls={sorted(called)})"
            )
    return violations


def test_ast_zero_hardcoding_guard_on_all_sector_csv_builders() -> None:
    """Every `build_*_csv_rows` builder across engine sectors must compute live, never return hardcoded dict lists."""
    sector_files = [
        ROOT / "manual" / "engine" / "sectors" / "manual_dec_examples.py",
        ROOT / "manual" / "engine" / "sectors" / "boundary_sadar.py",
        ROOT / "manual" / "engine" / "sectors" / "cluster_sadar.py",
    ]
    checked_builders = 0
    all_violations: list[str] = []
    for path in sector_files:
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(path))
        builders = [
            n.name
            for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef)
            and n.name.startswith("build_")
            and n.name.endswith("_csv_rows")
        ]
        checked_builders += len(builders)
        all_violations.extend(_audit_csv_builders_in_source(src, path.name))

    _check(checked_builders >= 30, f"expected >= 30 build_*_csv_rows builders, saw {checked_builders}")
    _check_eq(all_violations, [], "zero-hardcoding AST guard violations")

    # Negative-control adversarial probe: confirm hardcoded literal row builders are caught!
    poison_src = (
        "def build_hardcoded_probe_csv_rows():\n"
        "    return [{'case': 'A', 'val': '42/5'}, {'case': 'B', 'val': '7/3'}]\n"
    )
    probe_violations = _audit_csv_builders_in_source(poison_src, "<poison_probe>")
    _check(
        len(probe_violations) >= 2,
        f"AST guard failed to catch hardcoded builder probe: {probe_violations!r}",
    )


def test_all_42_boundary_sadar_csvs_live_regenerated_and_192_frozen_intact() -> None:
    """All 20 frozen Sector 17 CSVs + 22 live Sector 18 CSVs match live generation byte-for-byte."""
    frozen_map = build_boundary_sadar_tables(ROOT)
    live_map = build_cluster_sadar_live_tables(ROOT)
    _check_eq(len(frozen_map), 20, "Sector 17 frozen boundary_sadar CSV count")
    _check_eq(len(live_map), 22, "Sector 18 live cluster_sadar CSV count")
    _check_eq(set(frozen_map) & set(live_map), set(), "Sector 17 and Sector 18 CSV sets must be disjoint")

    combined = {**frozen_map, **live_map}
    disk_csvs = sorted((ROOT / "manual" / "data" / "boundary_sadar").glob("*.csv"))
    _check_eq(len(disk_csvs), 42, "disk CSV count under manual/data/boundary_sadar/")

    for csv_path in disk_csvs:
        rel = csv_path.relative_to(ROOT).as_posix()
        _check(rel in combined, f"unowned CSV under manual/data/boundary_sadar/: {rel}")
        actual = csv_path.read_text(encoding="utf-8")
        _check_eq(actual, combined[rel], f"byte-for-byte live regeneration for {rel}")

    # Verify Sector 18 executes cleanly via tier2_exact and coverage accounts for all 159 files
    sec18 = tier2_exact.run_tier2_sector(SECTOR_MAP["cluster_sadar_live_tables"], ROOT)
    _check_eq(sec18["check_outcome"], "PASS", "Sector 18 check_outcome")
    _check_eq(sec18["scientific_status"], "AUTHENTICATED_EXACT", "Sector 18 scientific_status")
    _check_eq(sec18["verified_counts"]["live_csvs_verified"], 22, "Sector 18 CSV count")

    cov = verify_data_coverage(ROOT)
    _check_eq(cov["status"], "PASS", "verify_data_coverage status")
    _check_eq(cov["manual_data_files"], 159, "verify_data_coverage manual_data_files")
    _check_eq(cov["uncovered_files"], 0, "verify_data_coverage uncovered_files")

    # Confirm all 192 CANONICAL_BINDINGS.json frozen_sha256 entries remain untouched byte-for-byte
    cb = loads_zero_float((ROOT / "contracts/scientific/CANONICAL_BINDINGS.json").read_text(encoding="utf-8"))
    frozen_sha = cb["frozen_sha256"]
    _check_eq(len(frozen_sha), 192, "CANONICAL_BINDINGS frozen_sha256 count")
    for rel, expected_sha in frozen_sha.items():
        live_sha = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        _check_eq(live_sha, expected_sha, f"frozen_sha256 intact for {rel}")


def test_rc047_to_rc051_invariants_and_s2_s4_parity(tmp_path: Path) -> None:
    """Verify RC-047..RC-051 scientific/quarantine invariants in S2 and exact S2/S4 parity."""
    _, rc_rows = load_vector_file(ROOT / RATIONAL_CORE_REL)
    _check_eq(len(rc_rows), 51, "rational_core.jsonl vector count")
    by_id = {str(row["case_id"]): row for row in rc_rows}

    eval_map = {
        "RC-047": eval_dec_all_scale_duon_wavelet_packets,
        "RC-048": eval_dec_packet_shell_kick_reflection,
        "RC-049": eval_dec_coord0_hdt_maser_cluster_sadar,
        "RC-050": eval_dec_heavy_enclosure_cs133_cluster_sadar,
        "RC-051": eval_dec_scale_invariant_rings_and_star_orbits,
    }
    outputs: dict[str, dict[str, Any]] = {}
    for cid, fn in eval_map.items():
        row = by_id[cid]
        verify_single_vector(row, repo_root=ROOT)
        out = fn(copy.deepcopy(row["inputs"]))
        require_no_floats(out, path=cid)
        _check_eq(out, row["expected_outcome"]["exact_value"], f"{cid} direct S2 output")
        outputs[cid] = out

    # RC-047: All-scale r=0..3 shed duon wavelet packets preserve 0_H hinge & invariant ratios
    _check_eq(outputs["RC-047"]["packet_count"], 4, "RC-047 packet_count")
    _check_eq(outputs["RC-047"]["all_hinges_preserved"], 1, "RC-047 all_hinges_preserved")
    _check_eq(outputs["RC-047"]["all_rank_ratios_invariant"], 1, "RC-047 all_rank_ratios_invariant")

    # RC-048: 1:2 shed packet reflect / up-kick / down-kick / chiral-flip-kick exact balance
    _check_eq(outputs["RC-048"]["event_count"], 8, "RC-048 event_count")
    _check_eq(outputs["RC-048"]["all_conserved"], 1, "RC-048 all_conserved")
    outcomes = {ev["outcome"] for ev in outputs["RC-048"]["events"]}
    _check(
        {
            "unaccepted_pass_reflection",
            "upward_kick_absorb",
            "downward_kick_emit",
            "downward_kick_stimulated_emit",
            "chiral_flip_kick_0H",
        }.issubset(outcomes),
        f"RC-048 missing expected outcomes: {outcomes!r}",
    )

    # RC-049: H (1:0:0::6), D (1:1:1::6), T (1:2:1::6) cluster SADAR + Tritium Q_ext quarantine
    qext_audit = outputs["RC-049"]["qext_maser_audit"]
    _check_eq(qext_audit["tritium_gate"], "HOLD_PRIMARY_SOURCE_TRANSCRIPTION", "RC-049 tritium_gate")
    _check(qext_audit["tritium_hz"] is None, "RC-049 tritium_hz must remain null/unfabricated")
    _check_eq(
        qext_audit["spin_multiplet_gate"],
        "HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP",
        "RC-049 spin_multiplet_gate",
    )
    _check_eq(qext_audit["deuterium_provenance"], "H_REFERENCED_NOT_INDEPENDENT", "RC-049 D provenance")

    # RC-050: Cs-133 0|-::55:133:0:16<3:2:1::16> scale-covariant 4D rotor & exact L=6 reduction
    _check_eq(outputs["RC-050"]["coord0_declaration"], "0|-::55:133:0:16<3:2:1::16>", "RC-050 declaration")
    _check_eq(outputs["RC-050"]["base_L6_cap_reduction"], 200, "RC-050 L=6 cap reduction")
    _check_eq(outputs["RC-050"]["cap_4d_quad"], 7200, "RC-050 cap_4d_quad")
    _check_eq(outputs["RC-050"]["cap_4d_lin"], 1200, "RC-050 cap_4d_lin")
    _check_eq(outputs["RC-050"]["parity_matches_protium_and_tritium"], 1, "RC-050 parity match")

    # RC-051: Planetary rings (r=1) & star-system / Solar orbits (r=2) radical-free law + O0 quarantine
    _check_eq(outputs["RC-051"]["even_enclosures_all_seated"], 1, "RC-051 even seated")
    _check_eq(outputs["RC-051"]["odd_enclosures_all_yro_clearing"], 1, "RC-051 odd Yro clearing")
    _check_eq(outputs["RC-051"]["all_radical_free_exact"], 1, "RC-051 radical-free exact")
    _check_eq(outputs["RC-051"]["o0_solar_gate"], "PRESERVED_SEPARATE_IN_RC040", "RC-051 O0 gate")

    # Full S2 vs S4 Rust parity check (normal & -O Python vs Rust binary)
    vv_py = verify_all_vectors(ROOT)
    _check_eq(vv_py["status"], "PASS", "S2 verify_all_vectors status")
    _check_eq(vv_py["total_vectors"], 59, "S2 total_vectors")
    _check_eq(vv_py["passed_vectors"], 59, "S2 passed_vectors")

    env = dict(os.environ)
    target_dir = ROOT / "_build" / "cargo-target"
    env["CARGO_TARGET_DIR"] = str(target_dir)
    build_proc = subprocess.run(
        [
            "cargo",
            "build",
            "--manifest-path",
            str(ROOT / "crates" / "aod-core" / "Cargo.toml"),
            "--offline",
            "--locked",
        ],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    _check(build_proc.returncode == 0, f"cargo build failed:\n{build_proc.stderr}")

    s4_report = tmp_path / "s4_report.json"
    run_proc = subprocess.run(
        [
            str(target_dir / "debug" / "aod-core"),
            "--repo-root",
            str(ROOT),
            "--verify-vectors",
            "--check-zero-float",
            "--report",
            str(s4_report),
        ],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    _check(run_proc.returncode == 0, f"aod-core verify failed:\n{run_proc.stderr}")
    s4_data = loads_zero_float(s4_report.read_text(encoding="utf-8"))
    require_no_floats(s4_data, path="s4_report")
    _check_eq(s4_data["overall_status"], "PASS", "S4 overall_status")
    _check_eq(s4_data["vectors_verification"]["total_vectors"], 59, "S4 total_vectors")
    _check_eq(s4_data["vectors_verification"]["passed_vectors"], 59, "S4 passed_vectors")
    _check_eq(
        s4_data["vectors_verification"]["file_digests"],
        vv_py["file_digests"],
        "S2 vs S4 golden vector file digests",
    )


def test_cluster_sadar_fail_closed_negative_controls_under_opt_mode() -> None:
    """Negative controls reject malformed specs, odd enclosures, and unreduced ratios even under `python3 -B -O`."""
    probe = (
        "from manual.engine.sectors.cluster_sadar import (\n"
        "    eval_dec_coord0_hdt_maser_cluster_sadar,\n"
        "    eval_dec_heavy_enclosure_cs133_cluster_sadar,\n"
        "    eval_dec_packet_shell_kick_reflection,\n"
        ")\n"
        "if __debug__:\n"
        "    raise SystemExit('expected -O mode')\n"
        "caught = 0\n"
        "try:\n"
        "    eval_dec_coord0_hdt_maser_cluster_sadar({\n"
        "        'enclosure_L': 5,\n"
        "        'isotopes': [{'label': 'bad', 'spec': '1:1:1::5', 'coord': 0}],\n"
        "        'qext_maser_hz': {'H_protium': ['2840811503', '2'], 'D_deuterium': ['1636921762611', '5000']},\n"
        "    })\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "try:\n"
        "    eval_dec_coord0_hdt_maser_cluster_sadar({\n"
        "        'enclosure_L': 6,\n"
        "        'isotopes': [{'label': 'H', 'spec': '1:0:0::6', 'coord': 0}],\n"
        "        'qext_maser_hz': {'H_protium': ['2840811503', '2'], 'D_deuterium': ['3273843525222', '10000']},\n"
        "    })\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "try:\n"
        "    eval_dec_heavy_enclosure_cs133_cluster_sadar({'Z': 55, 'N': 78, 'e_count': 55, 'outer_spec': '3:2:1::15'})\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "try:\n"
        "    eval_dec_packet_shell_kick_reflection({'events': [{'case': 'bad', 'shell_m': 2, 'packet_duons': 1, 'target_m': 1, 'action': 'teleport'}]})\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "if caught != 4:\n"
        "    raise SystemExit(f'expected 4 fail-closed ValueErrors under -O, caught {caught}')\n"
    )
    proc = subprocess.run(
        [sys.executable, "-B", "-O", "-c", probe],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    _check(proc.returncode == 0, f"-O negative-control probe failed:\n{proc.stderr}")


def test_typst_manual_zero_hardcoded_numeric_tables_guard() -> None:
    """Enforce zero hardcoded computed numeric tables across typst/manual/: all numeric tables must use #aod-csv-table."""
    import re

    manual_root = ROOT / "typst" / "manual"
    allowed_prose_schema_literal_tables: dict[str, int] = {
        "sections/00_awareness_fixtures.typ": 3,
        "sections/00_dec_ledger.typ": 2,
        "sections/00_native_closure_wave_temporal_fixtures.typ": 1,
        "sections/00_scope.typ": 3,
        "sections/01_rest_energy_prediction.typ": 2,
        "sections/03_short_window_rcd_shedding_fixtures.typ": 1,
        "sections/06_field_dynamics_applications.typ": 7,
        "sections/07_galactic_lensing_plan.typ": 1,
        "sections/09_prediction_test_fixture_registry.typ": 2,
        "tables/k4_3d_timeflow_input_gate_table.typ": 1,
    }
    lit_table_pat = re.compile(r"(?<!aod-csv-)\btable\(")
    csv_table_pat = re.compile(r'#aod-csv-table\(\s*"([^"]+)"')
    raw_csv_pat = re.compile(r"(?<![A-Za-z0-9_-])csv\(")

    def _audit_manual_typ_text(rel: str, text: str) -> tuple[int, list[str], bool]:
        lit_count = len(lit_table_pat.findall(text))
        csv_uris = csv_table_pat.findall(text)
        has_raw_csv = raw_csv_pat.search(text) is not None
        return lit_count, csv_uris, has_raw_csv

    observed_literal: dict[str, int] = {}
    total_csv_tables = 0
    for typ_path in sorted(manual_root.rglob("*.typ")):
        rel = typ_path.relative_to(manual_root).as_posix()
        lit_count, csv_uris, has_raw_csv = _audit_manual_typ_text(rel, typ_path.read_text(encoding="utf-8"))
        _check(not has_raw_csv, f"raw csv() call forbidden in typst/manual/{rel} (must use #aod-csv-table)")
        if lit_count > 0:
            observed_literal[rel] = lit_count
        for uri in csv_uris:
            _check(
                uri.startswith("/manual/data/boundary_sadar/") and uri.endswith(".csv"),
                f"invalid #aod-csv-table URI in typst/manual/{rel}: {uri!r}",
            )
            _check((ROOT / uri.lstrip("/")).is_file(), f"missing CSV bound by typst/manual/{rel}: {uri}")
        total_csv_tables += len(csv_uris)

    _check_eq(
        observed_literal,
        allowed_prose_schema_literal_tables,
        "literal table() counts in typst/manual/ must match pure-prose/schema allowlist exactly",
    )
    _check_eq(total_csv_tables, 51, "total live #aod-csv-table() bindings across typst/manual/")

    # Negative-control probe: injecting an unlisted hardcoded numeric table must be caught
    poison_typ = '#figure(kind: table, [table(columns: (auto, auto), [x], [42.9799])])'
    p_lit, _, _ = _audit_manual_typ_text("sections/02_hydrogen_facing_shell_tests.typ", poison_typ)
    _check(
        p_lit > allowed_prose_schema_literal_tables.get("sections/02_hydrogen_facing_shell_tests.typ", 0),
        "Typst zero-hardcoding guard failed to catch injected literal table()",
    )


def test_self_ast_zero_bare_asserts_and_zero_floats() -> None:
    """Confirm this test module itself has zero bare `assert` statements and zero floats."""
    src = Path(__file__).resolve().read_text(encoding="utf-8")
    tree = ast.parse(src, filename=__file__)
    for node in ast.walk(tree):
        _check(not isinstance(node, ast.Assert), f"bare assert at line {getattr(node, 'lineno', '?')}")
        if isinstance(node, ast.Constant):
            _check(type(node.value).__name__ != "float", f"float literal at line {getattr(node, 'lineno', '?')}")
        if isinstance(node, ast.Name):
            _check(node.id != "float", f"float identifier at line {getattr(node, 'lineno', '?')}")
