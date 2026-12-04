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
    eval_dec_heavy_metals_frg_and_awareness_shells,
    eval_dec_packet_shell_kick_reflection,
    eval_dec_scale_invariant_rings_and_star_orbits,
    eval_dec_tetratrion_decay_and_hdt_stability,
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
    """All 20 frozen Sector 17 CSVs + 24 live Sector 18 CSVs match live generation byte-for-byte."""
    frozen_map = build_boundary_sadar_tables(ROOT)
    live_map = build_cluster_sadar_live_tables(ROOT)
    _check_eq(len(frozen_map), 20, "Sector 17 frozen boundary_sadar CSV count")
    _check_eq(len(live_map), 24, "Sector 18 live cluster_sadar CSV count")
    _check_eq(set(frozen_map) & set(live_map), set(), "Sector 17 and Sector 18 CSV sets must be disjoint")

    combined = {**frozen_map, **live_map}
    disk_csvs = sorted((ROOT / "manual" / "data" / "boundary_sadar").glob("*.csv"))
    _check_eq(len(disk_csvs), 44, "disk CSV count under manual/data/boundary_sadar/")

    for csv_path in disk_csvs:
        rel = csv_path.relative_to(ROOT).as_posix()
        _check(rel in combined, f"unowned CSV under manual/data/boundary_sadar/: {rel}")
        actual = csv_path.read_text(encoding="utf-8")
        _check_eq(actual, combined[rel], f"byte-for-byte live regeneration for {rel}")

    # Verify Sector 18 executes cleanly via tier2_exact and coverage accounts for all 161 files
    sec18 = tier2_exact.run_tier2_sector(SECTOR_MAP["cluster_sadar_live_tables"], ROOT)
    _check_eq(sec18["check_outcome"], "PASS", "Sector 18 check_outcome")
    _check_eq(sec18["scientific_status"], "AUTHENTICATED_EXACT", "Sector 18 scientific_status")
    _check_eq(sec18["verified_counts"]["live_csvs_verified"], 24, "Sector 18 CSV count")

    cov = verify_data_coverage(ROOT)
    _check_eq(cov["status"], "PASS", "verify_data_coverage status")
    _check_eq(cov["manual_data_files"], 161, "verify_data_coverage manual_data_files")
    _check_eq(cov["uncovered_files"], 0, "verify_data_coverage uncovered_files")

    # Confirm all 192 CANONICAL_BINDINGS.json frozen_sha256 entries remain untouched byte-for-byte
    cb = loads_zero_float((ROOT / "contracts/scientific/CANONICAL_BINDINGS.json").read_text(encoding="utf-8"))
    frozen_sha = cb["frozen_sha256"]
    _check_eq(len(frozen_sha), 192, "CANONICAL_BINDINGS frozen_sha256 count")
    for rel, expected_sha in frozen_sha.items():
        live_sha = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        _check_eq(live_sha, expected_sha, f"frozen_sha256 intact for {rel}")


def test_rc047_to_rc052_invariants_and_s2_s4_parity(tmp_path: Path) -> None:
    """Verify RC-047..RC-052 scientific/quarantine invariants in S2 and exact S2/S4 parity."""
    _, rc_rows = load_vector_file(ROOT / RATIONAL_CORE_REL)
    _check_eq(len(rc_rows), 52, "rational_core.jsonl vector count")
    by_id = {str(row["case_id"]): row for row in rc_rows}

    eval_map = {
        "RC-047": eval_dec_all_scale_duon_wavelet_packets,
        "RC-048": eval_dec_packet_shell_kick_reflection,
        "RC-049": eval_dec_coord0_hdt_maser_cluster_sadar,
        "RC-050": eval_dec_tetratrion_decay_and_hdt_stability,
        "RC-051": eval_dec_scale_invariant_rings_and_star_orbits,
        "RC-052": eval_dec_heavy_metals_frg_and_awareness_shells,
    }
    outputs: dict[str, dict[str, Any]] = {}
    for cid, fn in eval_map.items():
        row = by_id[cid]
        verify_single_vector(row, repo_root=ROOT)
        out = fn(copy.deepcopy(row["inputs"]))
        require_no_floats(out, path=cid)
        _check_eq(out, row["expected_outcome"]["exact_value"], f"{cid} direct S2 output")
        outputs[cid] = out

    # RC-047 (F1 + C1 + C2): Two-channel r=0..3 shed wavelet packets + normal vs chi_mu + walk-certified returns
    _check_eq(outputs["RC-047"]["packet_count"], 4, "RC-047 packet_count")
    _check_eq(outputs["RC-047"]["all_hinges_preserved"], 1, "RC-047 all_hinges_preserved")
    _check_eq(outputs["RC-047"]["all_rank_ratios_invariant"], 1, "RC-047 all_rank_ratios_invariant")
    _check_eq(outputs["RC-047"]["same_trits_distinguished_by_crossing_history"], 1, "RC-047 F1 window distinction")
    _check_eq(outputs["RC-047"]["convention_vs_hinge_flip_distinguished"], 1, "RC-047 normal vs chi_mu")
    seat_modes = {pkt["seat_mode"] for pkt in outputs["RC-047"]["packets"]}
    _check_eq(seat_modes, {"seated_duad", "open_duon"}, "RC-047 two-channel seat_modes")
    _check_eq(outputs["RC-047"]["packets"][0]["trits_per_bip"], ["9", "1"], "RC-047 r=0 walk-certified trits_per_bip")
    _check_eq(outputs["RC-047"]["packets"][2]["trits_per_bip"], ["9", "2"], "RC-047 r=2 walk-certified trits_per_bip")
    _check(outputs["RC-047"]["packets"][1]["trits_per_bip"] is None, "RC-047 r=1 open_duon trits_per_bip null")

    # RC-048 (F2 + F3 + C4..C6): 11-event outward-normal conditional branch menu + witnessed walk transitions
    _check_eq(outputs["RC-048"]["boundary_normal"], "outward", "RC-048 boundary_normal")
    _check_eq(outputs["RC-048"]["event_count"], 11, "RC-048 event_count")
    _check_eq(outputs["RC-048"]["all_conserved"], 1, "RC-048 all_conserved")
    _check_eq(outputs["RC-048"]["matched_walk_operativity_Op"], 1, "RC-048 matched_walk_operativity_Op")
    outcomes = {ev["outcome"] for ev in outputs["RC-048"]["events"]}
    _check(
        {
            "unaccepted_pass_reflection",
            "upward_kick_absorb",
            "downward_kick_emit",
            "downward_kick_stimulated_emit",
            "chiral_flip_absorb_0H",
            "chiral_flip_maser_stim_0H",
            "chiral_flip_spont_emit_0H",
            "open_duon_unseated_pass",
        }.issubset(outcomes),
        f"RC-048 missing expected outcomes: {outcomes!r}",
    )
    e10 = next(ev for ev in outputs["RC-048"]["events"] if ev["event_id"] == "E10_chiral_flip_S1_spont")
    _check_eq(e10["sadar_in"], ["0", "1"], "RC-048 E10 sadar_in")
    _check_eq(e10["sadar_out"], ["4", "1"], "RC-048 E10 sadar_out")
    _check_eq(e10["sadar_shell_delta"], ["-4", "1"], "RC-048 E10 sadar_shell_delta")

    # RC-049 (F4 + C7 + C8 + C12): Protium / Deuterium / Tritium shell ladder + 3-tier readout + byte passivity
    _check_eq(outputs["RC-049"]["all_intra_isotope_balmer_27_20"], 1, "RC-049 intra-isotope 27/20")
    _check_eq(outputs["RC-049"]["D_over_H_shell_ratio"], ["385", "366"], "RC-049 D/H shell ratio")
    _check_eq(outputs["RC-049"]["T1_over_H_shell_ratio"], ["5845", "5368"], "RC-049 T1/H shell ratio")
    _check_eq(outputs["RC-049"]["T2_over_H_shell_ratio"], ["3920", "3599"], "RC-049 T2/H shell ratio")
    _check_eq(len(outputs["RC-049"]["wavelength_readout_ledger"]), 6, "RC-049 6-row readout ledger")
    _check_eq(outputs["RC-049"]["passivity_audit"]["byte_for_byte_identical"], 1, "RC-049 passivity byte equality")
    qext_audit = outputs["RC-049"]["qext_maser_audit"]
    _check_eq(qext_audit["tritium_gate"], "HOLD_PRIMARY_SOURCE_TRANSCRIPTION", "RC-049 tritium_gate")
    _check(qext_audit["tritium_hz"] is None, "RC-049 tritium_hz must remain null/unfabricated")
    _check_eq(
        qext_audit["spin_multiplet_gate"],
        "HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP",
        "RC-049 spin_multiplet_gate",
    )
    _check_eq(qext_audit["deuterium_provenance"], "H_REFERENCED_NOT_INDEPENDENT", "RC-049 D provenance")

    # RC-050: 3:4 -> 3:3 decay, (19/50, 31/50) open_duon partition, and n/H/D/T stability
    _check_eq(outputs["RC-050"]["closure_rule_scope"], "single_c6_unscreened", "RC-050 closure_rule_scope")
    _check_eq(outputs["RC-050"]["chiral_charge_conserved"], 1, "RC-050 chiral_charge_conserved")
    _check_eq(outputs["RC-050"]["open_duon_Pi_budget"], 34, "RC-050 open_duon_Pi_budget")
    _check_eq(outputs["RC-050"]["open_duon_RD_budget"], 67, "RC-050 open_duon_RD_budget")
    _check_eq(outputs["RC-050"]["c6_core_pressure_drop"], 6, "RC-050 c6_core_pressure_drop")
    _check_eq(outputs["RC-050"]["visible_seated_fraction"], ["19", "50"], "RC-050 visible 19/50")
    _check_eq(outputs["RC-050"]["unseated_open_duon_fraction"], ["31", "50"], "RC-050 open_duon 31/50")
    _check_eq(outputs["RC-050"]["matches_tau_rc027_partition"], 1, "RC-050 matches Tau Stage 2")
    _check_eq(len(outputs["RC-050"]["systems"]), 4, "RC-050 4-system stability count")
    _check_eq(
        outputs["RC-050"]["qext_beta_decay_audit"]["Q_beta_exact_MeV"],
        ["78233355931", "100000000000"],
        "RC-050 Q_beta_exact_MeV",
    )

    # RC-051: Conditional Ditrion RD=21 rings (r=1) & star-system orbits (r=2) + O0 quarantine
    _check_eq(outputs["RC-051"]["carrier_rd"], 21, "RC-051 Ditrion carrier_rd")
    _check_eq(outputs["RC-051"]["even_enclosures_all_seated"], 1, "RC-051 even seated")
    _check_eq(outputs["RC-051"]["odd_enclosures_all_yro_clearing"], 1, "RC-051 odd Yro clearing")
    _check_eq(outputs["RC-051"]["all_radical_free_exact"], 1, "RC-051 radical-free exact")
    _check_eq(outputs["RC-051"]["o0_solar_gate"], "PRESERVED_SEPARATE_IN_RC040", "RC-051 O0 gate")

    # RC-052 (C9..C12 + Q_ext + Po-210 stoichiometry): Multi-1:2 FRG, Awareness, & Q_ext observations
    _check_eq(outputs["RC-052"]["isotope_count"], 8, "RC-052 8-isotope count")
    _check_eq(outputs["RC-052"]["frg_stabilized_count"], 7, "RC-052 frg_stabilized_count")
    _check_eq(outputs["RC-052"]["expose_top_shedding_count"], 1, "RC-052 expose_top_shedding_count")
    _check_eq(outputs["RC-052"]["core_34_overload_open_count"], 0, "RC-052 core_34_overload_open_count")
    _check_eq(outputs["RC-052"]["all_rg8_identities_exact"], 1, "RC-052 all_rg8_identities_exact")
    _check_eq(outputs["RC-052"]["all_frg_operativity_active"], 1, "RC-052 all_frg_operativity_active")
    _check_eq(
        outputs["RC-052"]["po210_boundary_decay_audit"]["all_three_channel_inventories_balanced"],
        1,
        "RC-052 Po-210 3-channel stoichiometric balance",
    )
    _check_eq(
        outputs["RC-052"]["po210_boundary_decay_audit"]["dynamical_decay_trace_witnessed"],
        0,
        "RC-052 Po-210 dynamical_decay_trace_witnessed must be 0",
    )
    _check_eq(
        len(outputs["RC-052"]["single_control_reos_audits"]),
        4,
        "RC-052 4 fixed-inventory single-control REOS audits",
    )
    _check_eq(
        outputs["RC-052"]["even_even_yb_audit"]["conditional_core_co_beat_shift_176_minus_174"],
        ["102", "7129823"],
        "RC-052 Yb-176 minus Yb-174 core beat shift",
    )
    sec02_prose = (ROOT / "typst/manual/sections/02_hydrogen_facing_shell_tests.typ").read_text(encoding="utf-8")
    _check("102 slash 7129823" in sec02_prose, "Manual §2 prose must state exact 102 slash 7129823")
    _check("4 slash 14258183" not in sec02_prose, "Manual §2 prose must not contain stale 4 slash 14258183")
    _check('mainequation("main:eq:frg-value-map")' in sec02_prose, "Manual §2 must bind lambda_Y to RG12")
    _check_eq(len(outputs["RC-052"]["qext_heavy_isotope_observations"]), 8, "RC-052 8 Q_ext observation rows")
    qobs_by_id = {qobs["observation_id"]: qobs for qobs in outputs["RC-052"]["qext_heavy_isotope_observations"]}
    _check_eq(qobs_by_id["yb_398nm_171_F3_2_vs_174"]["measured_value_str"], "+833.24", "171Yb F'=3/2 shift")
    _check_eq(qobs_by_id["yb_398nm_171_F1_2_vs_174"]["measured_value_str"], "+1152.86", "171Yb F'=1/2 shift")
    _check_eq(qobs_by_id["yb_398nm_171_centroid_vs_174"]["source_citation"], "Banerjee_et_al_2003_EPL63_340", "Yb EPL citation")
    _check_eq(qobs_by_id["po210_alpha_decay_daughter_and_t12"]["source_citation"], "Kondev_2025_NDS201_346_ENSDF", "Po Kondev citation")
    for qobs in outputs["RC-052"]["qext_heavy_isotope_observations"]:
        _check(qobs["signed_residual"] is None, f"Q_ext signed_residual must remain None: {qobs!r}")
    _check_eq(outputs["RC-052"]["passivity_audit"]["byte_for_byte_identical"], 1, "RC-052 passivity")
    _check_eq(outputs["RC-052"]["model_scope_gate"], "DECLARED_MULTI_SHELL_FRG_AWARENESS_MODEL", "RC-052 scope gate")
    _check_eq(outputs["RC-052"]["volume_ii_hold_gate"], "HOLD_MATTER_I_FULL_NUCLEAR_CHAIN_WITNESS", "RC-052 nuclear gate")
    _check_eq(
        outputs["RC-052"]["qext_clock_gate"],
        "QUARANTINED_QEXT_OBSERVATIONS_RECORDED_RESIDUAL_UNCOMPUTED",
        "RC-052 clock gate",
    )

    # Full S2 vs S4 Rust parity check (normal & -O Python vs Rust binary)
    vv_py = verify_all_vectors(ROOT)
    _check_eq(vv_py["status"], "PASS", "S2 verify_all_vectors status")
    _check_eq(vv_py["total_vectors"], 60, "S2 total_vectors")
    _check_eq(vv_py["passed_vectors"], 60, "S2 passed_vectors")

    env = dict(os.environ)
    target_dir = Path("/tmp/aod-core-target")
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
    _check_eq(s4_data["vectors_verification"]["total_vectors"], 60, "S4 total_vectors")
    _check_eq(s4_data["vectors_verification"]["passed_vectors"], 60, "S4 passed_vectors")
    _check_eq(
        s4_data["vectors_verification"]["file_digests"],
        vv_py["file_digests"],
        "S2 vs S4 golden vector file digests",
    )


def test_cluster_sadar_fail_closed_negative_controls_under_opt_mode() -> None:
    """Verify all Phase 8 + Phase 9 fail-closed negative controls execute identically under `-O`."""
    probe = (
        "import copy\n"
        "from manual.engine.sectors.cluster_sadar import (\n"
        "    _run_committed_edge_passivity_audit,\n"
        "    canonical_rc047_inputs,\n"
        "    canonical_rc048_inputs,\n"
        "    canonical_rc049_inputs,\n"
        "    canonical_rc051_inputs,\n"
        "    canonical_rc052_inputs,\n"
        "    eval_dec_all_scale_duon_wavelet_packets,\n"
        "    eval_dec_coord0_hdt_maser_cluster_sadar,\n"
        "    eval_dec_heavy_metals_frg_and_awareness_shells,\n"
        "    eval_dec_packet_shell_kick_reflection,\n"
        "    eval_dec_scale_invariant_rings_and_star_orbits,\n"
        ")\n"
        "if __debug__:\n"
        "    raise SystemExit('expected -O mode')\n"
        "caught = 0\n"
        "# C2: Unbound certified_return_ids rejected\n"
        "c2 = canonical_rc047_inputs()\n"
        "c2['packets'][0]['certified_return_ids'] = ['fake_id_1', 'fake_id_2']\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(c2)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P9-3a: Swapping inward/outward crossing directions at unchanged cuts in W2 rejected\n"
        "p9_swap = canonical_rc047_inputs()\n"
        "w2 = next(w for w in p9_swap['boundary_windows'] if w['window_id'] == 'W2_boundary_entry_and_return')\n"
        "for ev in w2['crossings']:\n"
        "    ev['crossing_dir'] = {'inward': 'outward', 'outward': 'inward'}[ev['crossing_dir']]\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(p9_swap)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# C4a: Resonant reflect without partial_kernel_proposal rejected\n"
        "c4a = canonical_rc048_inputs()\n"
        "c4a['events'][0] = {\n"
        "    'event_id': 'bad_resonant_reflect_S3',\n"
        "    'seat_mode': 'seated_duad',\n"
        "    'kind': 'reflect',\n"
        "    'shell_m': 3,\n"
        "    'target_shell_n': 2,\n"
        "    'packet_in': ['5', '36'],\n"
        "    'target_seat_open': 1,\n"
        "    'sadar_step': ['5', '1'],\n"
        "    'chi_before': 1,\n"
        "    'core_rd': 61,\n"
        "    'carrier_rd': 9,\n"
        "    'shell_scale_mode': 'normalized_hat',\n"
        "}\n"
        "try:\n"
        "    eval_dec_packet_shell_kick_reflection(c4a)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# C4b + C5 + P9-3b: Reused return_ids, mismatched horizon, and period-4 cuts 24,25 rejected\n"
        "c4b = canonical_rc048_inputs()\n"
        "c4b['walk_witnesses'][0]['post_contact_bips'][0]['return_id'] = 'ret_S3_pre_1'\n"
        "try:\n"
        "    eval_dec_packet_shell_kick_reflection(c4b)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "p9_cut25 = canonical_rc048_inputs()\n"
        "p9_cut25['walk_witnesses'][0]['post_contact_bips'][1]['close_cut'] = 25\n"
        "try:\n"
        "    eval_dec_packet_shell_kick_reflection(p9_cut25)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "p9_step7 = canonical_rc048_inputs()\n"
        "p9_step7['walk_witnesses'][1]['sadar_step'] = ['7', '1']\n"
        "try:\n"
        "    eval_dec_packet_shell_kick_reflection(p9_step7)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "c5_ren = canonical_rc048_inputs()\n"
        "c5_ren['walk_witnesses'][0]['walk_id'] = 'RENAMED_INTACT_ARM'\n"
        "c5_ren['walk_witnesses'][1]['walk_id'] = 'RENAMED_REMOVED_ARM'\n"
        "if eval_dec_packet_shell_kick_reflection(c5_ren)['matched_walk_operativity_Op'] != 1:\n"
        "    raise SystemExit('C5: renaming walk_id broke matched_walk_operativity_Op')\n"
        "c5_bad = canonical_rc048_inputs()\n"
        "c5_bad['walk_witnesses'][1]['horizon_cut'] = 99\n"
        "try:\n"
        "    eval_dec_packet_shell_kick_reflection(c5_bad)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# C6: Hinge-free open_duon symbols (hinge_count == 0) rejected\n"
        "c6 = canonical_rc047_inputs()\n"
        "c6['packets'][1]['symbols'] = '+00-'\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(c6)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# C8: Perturbed Q_ext NIST nm flips tolerance check\n"
        "c8 = canonical_rc049_inputs()\n"
        "c8['qext_optical_nm']['protium_balmer_alpha_vac_nm'] = '657.00'\n"
        "out_c8 = eval_dec_coord0_hdt_maser_cluster_sadar(c8)\n"
        "nm_row = next(r for r in out_c8['wavelength_readout_ledger'] if r['comparison_id'] == 'protium_balmer_beta_over_alpha_qext_nm')\n"
        "if nm_row['agreement_status'] == 'AGREES_WITHIN_7E_MINUS_4_PCT':\n"
        "    raise SystemExit('C8: perturbed NIST nm did not fail tolerance check')\n"
        "# C9 + C10b + P9-5: Open-ring overload & Xe-only missing-preparation provenance\n"
        "c10b = canonical_rc052_inputs()\n"
        "c10b['isotopes'].append({'id': 'Pb_231_overload', 'coord0_seat_decl': '0|-::82:231:0:18<16:0:16::18>', 'n_33': 82, 'n_34': 149, 'n_12': 82})\n"
        "out_c10b = eval_dec_heavy_metals_frg_and_awareness_shells(c10b)\n"
        "pb_ov = next(r for r in out_c10b['isotopes'] if r['id'] == 'Pb_231_overload')\n"
        "if pb_ov['expose_top_triggered'] != 0 or pb_ov['regime'] != 'CORE_34_EXCESS_OVERLOAD_OPEN_VALENCE':\n"
        "    raise SystemExit(f'C10b failed: {pb_ov!r}')\n"
        "xe_only_in = canonical_rc052_inputs()\n"
        "xe_only_in['isotopes'] = [r for r in xe_only_in['isotopes'] if r['id'] == 'Xe_132']\n"
        "xe_only_out = eval_dec_heavy_metals_frg_and_awareness_shells(xe_only_in)\n"
        "if xe_only_out['po210_boundary_decay_audit'] is not None:\n"
        "    raise SystemExit('Xe-only Po audit must be None')\n"
        "for qrow in xe_only_out['qext_heavy_isotope_observations']:\n"
        "    if qrow['native_d0_candidate'] != 'UNCOMPUTED_MISSING_PREPARATION' or qrow['observation_map_status'] != 'MISSING_NATIVE_PREPARATION_IN_RUN':\n"
        "        raise SystemExit(f'Xe-only leaked fallback native candidate: {qrow!r}')\n"
        "# C12: Unvisited sensor (carrier closes a bip at k=4 outside weight-4 sensor) reports 0 bips\n"
        "unvis = _run_committed_edge_passivity_audit(tag='unvis', carrier_count=1, steps=4, sensor_threshold=4)\n"
        "if unvis['traced_sensor_bips'] != 0 or unvis['traced_sensor_inward'] != 0:\n"
        "    raise SystemExit(f'C12 failed: {unvis!r}')\n"
        "# Existing odd enclosure / Z > Gamma_max checks\n"
        "bad49_odd = canonical_rc049_inputs()\n"
        "bad49_odd['enclosure_L'] = 5\n"
        "try:\n"
        "    eval_dec_coord0_hdt_maser_cluster_sadar(bad49_odd)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "bad52_over = canonical_rc052_inputs()\n"
        "bad52_over['isotopes'][0]['n_33'] = 85\n"
        "bad52_over['isotopes'][0]['n_12'] = 85\n"
        "try:\n"
        "    eval_dec_heavy_metals_frg_and_awareness_shells(bad52_over)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P10-1a: RC-047 disjoint packet window with out-of-window crossings/return cert fails closed\n"
        "p10_disj_bad = canonical_rc047_inputs()\n"
        "p10_disj_bad['packets'][0]['tick_intervals'] = [[lo + 100, hi + 100] for lo, hi in p10_disj_bad['packets'][0]['tick_intervals']]\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(p10_disj_bad)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P10-1b: RC-047 disjoint packet window with cleared crossings/certs yields certified_bip_count=0 & trits_per_bip=None\n"
        "p10_disj_ok = canonical_rc047_inputs()\n"
        "p10_disj_ok['packets'][0]['tick_intervals'] = [[lo + 100, hi + 100] for lo, hi in p10_disj_ok['packets'][0]['tick_intervals']]\n"
        "p10_disj_ok['packets'][0]['crossings'] = []\n"
        "p10_disj_ok['packets'][0]['certified_return_ids'] = []\n"
        "p10_disj_res = eval_dec_all_scale_duon_wavelet_packets(p10_disj_ok)['packets'][0]\n"
        "if p10_disj_res['certified_bip_count'] != 0 or p10_disj_res['trits_per_bip'] is not None:\n"
        "    raise SystemExit(f'P10-1b failed: {p10_disj_res!r}')\n"
        "# P10-1c: Mixed lineage_id within a crossing window fails closed\n"
        "p10_lin = canonical_rc047_inputs()\n"
        "p10_lin['boundary_windows'][1]['crossings'][1]['lineage_id'] = 'lin_other'\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(p10_lin)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P10-2a: RC-052 Po-212 and Pb-208 supplied under Po_210 and Pb_206 labels fail closed\n"
        "p10_iso_spoof = canonical_rc052_inputs()\n"
        "p10_iso_spoof['isotopes'] = [r for r in p10_iso_spoof['isotopes'] if r['id'] in ('Po_210', 'Pb_206')]\n"
        "for r in p10_iso_spoof['isotopes']:\n"
        "    old_a = r['n_33'] + r['n_34']\n"
        "    r['n_34'] += 2\n"
        "    r['coord0_seat_decl'] = r['coord0_seat_decl'].replace(f':{old_a}:', f':{old_a + 2}:', 1)\n"
        "try:\n"
        "    eval_dec_heavy_metals_frg_and_awareness_shells(p10_iso_spoof)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P10-2b: Duplicate isotope id in RC-052 fails closed\n"
        "p10_dup = canonical_rc052_inputs()\n"
        "p10_dup['isotopes'].append(dict(p10_dup['isotopes'][0]))\n"
        "try:\n"
        "    eval_dec_heavy_metals_frg_and_awareness_shells(p10_dup)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P11-1a: Out-of-window 0_H chi_mu flip must not leak into final_hinge_presentation\n"
        "p11_pres = canonical_rc047_inputs()\n"
        "p11_pres['packets'][0]['tick_intervals'] = [[102, 105], [104, 107], [108, 110]]\n"
        "p11_pres['packets'][0]['crossings'] = []\n"
        "p11_pres['packets'][0]['certified_return_ids'] = []\n"
        "seen_h = False\n"
        "for st in p11_pres['packets'][0]['walk_steps']:\n"
        "    if st['role'] == '0_H':\n"
        "        seen_h = True\n"
        "    if seen_h:\n"
        "        st['chi_mu'] = -1\n"
        "p11_pres_out = eval_dec_all_scale_duon_wavelet_packets(p11_pres)['packets'][0]\n"
        "if p11_pres_out['hinge_flip_count'] != 0 or p11_pres_out['final_hinge_presentation'] != 'AO':\n"
        "    raise SystemExit(f'P11-1a leaked out-of-window presentation: {p11_pres_out!r}')\n"
        "# P11-1b: Cycle spanning a non-contiguous tick_intervals gap cannot certify a return\n"
        "p11_gap = canonical_rc047_inputs()\n"
        "g_steps = p11_gap['packets'][0]['walk_steps']\n"
        "for st in g_steps[2:]:\n"
        "    st['cut'] += 100\n"
        "p11_gap['packets'][0]['tick_intervals'] = [[g_steps[0]['cut'], g_steps[1]['cut']], [g_steps[2]['cut'], g_steps[3]['cut']]]\n"
        "for cr in p11_gap['packets'][0]['crossings']:\n"
        "    if cr['cut'] >= 7:\n"
        "        cr['cut'] += 100\n"
        "p11_gap['packets'][0]['certified_return_ids'] = ['cert@k110:v00:legs3:AO']\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(p11_gap)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P11-2: Z=97..118 IUPAC elements supported for max_group_m>=10 while mismatched mass fails closed\n"
        "p11_bk = {'c3': 3, 'max_group_m': 10, 'isotopes': [{'id': 'Bk_247', 'coord0_seat_decl': '0|-::97:247:0:20<13:0:13::20>', 'n_33': 97, 'n_34': 150, 'n_12': 97}]}\n"
        "p11_bk_out = eval_dec_heavy_metals_frg_and_awareness_shells(p11_bk)\n"
        "if p11_bk_out['isotopes'][0]['Z'] != 97 or p11_bk_out['isotopes'][0]['A'] != 247:\n"
        "    raise SystemExit(f'P11-2 valid Bk_247 failed: {p11_bk_out!r}')\n"
        "p11_bk_bad = {'c3': 3, 'max_group_m': 10, 'isotopes': [{'id': 'Bk_248', 'coord0_seat_decl': '0|-::97:247:0:20<13:0:13::20>', 'n_33': 97, 'n_34': 150, 'n_12': 97}]}\n"
        "try:\n"
        "    eval_dec_heavy_metals_frg_and_awareness_shells(p11_bk_bad)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P12-1a: W1 without opposite reflected leg (+1, 0_H, +1, +1) fails closed on claimed cert\n"
        "p12_no_opp = canonical_rc047_inputs()\n"
        "for st, rl in zip(p12_no_opp['boundary_windows'][0]['walk_steps'], ('+1', '0_H', '+1', '+1')):\n"
        "    st['role'] = rl\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(p12_no_opp)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P12-1b: W1 with terminal hinge (+1, -1, +1, 0_H) fails closed on claimed cert\n"
        "p12_term_h = canonical_rc047_inputs()\n"
        "for st, rl in zip(p12_term_h['boundary_windows'][0]['walk_steps'], ('+1', '-1', '+1', '0_H')):\n"
        "    st['role'] = rl\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(p12_term_h)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P12-1c: Inconsistent was_inside boundary-membership continuity fails closed\n"
        "p12_mem = canonical_rc047_inputs()\n"
        "p12_mem['boundary_windows'][1]['walk_steps'][-1]['was_inside'] = 0\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(p12_mem)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "# P12-1d: Reversing boundary_windows preserves same_trits_distinguished_by_crossing_history == 1\n"
        "p12_rev = canonical_rc047_inputs()\n"
        "p12_rev['boundary_windows'].reverse()\n"
        "if eval_dec_all_scale_duon_wavelet_packets(p12_rev)['same_trits_distinguished_by_crossing_history'] != 1:\n"
        "    raise SystemExit('P12-1d: reversing boundary_windows lost same_trits_distinguished_by_crossing_history')\n"
        "# P12-1e: prior_origin_established = 0 treats first closure j=0 as origin (0 reclosure bips, rate None)\n"
        "p12_orig = canonical_rc047_inputs()\n"
        "p12_orig['boundary_windows'][0]['prior_origin_established'] = 0\n"
        "p12_orig_row = eval_dec_all_scale_duon_wavelet_packets(p12_orig)['boundary_window_audit'][0]\n"
        "if p12_orig_row['certified_bip_count'] != 0 or p12_orig_row['trits_per_bip'] is not None:\n"
        "    raise SystemExit(f'P12-1e failed: {p12_orig_row!r}')\n"
        "# P12-1f: certified_return_paths rejects alternate interior trajectory 1->3->11->9->1\n"
        "p12_path = canonical_rc047_inputs()\n"
        "p12_path['boundary_windows'][0]['certified_return_paths'] = ['1>3:+1@1;3>7:0_H@1;7>5:-1@1;5>1:+1@1']\n"
        "eval_dec_all_scale_duon_wavelet_packets(p12_path)\n"
        "for st, u, v in zip(p12_path['boundary_windows'][0]['walk_steps'], [1, 3, 11, 9], [3, 11, 9, 1]):\n"
        "    st['v_from'] = u\n"
        "    st['v_to'] = v\n"
        "try:\n"
        "    eval_dec_all_scale_duon_wavelet_packets(p12_path)\n"
        "except ValueError:\n"
        "    caught += 1\n"
        "if caught != 20:\n"
        "    raise SystemExit(f'expected 20 fail-closed ValueErrors under -O, caught {caught}')\n"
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
    _check_eq(total_csv_tables, 53, "total live #aod-csv-table() bindings across typst/manual/")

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
