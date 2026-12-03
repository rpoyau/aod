"""Comprehensive Stage 2 (S2) reference engine test suite covering Gates G1-G7.

Zero bare ``assert`` statements are used in this test module: every check goes
through ``_check(...)`` so ``python3 -B -O -m pytest`` genuinely executes every
assertion rather than silently stripping them.
"""
from __future__ import annotations

import ast
from copy import deepcopy
from fractions import Fraction
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from manual.engine import (
    BASE_COMMIT_BINDING,
    REPORT_SCHEMA,
    SECTOR_MAP,
    SECTOR_SPECS,
    VECTOR_SCHEMA,
    audit_source_tree,
    build_report,
    canonical_rational_pair,
    canonical_rational_str,
    exact_isclose,
    format_rational_fixed,
    loads_zero_float,
    parse_canonical_rational_pair,
    parse_exact_int,
    parse_printed_rational,
    registry_digest,
    require,
    require_exact_int,
    require_no_floats,
    round_rational_half_even,
    serialize_report,
    validate_report,
    validate_vector_record,
    verify_all_vectors,
    verify_data_coverage,
    verify_registry_completeness,
)
from manual.engine.cli import main as engine_main, validate_runtime_output_path
from manual.engine.sectors import tier1_adapters, tier2_exact, tier3_quarantine
from manual.engine.vectors import validate_source_binding, verify_single_vector

FAST_15_SECTORS: tuple[str, ...] = tuple(
    spec.sector_id for spec in SECTOR_SPECS if spec.sector_id != "temporal_anchor"
)


def _check(condition: bool, message: object = "") -> None:
    """Non-strippable check helper active identically under normal and ``-O`` Python."""
    if not condition:
        raise AssertionError(str(message) if message else "check failed")


def _opt_flags() -> list[str]:
    return ["-O"] * sys.flags.optimize


def _run_cli(
    args: list[str],
    *,
    cwd: Path = ROOT,
    optimize: int | None = None,
) -> subprocess.CompletedProcess[str]:
    opt = sys.flags.optimize if optimize is None else optimize
    argv = [sys.executable, "-B", *(["-O"] * opt), "-m", "manual.engine", *args]
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=300)


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    _check(spec is not None and spec.loader is not None, f"failed to load module spec from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _copy_files(dest_root: Path, rel_paths: list[str] | tuple[str, ...]) -> None:
    for rel in rel_paths:
        src = ROOT / rel
        dst = dest_root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def _repin_temp_bindings(temp_root: Path, rel_path: str) -> None:
    cb_path = temp_root / "contracts/scientific/CANONICAL_BINDINGS.json"
    doc = json.loads(cb_path.read_text(encoding="utf-8"))
    doc["frozen_sha256"][rel_path] = hashlib.sha256((temp_root / rel_path).read_bytes()).hexdigest()
    cb_path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Gate G1 — Coverage (18 Sectors + 18 manual/data Subdirs / 159 Files + Root)
# ---------------------------------------------------------------------------


def test_g1_registry_16_sectors_and_deterministic_digest():
    verify_registry_completeness()
    _check(len(SECTOR_SPECS) == 18)
    _check(len(SECTOR_MAP) == 18)
    tiers = [s.tier for s in SECTOR_SPECS]
    _check(tiers.count("tier1_canonical_adapter") == 9)
    _check(tiers.count("tier2_exact_data_verifier") == 8)
    _check(tiers.count("tier3_provenance_guard") == 1)
    d1 = registry_digest()
    d2 = registry_digest()
    _check(len(d1) == 64 and d1 == d2)

    proc = _run_cli(["--list-sectors"])
    _check(proc.returncode == 0, proc.stderr)
    listed = loads_zero_float(proc.stdout)
    _check(isinstance(listed, dict))
    _check(listed["sector_count"] == 18)
    _check(listed["registry_digest"] == d1)


def test_g1_dual_data_coverage_17_subdirs_116_files_plus_root():
    cov = verify_data_coverage(ROOT)
    _check(cov["status"] == "PASS")
    _check(cov["manual_data_subdirs"] == 18)
    _check(cov["manual_data_files"] == 160)
    _check(cov["root_data_files"] == 2)
    _check(cov["uncovered_files"] == 0)
    overlaps = cov["declared_data_overlaps"]
    _check("wavelet_shedding_simulation.csv" in overlaps)
    _check("manual/data/derived/tau_ring_diagnostic.csv" in overlaps)
    _check("manual/data/tau/aod_tau_fractal_ring_summary.csv" in overlaps)
    _check("manual/data/sparc/NGC2403_rotmod.dat" in overlaps)


def test_g1_uncovered_or_missing_manual_data_file_fails_closed(tmp_path: Path):
    shutil.copytree(ROOT / "manual/data", tmp_path / "manual/data")
    _copy_files(tmp_path, ["wavelet_shedding_simulation.csv", "cycle_shedding_summary.tex"])
    _check(verify_data_coverage(tmp_path)["status"] == "PASS")

    # Extra uncovered file fails closed
    extra = tmp_path / "manual/data/dec/unbound_extra.csv"
    extra.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="expected 160 files"):
        verify_data_coverage(tmp_path)
    extra.unlink()

    # Missing required file fails closed
    (tmp_path / "manual/data/dec/dec_hinge_slide_example.csv").unlink()
    with pytest.raises(ValueError, match="expected 160 files"):
        verify_data_coverage(tmp_path)


def test_g1_cli_rejects_unknown_duplicate_conflicting_and_empty_flags():
    _check(_run_cli(["--sector", "unknown_sector_xyz"]).returncode == 2)
    _check(_run_cli(["--sector", "dec_ledger", "--sector", "dec_ledger"]).returncode == 2)
    _check(_run_cli(["--verify-all", "--sector", "dec_ledger"]).returncode == 2)
    _check(_run_cli([]).returncode == 2)


# ---------------------------------------------------------------------------
# Gate G2 — Execution, Subprocess Isolation, -O Propagation & Group-B Safety
# ---------------------------------------------------------------------------


def test_g2_15_fast_sectors_execute_with_orthogonal_status_and_diagnostics(tmp_path: Path):
    report_path = tmp_path / "fast15_report.json"
    diag_dir = tmp_path / "diag"
    args = [
        "--check-zero-float",
        "--verify-vectors",
        "--report",
        str(report_path),
        "--diagnostics-dir",
        str(diag_dir),
    ]
    for sid in FAST_15_SECTORS:
        args.extend(["--sector", sid])

    proc = _run_cli(args)
    _check(proc.returncode == 0, proc.stderr)
    raw_text = report_path.read_text(encoding="utf-8")
    parsed = loads_zero_float(raw_text)
    _check(isinstance(parsed, dict))
    validate_report(parsed)

    _check(parsed["schema"] == REPORT_SCHEMA)
    _check(parsed["base_commit_binding"] == BASE_COMMIT_BINDING)
    _check(parsed["outcomes_summary"] == {"total_executed": 17, "PASS": 17, "FAIL": 0})
    _check(
        parsed["scientific_status_summary"]
        == {
            "AUTHENTICATED_EXACT": 10,
            "CONFORMANT_DECLARED_FIXTURE": 2,
            "RETAINED_DATA_CONFORMANT": 4,
            "UNRESOLVED_PROVENANCE_QUARANTINED": 1,
        }
    )
    _check(parsed["zero_float_policy_audit"]["status"] == "PASS")
    _check(parsed["vectors_verification"]["status"] == "PASS")
    _check(parsed["vectors_verification"]["total_vectors"] == 60)

    by_id = {sec["sector_id"]: sec for sec in parsed["sectors"]}
    pq = by_id["provenance_quarantine"]
    _check(pq["check_outcome"] == "PASS")
    _check(pq["scientific_status"] == "UNRESOLVED_PROVENANCE_QUARANTINED")
    _check(pq["capability"] == "provenance_guard")

    aw = by_id["awareness"]
    _check(aw["check_outcome"] == "PASS")
    _check(len(aw["input_digests"]) == 8)
    _check("manual/data/awareness/awareness_octave_reos_cases.jsonl" in aw["input_digests"])
    _check(
        aw["input_digests"]["manual/scripts/aod_awareness_octaves_reos.py"]
        == tier1_adapters._AWARENESS_OCTAVES_REOS_SCRIPT_SHA256
    )
    aw_counts = aw["verified_counts"]
    _check(aw_counts["fixtures_total"] == 47)
    _check(aw_counts["fixtures_passed"] == 47)
    _check(aw_counts["octave_reos_fixtures_total"] == 10)
    _check(aw_counts["octave_reos_fixtures_passed"] == 10)
    _check(aw_counts["octave_reos_positive_pass"] == 5)
    _check(aw_counts["octave_reos_hostile_reject"] == 5)

    # Temporal observation stripped absolute output path from canonical bytes
    to_sec = by_id["temporal_observation"]
    _check(to_sec["exact_residuals_summary"]["absolute_output_path_stripped"] is True)
    _check(
        to_sec["exact_residuals_summary"]["canonical_output_relpath"]
        == "manual/data/temporal_observation/temporal.json"
    )
    _check(str(ROOT) not in raw_text)

    # Diagnostics captured raw streams separately outside canonical report
    _check((diag_dir / "awareness.stdout.txt").is_file())
    _check((diag_dir / "temporal_observation.stdout.txt").is_file())
    _check((diag_dir / "native_closure_wave.stdout.txt").is_file())


def test_g2_tier1_propagates_optimize_flag_and_blocks_bytecode(monkeypatch):
    recorded: list[tuple[list[str], dict[str, str]]] = []
    real_run = subprocess.run

    def spy_run(argv, *args, **kwargs):
        recorded.append((list(argv), dict(kwargs.get("env", {}))))
        return real_run(argv, *args, **kwargs)

    monkeypatch.setattr(tier1_adapters.subprocess, "run", spy_run)
    res = tier1_adapters.run_tier1_sector(SECTOR_MAP["temporal_observation"], ROOT)
    _check(res["check_outcome"] == "PASS")
    _check(len(recorded) == 1)
    argv, env = recorded[0]
    _check("-B" in argv)
    _check(env.get("PYTHONDONTWRITEBYTECODE") == "1")
    _check(argv.count("-O") == sys.flags.optimize)

    # Explicitly prove -O propagation in a child python -O run
    probe = (
        "import sys, subprocess\n"
        "from pathlib import Path\n"
        "from manual.engine.registry import SECTOR_MAP\n"
        "from manual.engine.sectors import tier1_adapters\n"
        "seen = []\n"
        "real = subprocess.run\n"
        "def spy(argv, *a, **kw):\n"
        "    seen.append(list(argv))\n"
        "    return real(argv, *a, **kw)\n"
        "tier1_adapters.subprocess.run = spy\n"
        "tier1_adapters.run_tier1_sector(SECTOR_MAP['temporal_observation'], Path('.'))\n"
        "if seen[0].count('-O') != sys.flags.optimize or sys.flags.optimize < 1:\n"
        "    raise SystemExit(9)\n"
    )
    opt_proc = subprocess.run(
        [sys.executable, "-B", "-O", "-c", probe],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    _check(opt_proc.returncode == 0, opt_proc.stderr)


def test_g2_awareness_octaves_reos_subprocess_and_negative_controls(monkeypatch, tmp_path: Path):
    spec = SECTOR_MAP["awareness"]
    oct_script_rel = "manual/scripts/aod_awareness_octaves_reos.py"
    oct_data_rel = "manual/data/awareness/awareness_octave_reos_cases.jsonl"
    real_run = subprocess.run

    def _run_cli_pair(
        args_a: list[str], opt_a: int, args_b: list[str], opt_b: int
    ) -> tuple[tuple[int, str, str], tuple[int, str, str]]:
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        argv_a = [sys.executable, "-B", *(["-O"] * opt_a), "-m", "manual.engine", *args_a]
        argv_b = [sys.executable, "-B", *(["-O"] * opt_b), "-m", "manual.engine", *args_b]
        pa = subprocess.Popen(
            argv_a, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        pb = subprocess.Popen(
            argv_b, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        try:
            out_a, err_a = pa.communicate(timeout=300)
            out_b, err_b = pb.communicate(timeout=300)
        finally:
            for proc in (pa, pb):
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        return (pa.returncode, out_a, err_a), (pb.returncode, out_b, err_b)

    # 1. Live pass + -B / -O / PYTHONDONTWRITEBYTECODE=1 / timeout spy across both subprocesses
    recorded: list[tuple[list[str], dict[str, str], object]] = []
    captured_stdouts: list[str] = []

    def spy_run(argv, *args, **kwargs):
        recorded.append((list(argv), dict(kwargs.get("env", {})), kwargs.get("timeout")))
        proc = real_run(argv, *args, **kwargs)
        captured_stdouts.append(proc.stdout)
        return proc

    with monkeypatch.context() as mp:
        mp.setattr(tier1_adapters.subprocess, "run", spy_run)
        res = tier1_adapters.run_tier1_sector(spec, ROOT, timeout_seconds=123)

    _check(res["check_outcome"] == "PASS")
    _check(len(recorded) == 2, f"expected 2 subprocess calls for awareness, got {len(recorded)}")
    _check(len(captured_stdouts) == 2)
    r04_stdout, oct_stdout = captured_stdouts
    _check(recorded[0][0][-2:] == [str((ROOT / "manual/scripts/aod_awareness.py").resolve()), "--check-data"])
    _check(recorded[1][0][-2:] == [str((ROOT / oct_script_rel).resolve()), "--check-data"])
    for argv, env, _timeout_val in recorded:
        _check("-B" in argv)
        _check(env.get("PYTHONDONTWRITEBYTECODE") == "1")
        _check(argv.count("-O") == sys.flags.optimize)
    _check(recorded[0][2] == 123, f"subprocess #1 timeout not propagated: {recorded[0][2]!r}")
    _check(
        type(recorded[1][2]) is int and 1 <= recorded[1][2] <= 123,
        f"subprocess #2 shared remaining timeout invalid: {recorded[1][2]!r}",
    )
    _check(
        "(nested: manual/scripts/aod_awareness_octaves_reos.py --check-data)"
        in spec.bound_source_operation
    )
    _check(len(res["input_digests"]) == 8)
    _check(res["input_digests"][oct_script_rel] == tier1_adapters._AWARENESS_OCTAVES_REOS_SCRIPT_SHA256)
    _check(oct_data_rel in res["input_digests"])
    vc = res["verified_counts"]
    _check(vc["fixtures_total"] == 47)
    _check(vc["fixtures_passed"] == 47)
    _check(vc["positive_pass"] > 0 and vc["hostile_reject"] > 0)
    _check(vc["positive_pass"] + vc["hostile_reject"] == 47)
    _check(vc["octave_reos_fixtures_total"] == 10)
    _check(vc["octave_reos_fixtures_passed"] == 10)
    _check(vc["octave_reos_positive_pass"] == 5)
    _check(vc["octave_reos_hostile_reject"] == 5)

    # 2. Explicit python3 -B -O -c child probe verifying -O propagation to both subprocesses
    r04_out_file = tmp_path / "captured_r04_stdout.json"
    oct_out_file = tmp_path / "captured_oct_stdout.json"
    r04_out_file.write_text(r04_stdout, encoding="utf-8")
    oct_out_file.write_text(oct_stdout, encoding="utf-8")
    probe = (
        "import sys, subprocess\n"
        "from pathlib import Path\n"
        "from manual.engine.registry import SECTOR_MAP\n"
        "from manual.engine.sectors import tier1_adapters\n"
        "payloads = [Path(sys.argv[1]).read_text(encoding='utf-8'), Path(sys.argv[2]).read_text(encoding='utf-8')]\n"
        "seen = []\n"
        "def spy(argv, *a, **kw):\n"
        "    idx = len(seen)\n"
        "    seen.append((list(argv), dict(kw.get('env', {}))))\n"
        "    return subprocess.CompletedProcess(argv, 0, stdout=payloads[idx], stderr='')\n"
        "tier1_adapters.subprocess.run = spy\n"
        "res = tier1_adapters.run_tier1_sector(SECTOR_MAP['awareness'], Path('.'))\n"
        "if res['check_outcome'] != 'PASS' or len(seen) != 2 or sys.flags.optimize < 1:\n"
        "    raise SystemExit(9)\n"
        "for argv, env in seen:\n"
        "    if '-B' not in argv or argv.count('-O') != sys.flags.optimize or env.get('PYTHONDONTWRITEBYTECODE') != '1':\n"
        "        raise SystemExit(10)\n"
    )
    opt_proc = real_run(
        [sys.executable, "-B", "-O", "-c", probe, str(r04_out_file), str(oct_out_file)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    _check(opt_proc.returncode == 0, opt_proc.stderr)

    # 3. Normal vs -O byte-identical canonical report for --sector awareness (executed live)
    norm_rep = tmp_path / "awareness_norm.json"
    opt_rep = tmp_path / "awareness_opt.json"
    (rc_norm, _out_norm, err_norm), (rc_opt, _out_opt, err_opt) = _run_cli_pair(
        ["--sector", "awareness", "--report", str(norm_rep)],
        0,
        ["--sector", "awareness", "--report", str(opt_rep)],
        1,
    )
    _check(rc_norm == 0, err_norm)
    _check(rc_opt == 0, err_opt)
    _check(norm_rep.read_bytes() == opt_rep.read_bytes())
    parsed_aw = loads_zero_float(norm_rep.read_text(encoding="utf-8"))
    validate_report(parsed_aw)
    _check(parsed_aw["outcomes_summary"] == {"total_executed": 1, "PASS": 1, "FAIL": 0})
    aw_rep_counts = parsed_aw["sectors"][0]["verified_counts"]
    _check(aw_rep_counts["octave_reos_fixtures_total"] == 10)
    _check(aw_rep_counts["octave_reos_fixtures_passed"] == 10)
    _check(aw_rep_counts["octave_reos_positive_pass"] == 5)
    _check(aw_rep_counts["octave_reos_hostile_reject"] == 5)

    # 4. Missing awareness_octave_reos_cases.jsonl fails closed
    missing_repo = tmp_path / "missing_oct_data"
    _copy_files(missing_repo, spec.input_paths)
    (missing_repo / oct_data_rel).unlink()
    with pytest.raises(ValueError, match="required input path missing"):
        tier1_adapters.run_tier1_sector(spec, missing_repo)

    # 5. Mutated row verdict (exited with code 1) and truncated 9-row JSONL both fail closed (executed live)
    mut_verdict_repo = tmp_path / "mut_oct_verdict"
    trunc_repo = tmp_path / "trunc_oct_data"
    _copy_files(mut_verdict_repo, spec.input_paths)
    _copy_files(trunc_repo, spec.input_paths)
    orig_lines = [
        ln
        for ln in (mut_verdict_repo / oct_data_rel).read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    _check(len(orig_lines) == 10)

    bad_row = loads_zero_float(orig_lines[0])
    _check(isinstance(bad_row, dict) and bad_row["expected_verdict"] == "PASS")
    bad_row["expected_verdict"] = "REJECT"
    mutated_lines = [json.dumps(bad_row, separators=(",", ":")), *orig_lines[1:]]
    (mut_verdict_repo / oct_data_rel).write_text("\n".join(mutated_lines) + "\n", encoding="utf-8")
    (trunc_repo / oct_data_rel).write_text("\n".join(orig_lines[:9]) + "\n", encoding="utf-8")

    mut_rep_path = tmp_path / "mut_verdict_report.json"
    trunc_rep_path = tmp_path / "trunc_report.json"
    (rc_mut, _out_mut, err_mut), (rc_trunc, _out_trunc, err_trunc) = _run_cli_pair(
        ["--repo-root", str(mut_verdict_repo), "--sector", "awareness", "--report", str(mut_rep_path)],
        sys.flags.optimize,
        ["--repo-root", str(trunc_repo), "--sector", "awareness", "--report", str(trunc_rep_path)],
        sys.flags.optimize,
    )
    _check(rc_mut == 1, f"expected rc=1 for mutated verdict, got {rc_mut}: {err_mut}")
    _check(rc_trunc == 1, f"expected rc=1 for truncated JSONL, got {rc_trunc}: {err_trunc}")
    mut_rep = loads_zero_float(mut_rep_path.read_text(encoding="utf-8"))
    trunc_rep = loads_zero_float(trunc_rep_path.read_text(encoding="utf-8"))
    validate_report(mut_rep)
    validate_report(trunc_rep)
    _check(mut_rep["outcomes_summary"] == {"total_executed": 1, "PASS": 0, "FAIL": 1})
    _check(trunc_rep["outcomes_summary"] == {"total_executed": 1, "PASS": 0, "FAIL": 1})
    _check("exited with code 1" in mut_rep["sectors"][0]["error"], mut_rep["sectors"][0]["error"])
    _check(
        "expected 10 awareness octaves/REOS results" in trunc_rep["sectors"][0]["error"],
        trunc_rep["sectors"][0]["error"],
    )

    # 6. Pre-execution tampered aod_awareness_octaves_reos.py fails closed before subprocess #2
    tampered_script_repo = tmp_path / "tampered_oct_script"
    _copy_files(tampered_script_repo, spec.input_paths)
    oct_script_copy = tampered_script_repo / oct_script_rel
    oct_script_copy.write_text(
        oct_script_copy.read_text(encoding="utf-8") + "\n# tampered\n",
        encoding="utf-8",
    )
    tamper_calls: list[list[str]] = []

    def tamper_spy(argv, *args, **kwargs):
        tamper_calls.append(list(argv))
        return real_run(argv, *args, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr(tier1_adapters.subprocess, "run", tamper_spy)
        with pytest.raises(ValueError, match="frozen pinned digest"):
            tier1_adapters.run_tier1_sector(spec, tampered_script_repo)
    _check(len(tamper_calls) == 1, f"subprocess #2 should not have launched; calls={len(tamper_calls)}")

    # 7. Mid-flight mutation during subprocess #2 fails closed
    midflight_repo = tmp_path / "midflight_oct_mut"
    _copy_files(midflight_repo, spec.input_paths)
    mid_target = midflight_repo / oct_data_rel
    mid_call_count = 0

    def midflight_spy(argv, *args, **kwargs):
        nonlocal mid_call_count
        mid_call_count += 1
        if mid_call_count == 1:
            return subprocess.CompletedProcess(argv, 0, stdout=r04_stdout, stderr="")
        mid_target.write_text(mid_target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        return subprocess.CompletedProcess(argv, 0, stdout=oct_stdout, stderr="")

    with monkeypatch.context() as mp:
        mp.setattr(tier1_adapters.subprocess, "run", midflight_spy)
        with pytest.raises(ValueError, match="mutated bound read-only inputs"):
            tier1_adapters.run_tier1_sector(spec, midflight_repo)
    _check(mid_call_count == 2)

    # 8. Non-empty stderr, JSON float literal in stdout, and mismatched source_sha256 on subprocess #2 fail closed
    def _run_with_mock_oct(oct_out: str, oct_err: str, oct_rc: int = 0) -> None:
        call_idx = 0

        def mock_run(argv, *args, **kwargs):
            nonlocal call_idx
            call_idx += 1
            if call_idx == 1:
                return subprocess.CompletedProcess(argv, 0, stdout=r04_stdout, stderr="")
            return subprocess.CompletedProcess(argv, oct_rc, stdout=oct_out, stderr=oct_err)

        with monkeypatch.context() as mp:
            mp.setattr(tier1_adapters.subprocess, "run", mock_run)
            tier1_adapters.run_tier1_sector(spec, ROOT)

    with pytest.raises(ValueError, match="unexpected stderr"):
        _run_with_mock_oct(oct_stdout, "warning: unexpected diagnostic\n")

    float_stdout = (
        '{"source_sha256":"'
        + tier1_adapters._AWARENESS_OCTAVES_REOS_SCRIPT_SHA256
        + '","results":[{"fixture_id":"M2-OCT-001","verdict":"PASS","expected_matched":true,"leak":1.5}]}'
    )
    with pytest.raises(ValueError, match="JSON float"):
        _run_with_mock_oct(float_stdout, "")

    bad_sha_payload = loads_zero_float(oct_stdout)
    _check(isinstance(bad_sha_payload, dict))
    bad_sha_payload["source_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="frozen pinned digest"):
        _run_with_mock_oct(json.dumps(bad_sha_payload), "")

    # 9. Shared integer monotonic_ns() timeout budget and exhaustion before subprocess #2
    clock_ticks = iter((1_000_000_000_000, 1_030_500_000_000))
    budget_timeouts: list[object] = []

    def budget_run(argv, *args, **kwargs):
        budget_timeouts.append(kwargs.get("timeout"))
        if len(budget_timeouts) == 1:
            return subprocess.CompletedProcess(argv, 0, stdout=r04_stdout, stderr="")
        return subprocess.CompletedProcess(argv, 0, stdout=oct_stdout, stderr="")

    with monkeypatch.context() as mp:
        mp.setattr(tier1_adapters.time, "monotonic_ns", lambda: next(clock_ticks))
        mp.setattr(tier1_adapters.subprocess, "run", budget_run)
        res_budget = tier1_adapters.run_tier1_sector(spec, ROOT, timeout_seconds=100)
    _check(res_budget["check_outcome"] == "PASS")
    _check(len(budget_timeouts) == 2)
    _check(budget_timeouts[0] == 100)
    _check(type(budget_timeouts[1]) is int and budget_timeouts[1] == 70, f"got {budget_timeouts[1]!r}")

    exhausted_ticks = iter((2_000_000_000_000, 2_100_000_000_000))
    exhausted_calls: list[list[str]] = []

    def exhausted_run(argv, *args, **kwargs):
        exhausted_calls.append(list(argv))
        return subprocess.CompletedProcess(argv, 0, stdout=r04_stdout, stderr="")

    with monkeypatch.context() as mp:
        mp.setattr(tier1_adapters.time, "monotonic_ns", lambda: next(exhausted_ticks))
        mp.setattr(tier1_adapters.subprocess, "run", exhausted_run)
        with pytest.raises(subprocess.TimeoutExpired):
            tier1_adapters.run_tier1_sector(spec, ROOT, timeout_seconds=100)
    _check(
        len(exhausted_calls) == 1,
        f"subprocess #2 must not spawn when budget exhausted; calls={len(exhausted_calls)}",
    )


def test_g2_temporal_anchor_validator_and_negative_controls(monkeypatch):
    spec = SECTOR_MAP["temporal_anchor"]
    valid_stdout = (
        json.dumps(
            {
                "full_archive_audit": "separate explicit operation",
                "generated_outputs": 6,
                "original_controls": {"A": "-5/29", "B": "-49/151"},
                "scientific_source_members_verified": True,
                "source_unchanged": True,
                "status": "PASS_ANCHOR_REPLAY",
            },
            sort_keys=True,
        )
        + "\n"
    )
    monkeypatch.setattr(
        tier1_adapters.subprocess,
        "run",
        lambda argv, *a, **kw: subprocess.CompletedProcess(argv, 0, stdout=valid_stdout, stderr=""),
    )
    res = tier1_adapters.run_tier1_sector(spec, ROOT)
    _check(res["check_outcome"] == "PASS")
    _check(res["capability"] == "declared_fixture_replay")
    _check(res["scientific_status"] == "AUTHENTICATED_EXACT")
    _check(len(res["input_digests"]) == 39)
    _check(
        res["verified_counts"]
        == {
            "generated_outputs": 6,
            "anchor_cases": 4,
            "nested_replay_checks": 33,
            "scientific_source_members": 30,
        }
    )

    bad_controls = (
        json.dumps(
            {
                "full_archive_audit": "separate explicit operation",
                "generated_outputs": 6,
                "original_controls": {"A": "0", "B": "0"},
                "scientific_source_members_verified": True,
                "source_unchanged": True,
                "status": "PASS_ANCHOR_REPLAY",
            },
            sort_keys=True,
        )
        + "\n"
    )
    monkeypatch.setattr(
        tier1_adapters.subprocess,
        "run",
        lambda argv, *a, **kw: subprocess.CompletedProcess(argv, 0, stdout=bad_controls, stderr=""),
    )
    with pytest.raises(ValueError, match="unexpected original_controls"):
        tier1_adapters.run_tier1_sector(spec, ROOT)


def test_g2_temporal_anchor_cross_zlib_decompressed_verifier(monkeypatch, tmp_path: Path):
    import gzip

    # Build a fast, deterministic stub repo matching aod_temporal_anchor.py's contract
    stub_root = tmp_path / "stub_repo"
    scripts_dir = stub_root / "manual/scripts"
    data_dir = stub_root / "manual/data/temporal_anchor"
    cases_dir = data_dir / "cases"
    source_dir = data_dir / "source"
    scripts_dir.mkdir(parents=True)
    cases_dir.mkdir(parents=True)
    source_dir.mkdir(parents=True)

    for helper_name in ("aod_native_closure_wave.py", "aod_mapping_error.py", "aod_temporal_observation.py"):
        (scripts_dir / helper_name).write_text("VALUE = 1\n", encoding="utf-8")

    (source_dir / "member.txt").write_text("source_member\n", encoding="utf-8")
    (data_dir / "source_members.json").write_text(
        json.dumps({"members": {"member.txt": {"bytes": 14}}}) + "\n",
        encoding="utf-8",
    )

    inputs_bytes = b'{"schema":"aod.m3.anchor-input.v1"}\n'
    report_bytes = b'{"schema":"aod.m3.anchor-report.v1"}\n'
    case_payload = b'{"case":"baseline","seq":[' + b",".join(str(i).encode() for i in range(500)) + b"]}\n"

    # Persist with compresslevel=1 while stub products() emits compresslevel=9 (different raw DEFLATE bytes!)
    gz_lvl1 = gzip.compress(case_payload, compresslevel=1, mtime=0)
    gz_lvl9 = gzip.compress(case_payload, compresslevel=9, mtime=0)
    _check(gz_lvl1 != gz_lvl9, "test requires distinct gzip bitstreams for same decompressed payload")
    _check(gzip.decompress(gz_lvl1) == gzip.decompress(gz_lvl9) == case_payload)

    (data_dir / "inputs.json").write_bytes(inputs_bytes)
    (data_dir / "report.json").write_bytes(report_bytes)
    (cases_dir / "baseline.json.gz").write_bytes(gz_lvl1)

    stub_script = (
        "import gzip, hashlib, os, sys\n"
        "from pathlib import Path\n"
        "import aod_native_closure_wave as n\n"
        "import aod_mapping_error as m\n"
        "import aod_temporal_observation as t\n"
        "DATA = Path('manual/data/temporal_anchor')\n"
        "def require(cond, msg):\n"
        "    if not cond:\n"
        "        raise ValueError(msg)\n"
        "def sha(p):\n"
        "    return hashlib.sha256(Path(p).read_bytes()).hexdigest()\n"
        "def products(root):\n"
        "    if os.environ.get('STUB_REQUIRE_OPT') == '1' and sys.flags.optimize < 1:\n"
        "        raise ValueError('optimize flag was not propagated')\n"
        "    if os.environ.get('STUB_MUTATE_BOUND') == '1':\n"
        "        p = Path(root) / DATA / 'source/member.txt'\n"
        "        p.write_text('mutated\\n', encoding='utf-8')\n"
        f"    payload = {case_payload!r}\n"
        "    return {\n"
        f"        'inputs.json': {inputs_bytes!r},\n"
        f"        'report.json': {report_bytes!r},\n"
        "        'cases/baseline.json.gz': gzip.compress(payload, compresslevel=9, mtime=0),\n"
        "    }\n"
    )
    (scripts_dir / "aod_temporal_anchor.py").write_text(stub_script, encoding="utf-8")

    def _run_cross_zlib(*, opt: int, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **(extra_env or {})}
        return subprocess.run(
            [
                sys.executable,
                "-B",
                *(["-O"] * opt),
                "-c",
                tier1_adapters._CROSS_ZLIB_ANCHOR_VERIFY_CODE,
                str(stub_root),
            ],
            cwd=stub_root,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )

    # (a) Identical decompressed JSON with compresslevel=1 vs 9 PASSES in normal and -O (proving -O propagation)
    p_norm = _run_cross_zlib(opt=0)
    _check(p_norm.returncode == 0 and p_norm.stderr == "", f"rc={p_norm.returncode} stderr={p_norm.stderr}")
    p_opt = _run_cross_zlib(opt=1, extra_env={"STUB_REQUIRE_OPT": "1"})
    _check(p_opt.returncode == 0 and p_opt.stderr == "", f"rc={p_opt.returncode} stderr={p_opt.stderr}")
    _check(p_norm.stdout == p_opt.stdout)
    parsed = loads_zero_float(p_norm.stdout)
    _check(isinstance(parsed, dict) and parsed["status"] == "PASS_ANCHOR_REPLAY")
    _check(parsed["generated_outputs"] == 3)
    _check(parsed["original_controls"] == {"A": "-5/29", "B": "-49/151"})

    # Also verify run_tier1_sector dispatches cross-zlib child argv when _host_zlib_roundtrips_anchor_gz is False
    seen_argv: list[list[str]] = []
    valid_stdout = (
        json.dumps(
            {
                "full_archive_audit": "separate explicit operation",
                "generated_outputs": 6,
                "original_controls": {"A": "-5/29", "B": "-49/151"},
                "scientific_source_members_verified": True,
                "source_unchanged": True,
                "status": "PASS_ANCHOR_REPLAY",
            },
            sort_keys=True,
        )
        + "\n"
    )
    with monkeypatch.context() as mp:
        mp.setattr(tier1_adapters, "_host_zlib_roundtrips_anchor_gz", lambda _r: False)
        mp.setattr(
            tier1_adapters.subprocess,
            "run",
            lambda argv, *a, **kw: (
                seen_argv.append(list(argv)),
                subprocess.CompletedProcess(argv, 0, stdout=valid_stdout, stderr=""),
            )[1],
        )
        dispatched = tier1_adapters.run_tier1_sector(SECTOR_MAP["temporal_anchor"], ROOT)
    _check(dispatched["check_outcome"] == "PASS")
    _check(len(seen_argv) == 1 and "-c" in seen_argv[0] and seen_argv[0].count("-O") == sys.flags.optimize)
    _check(tier1_adapters._CROSS_ZLIB_ANCHOR_VERIFY_CODE in seen_argv[0])

    # (b) 1-byte difference inside decompressed cases/baseline.json.gz FAILS CLOSED
    bad_payload = case_payload[:-2] + b"9\n"
    (cases_dir / "baseline.json.gz").write_bytes(gzip.compress(bad_payload, compresslevel=1, mtime=0))
    p_bad_gz = _run_cross_zlib(opt=sys.flags.optimize)
    _check(p_bad_gz.returncode != 0)
    _check("persisted anchor decompressed payload differs" in p_bad_gz.stderr, p_bad_gz.stderr)
    (cases_dir / "baseline.json.gz").write_bytes(gz_lvl1)

    # (c) 1-byte difference in uncompressed report.json FAILS CLOSED
    (data_dir / "report.json").write_bytes(report_bytes[:-1] + b" \n")
    p_bad_rep = _run_cross_zlib(opt=sys.flags.optimize)
    _check(p_bad_rep.returncode != 0)
    _check("persisted anchor artifact differs" in p_bad_rep.stderr, p_bad_rep.stderr)
    (data_dir / "report.json").write_bytes(report_bytes)

    # (d) Bound-file mutation during replay FAILS CLOSED
    p_mut = _run_cross_zlib(opt=sys.flags.optimize, extra_env={"STUB_MUTATE_BOUND": "1"})
    _check(p_mut.returncode != 0)
    _check("anchor replay changed bound source or data" in p_mut.stderr, p_mut.stderr)


def test_g2_importing_engine_never_imports_group_b_or_manual_scripts():
    code = (
        "import sys, manual.engine\n"
        "import manual.engine.cli\n"
        "import manual.engine.sectors.tier1_adapters\n"
        "import manual.engine.sectors.tier2_exact\n"
        "import manual.engine.sectors.tier3_quarantine\n"
        "bad = [m for m in sys.modules if m.startswith(('manual.scripts', 'matplotlib', 'pandas', 'numpy', 'scipy', 'sympy', 'aod_' + 'dec'))]\n"
        "group_b = {'aod_3d_coordinate_phase_delta3', 'aod_brownian_3d_phase_delta3', 'aod_run_tumble_3d_trace',\n"
        "           'generate_cycle_shedding_fixture', 'generate_higgs_trace_figures', 'generate_k4_input_gate_figure',\n"
        "           'score_sparc_field_dynamics'}\n"
        "bad.extend(m for m in sys.modules if m in group_b)\n"
        "if bad: raise SystemExit('FORBIDDEN_LOADED:' + ','.join(sorted(bad)))\n"
    )
    proc = subprocess.run([sys.executable, "-B", *_opt_flags(), "-c", code], cwd=ROOT, capture_output=True, text=True)
    _check(proc.returncode == 0, proc.stderr)


# ---------------------------------------------------------------------------
# Gate G3 — Exactness, Typed Public Boundaries, -O Enforcement & Golden Vectors
# ---------------------------------------------------------------------------


def test_g3_zero_float_policy_audit_passes_on_live_engine_and_zero_bare_asserts_in_tests():
    audit = audit_source_tree(ROOT / "manual/engine")
    _check(audit["status"] == "PASS", audit)
    _check(audit["violation_count"] == 0)
    _check(audit["json_files_under_engine"] == 0)
    _check(audit["audited_python_files"] >= 12)
    _check(audit["audited_jsonl_files"] == 2)

    # Confirm this test module itself has zero bare assert statements so -O never strips checks.
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"), filename=__file__)
    bare_asserts = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    _check(not bare_asserts, f"bare assert lines found in test_s2_reference_engine.py: {bare_asserts}")


def test_g3_typed_public_validators_reject_invalid_inputs_normal_and_O():
    with pytest.raises(ValueError, match="boom"):
        require(False, "boom")

    _check(require_exact_int(0) == 0)
    _check(require_exact_int(-42) == -42)
    for bad_int in (True, False, 0.1, 1.0, 1j, "1", None):
        with pytest.raises(TypeError):
            require_exact_int(bad_int)

    _check(parse_exact_int("0") == 0)
    _check(parse_exact_int("-123") == -123)
    _check(parse_exact_int("+1", allow_leading_plus=True) == 1)
    for bad_type in (True, False, 0.1, 1j, None):
        with pytest.raises(TypeError):
            parse_exact_int(bad_type)
    for bad_str in ("", " 1", "1 ", "+1", "01", "-0", "1.0", "NaN"):
        with pytest.raises(ValueError):
            parse_exact_int(bad_str)

    _check(parse_printed_rational("0.45") == Fraction(9, 20))
    _check(parse_printed_rational("-14/15") == Fraction(-14, 15))
    _check(parse_printed_rational("3.5e-2", allow_exponent=True) == Fraction(7, 200))
    for bad_type in (0.1, 1.0, 1j, True, False, 5, Fraction(1, 2), None):
        with pytest.raises(TypeError):
            parse_printed_rational(bad_type)
    for bad_tok in ("", "NaN", "nan", "Inf", "-inf", "Infinity", "1/0", " 1/2", "1/2 ", "1.2.3", "1e-3"):
        with pytest.raises(ValueError):
            parse_printed_rational(bad_tok)

    _check(canonical_rational_pair(0) == ("0", "1"))
    _check(canonical_rational_pair(Fraction(-4, 6)) == ("-2", "3"))
    _check(canonical_rational_str(Fraction(4, 2)) == "2")
    _check(canonical_rational_str(Fraction(-3, 6)) == "-1/2")
    for bad_q in (True, 0.5, 1j, "1/2"):
        with pytest.raises(TypeError):
            canonical_rational_pair(bad_q)

    _check(parse_canonical_rational_pair(["-2", "3"]) == Fraction(-2, 3))
    with pytest.raises(ValueError):
        parse_canonical_rational_pair(["2", "4"])
    with pytest.raises(ValueError):
        parse_canonical_rational_pair(["1", "0"])

    # Exact half-to-even rounding (pure integer arithmetic)
    _check(round_rational_half_even(Fraction(5, 2), 0) == Fraction(2))
    _check(round_rational_half_even(Fraction(7, 2), 0) == Fraction(4))
    _check(round_rational_half_even(Fraction(-14, 15), 6) == Fraction(-933333, 1000000))
    _check(format_rational_fixed(Fraction(-14, 15), 6) == "-0.933333")
    _check(format_rational_fixed(Fraction(57, 100), 3) == "0.570")
    _check(exact_isclose(Fraction(1, 1), Fraction(1, 1) + Fraction(1, 10**13), Fraction(1, 10**12)))
    _check(not exact_isclose(Fraction(1, 1), Fraction(1, 1) + Fraction(1, 10**6), Fraction(1, 10**12)))


def test_g3_explicit_python_minus_O_subprocess_enforces_validators_and_g5_controls():
    probe = (
        "import sys\n"
        "from fractions import Fraction\n"
        "from manual.engine import (\n"
        "    canonical_rational_pair, exact_isclose, loads_zero_float,\n"
        "    parse_canonical_rational_pair, parse_exact_int, parse_printed_rational,\n"
        "    require, require_exact_int, require_no_floats, round_rational_half_even,\n"
        "    validate_report,\n"
        ")\n"
        "from manual.engine.sectors import tier3_quarantine\n"
        "if sys.flags.optimize < 1:\n"
        "    raise SystemExit('NOT_OPTIMIZED')\n"
        "def must_raise(exc_type, fn, *a, **kw):\n"
        "    try:\n"
        "        fn(*a, **kw)\n"
        "    except exc_type:\n"
        "        return\n"
        "    raise SystemExit(f'MISSED_{exc_type.__name__}:{fn.__name__}')\n"
        "must_raise(ValueError, require, False, 'fail')\n"
        "must_raise(TypeError, require_exact_int, True)\n"
        "must_raise(TypeError, require_exact_int, 0.1)\n"
        "must_raise(TypeError, parse_exact_int, False)\n"
        "must_raise(ValueError, parse_exact_int, '-0')\n"
        "must_raise(TypeError, parse_printed_rational, 0.1)\n"
        "must_raise(ValueError, parse_printed_rational, 'NaN')\n"
        "must_raise(ValueError, parse_printed_rational, '1/0')\n"
        "must_raise(TypeError, canonical_rational_pair, 0.5)\n"
        "must_raise(ValueError, parse_canonical_rational_pair, ['2', '4'])\n"
        "must_raise(ValueError, round_rational_half_even, Fraction(1, 2), -1)\n"
        "must_raise(ValueError, exact_isclose, Fraction(1), Fraction(1), Fraction(-1, 10))\n"
        "must_raise(TypeError, require_no_floats, {'a': [0.25]})\n"
        "must_raise(ValueError, loads_zero_float, '{\"x\": 0.1}')\n"
        "must_raise(ValueError, tier3_quarantine.verify_tau_non_conflation, Fraction(9, 20), [Fraction(9, 20)] * 3)\n"
        "must_raise(ValueError, validate_report, {'bad': True})\n"
    )
    proc = subprocess.run([sys.executable, "-B", "-O", "-c", probe], cwd=ROOT, capture_output=True, text=True)
    _check(proc.returncode == 0, f"stderr={proc.stderr} stdout={proc.stdout}")


def test_g3_golden_vectors_all_30_pass_and_schema_valid_with_or_without_vectors():
    vec_summary = verify_all_vectors(ROOT)
    _check(vec_summary["status"] == "PASS", vec_summary)
    _check(vec_summary["rational_core_count"] == 52)
    _check(vec_summary["symbolic_and_display_count"] == 8)
    _check(vec_summary["total_vectors"] == 60)
    _check(vec_summary["passed_vectors"] == 60)
    _check(vec_summary["failed_vectors"] == 0)

    sec = tier2_exact.run_tier2_sector(SECTOR_MAP["dec_ledger"], ROOT)
    # Report schema passes BOTH without and with vectors_verification
    rep_without = build_report(
        [sec],
        data_coverage_audit={"status": "NOT_REQUESTED"},
        zero_float_policy_audit={"status": "NOT_REQUESTED"},
        vectors_verification=None,
    )
    validate_report(rep_without)
    _check("vectors_verification" not in rep_without)

    rep_with = build_report(
        [sec],
        data_coverage_audit={"status": "NOT_REQUESTED"},
        zero_float_policy_audit={"status": "NOT_REQUESTED"},
        vectors_verification=vec_summary,
    )
    validate_report(rep_with)
    _check(rep_with["vectors_verification"]["passed_vectors"] == 60)

    # Non-circularity, 0-based RC-016 binding, hardened vector checks, and oracle mismatch controls
    rc_lines = (ROOT / "manual/engine/vectors/rational_core.jsonl").read_text(encoding="utf-8").splitlines()
    rc_by_id = {loads_zero_float(line)["case_id"]: loads_zero_float(line) for line in rc_lines if line.strip()}
    _check(rc_by_id["RC-015"]["source_binding"].endswith("#row0"))
    _check(rc_by_id["RC-016"]["source_binding"].endswith("#row78_NGC3198"))

    # Hardened dec_normalize_one_node rejects duplicate/non-binary Q4 neighbors
    bad_rc1 = deepcopy(rc_by_id["RC-001"])
    bad_rc1["inputs"]["rows"][1]["neighbor"] = [1, 0, 0, 0]
    with pytest.raises(ValueError, match="4 distinct Q4 neighbors"):
        verify_single_vector(bad_rc1)

    bad_rc1_neg = deepcopy(rc_by_id["RC-001"])
    bad_rc1_neg["inputs"]["rows"][0]["neighbor"] = [2, -1, 0, 0]
    with pytest.raises(ValueError, match="Q4 basis vector"):
        verify_single_vector(bad_rc1_neg)

    # Hardened temporal_metrology_signed_advance rejects phase >= 1
    bad_rc18 = deepcopy(rc_by_id["RC-018"])
    bad_rc18["inputs"]["compared"]["phase_start"] = ["5", "4"]
    with pytest.raises(ValueError, match="phase out of"):
        verify_single_vector(bad_rc18)

    rc24 = rc_by_id["RC-024"]
    bad_basis = deepcopy(rc24)
    bad_basis["oracle_basis"] = "candidate_snapshot"
    with pytest.raises(ValueError, match="candidate_snapshot"):
        validate_vector_record(bad_basis)

    bad_val = deepcopy(rc24)
    bad_val["expected_outcome"]["exact_value"]["mean_shift"] = ["2", "999999"]
    with pytest.raises(ValueError, match="mismatch"):
        verify_single_vector(bad_val)


# ---------------------------------------------------------------------------
# Gate G4 — Reproducibility & Portability (Normal vs -O, Two Paths)
# ---------------------------------------------------------------------------


def test_g4_canonical_report_byte_identical_normal_vs_O_and_two_paths(tmp_path: Path):
    norm_out = tmp_path / "norm.json"
    opt_out = tmp_path / "opt.json"
    base_args = [
        "--check-zero-float",
        "--verify-vectors",
        "--sector",
        "temporal_observation",
        "--sector",
        "dec_ledger",
        "--sector",
        "higgs_trace",
        "--sector",
        "phase_delta3_3d",
        "--sector",
        "cycle_shedding",
        "--sector",
        "lensing_tallies",
        "--sector",
        "sparc_five_galaxy",
        "--sector",
        "provenance_quarantine",
    ]
    p_norm = _run_cli([*base_args, "--report", str(norm_out)], optimize=0)
    p_opt = _run_cli([*base_args, "--report", str(opt_out)], optimize=1)
    _check(p_norm.returncode == 0, p_norm.stderr)
    _check(p_opt.returncode == 0, p_opt.stderr)
    norm_bytes = norm_out.read_bytes()
    opt_bytes = opt_out.read_bytes()
    _check(norm_bytes == opt_bytes)

    # Execute from a second completely different directory path (non-Git copy)
    alt_root = tmp_path / "alt_checkout_location"
    alt_needed = set()
    for sid in (
        "temporal_observation",
        "dec_ledger",
        "higgs_trace",
        "phase_delta3_3d",
        "cycle_shedding",
        "lensing_tallies",
        "sparc_five_galaxy",
        "provenance_quarantine",
    ):
        alt_needed.update(SECTOR_MAP[sid].input_paths)
    alt_needed.add("contracts/scientific/CANONICAL_BINDINGS.json")
    alt_needed.add("contracts/scientific/MAP_CONTRACT.json")
    alt_needed.add("contracts/scientific/ERROR_BUDGET.json")
    alt_needed.add("manual/__init__.py")
    for vec_rel in (
        "manual/engine/vectors/rational_core.jsonl",
        "manual/engine/vectors/symbolic_and_display.jsonl",
    ):
        for line in (ROOT / vec_rel).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            vec_rec = loads_zero_float(line)
            for comp in str(vec_rec["source_binding"]).split(";"):
                bound_rel = comp.partition("#")[0]
                if not bound_rel.startswith("manual/engine/"):
                    alt_needed.add(bound_rel)
    _copy_files(alt_root, sorted(alt_needed))
    shutil.copytree(ROOT / "manual/engine", alt_root / "manual/engine")

    alt_out = tmp_path / "alt_norm.json"
    p_alt = _run_cli([*base_args, "--report", str(alt_out)], cwd=alt_root, optimize=0)
    _check(p_alt.returncode == 0, p_alt.stderr)
    _check(alt_out.read_bytes() == norm_bytes)

    # Negative controls on schema portability, PASS rollup consistency, & non-conflation
    rep = loads_zero_float(norm_bytes.decode("utf-8"))
    _check(isinstance(rep, dict))

    for bad_path, match_text in (
        ("/home/user/repo/file.json", "absolute Unix path"),
        ("/workspace/aod/file.json", "absolute Unix path"),
        ("failed at /github/workspace/file.py", "absolute Unix path"),
        ("C:\\Users\\aod\\file.json", "absolute Windows path"),
        ("C:/Users/aod/file.json", "absolute Windows path"),
    ):
        leaked = deepcopy(rep)
        leaked["sectors"][0]["exact_residuals_summary"]["leaked"] = bad_path
        with pytest.raises(ValueError, match=match_text):
            validate_report(leaked)

    leaked_tuple = deepcopy(rep)
    leaked_tuple["sectors"][0]["exact_residuals_summary"]["leaked_t"] = ("/app/secret/file",)
    with pytest.raises(ValueError, match="absolute Unix path"):
        validate_report(leaked_tuple)

    leaked_ts = deepcopy(rep)
    leaked_ts["sectors"][0]["exact_residuals_summary"]["when"] = "2026-11-23T12:00:00Z"
    with pytest.raises(ValueError, match="timestamp"):
        validate_report(leaked_ts)

    leaked_key = deepcopy(rep)
    leaked_key["sectors"][0]["exact_residuals_summary"]["duration_s"] = 1
    with pytest.raises(ValueError, match="volatile report key"):
        validate_report(leaked_key)

    bad_zf_pass = deepcopy(rep)
    bad_zf_pass["zero_float_policy_audit"]["violation_count"] = 1
    with pytest.raises(ValueError, match="violation_count == 0"):
        validate_report(bad_zf_pass)

    bad_vec_pass = deepcopy(rep)
    bad_vec_pass["vectors_verification"]["failed_vectors"] = 1
    bad_vec_pass["vectors_verification"]["passed_vectors"] = 59
    with pytest.raises(ValueError, match="failed_vectors == 0"):
        validate_report(bad_vec_pass)

    bad_vec_empty = deepcopy(rep)
    bad_vec_empty["vectors_verification"].update(
        {
            "rational_core_count": 0,
            "symbolic_and_display_count": 0,
            "total_vectors": 0,
            "passed_vectors": 0,
            "failed_vectors": 0,
        }
    )
    with pytest.raises(ValueError, match="total_vectors > 0"):
        validate_report(bad_vec_empty)

    conflated = deepcopy(rep)
    for sec in conflated["sectors"]:
        if sec["sector_id"] == "provenance_quarantine":
            sec["scientific_status"] = "AUTHENTICATED_EXACT"
    with pytest.raises(ValueError, match="UNRESOLVED_PROVENANCE_QUARANTINED"):
        validate_report(conflated)


# ---------------------------------------------------------------------------
# Gate G5 — Negative Controls & Failure Behavior
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("filename", "snippet", "expected_rule"),
    [
        ("bad_float_lit.py", "X = 1.5\n", "float_or_complex_literal"),
        ("bad_complex_lit.py", "X = 1j\n", "float_or_complex_literal"),
        ("bad_float_call.py", "def f(x):\n    return float(x)\n", "forbidden_call"),
        ("bad_complex_call.py", "def f(x):\n    return complex(x, 0)\n", "forbidden_call"),
        ("bad_float_alias.py", "f = float\nX = f('1')\n", "forbidden_reference"),
        ("bad_map_float.py", "def f(xs):\n    return list(map(float, xs))\n", "forbidden_reference"),
        ("bad_dunder_import.py", "m = __import__('math')\n", "forbidden_call"),
        ("bad_compile.py", "c = compile('1', '<x>', 'eval')\n", "forbidden_call"),
        ("bad_dunder_builtins.py", "b = __builtins__\n", "forbidden_reference"),
        ("bad_importlib.py", "import importlib\n", "forbidden_import"),
        ("bad_builtins_import.py", "import builtins\n", "forbidden_import"),
        ("bad_numpy.py", "import numpy as np\n", "forbidden_import"),
        ("bad_math.py", "import math\n", "forbidden_import"),
        ("bad_decimal.py", "from decimal import Decimal\n", "forbidden_import"),
        ("bad_scripts.py", "import manual.scripts.aod_awareness\n", "forbidden_import"),
        ("bad_rel_scripts_1.py", "from .. import scripts\n", "forbidden_import"),
        ("bad_rel_scripts_2.py", "from ..scripts import aod_awareness\n", "forbidden_import"),
        ("bad_sympy.py", "import sympy\n", "forbidden_sympy_import"),
        ("bad_int_div.py", "X = 1 / 2\n", "integer_true_division"),
        ("bad_neg_pow.py", "X = 2 ** -1\n", "negative_integer_exponent"),
        ("bad_aug_div.py", "def f(x):\n    x /= 2\n    return x\n", "integer_true_division"),
        ("bad_aug_pow.py", "def f(x):\n    x **= -1\n    return x\n", "negative_integer_exponent"),
        ("bad_assert.py", "def f(x):\n    assert x > 0\n", "bare_assert"),
        ("bad_exp_mod.py", "import " + "aod_" + "dec\n", "forbidden_import"),
        ("bad_exp_tok.py", "# legacy " + "aod-" + "dec note\n", "forbidden_experimental_token"),
    ],
)
def test_g5_ast_policy_rejects_injected_violations(tmp_path: Path, filename: str, snippet: str, expected_rule: str):
    eng_copy = tmp_path / "engine"
    shutil.copytree(ROOT / "manual/engine", eng_copy, ignore=shutil.ignore_patterns("__pycache__"))
    (eng_copy / filename).write_text(snippet, encoding="utf-8")
    audit = audit_source_tree(eng_copy)
    _check(audit["status"] == "FAIL", f"{filename} unexpectedly passed: {audit}")
    rules = {v["rule"] for v in audit["violations"]}
    _check(expected_rule in rules, f"expected {expected_rule} in {rules} for {filename}")


def test_g5_ast_policy_rejects_json_under_engine_and_tokens_in_readme_and_jsonl(tmp_path: Path):
    eng_copy = tmp_path / "engine"
    shutil.copytree(ROOT / "manual/engine", eng_copy, ignore=shutil.ignore_patterns("__pycache__"))
    (eng_copy / "illegal_schema.json").write_text("{}\n", encoding="utf-8")
    readme = eng_copy / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\n" + "aod_" + "dec\n", encoding="utf-8")
    bad_jl = eng_copy / "vectors" / "bad_injected.jsonl"
    bad_jl.write_text('{"note": "' + "aod-" + 'dec", "val": 0.5}\n', encoding="utf-8")
    audit = audit_source_tree(eng_copy)
    _check(audit["status"] == "FAIL")
    rules = {v["rule"] for v in audit["violations"]}
    _check("forbidden_json_under_manual" in rules)
    _check("forbidden_experimental_token" in rules)
    _check("forbidden_json_float" in rules)
    jl_violations = [v for v in audit["violations"] if v["file"] == "vectors/bad_injected.jsonl"]
    _check({v["rule"] for v in jl_violations} == {"forbidden_experimental_token", "forbidden_json_float"})


def test_g5_runtime_payload_guard_rejects_float_and_nonfinite():
    with pytest.raises(TypeError, match="forbidden float"):
        require_no_floats({"nested": [1, {"bad": 0.25}]})
    with pytest.raises(TypeError, match="forbidden complex"):
        require_no_floats({"nested": 1j})
    with pytest.raises(ValueError, match="JSON float"):
        loads_zero_float('{"val": 0.1}')
    with pytest.raises(ValueError, match="JSON float"):
        loads_zero_float('{"val": NaN}')


def test_g5_tier1_nonzero_stderr_empty_timeout_mutation_and_missing_file_fail_closed(
    monkeypatch, tmp_path: Path
):
    spec = SECTOR_MAP["native_closure_wave"]

    # Nonzero return code
    monkeypatch.setattr(
        tier1_adapters.subprocess,
        "run",
        lambda *a, **kw: subprocess.CompletedProcess(a[0], 1, stdout="", stderr=""),
    )
    with pytest.raises(ValueError, match="exited with code 1"):
        tier1_adapters.run_tier1_sector(spec, ROOT)

    # Non-empty stderr
    monkeypatch.setattr(
        tier1_adapters.subprocess,
        "run",
        lambda *a, **kw: subprocess.CompletedProcess(a[0], 0, stdout="{}", stderr="warning"),
    )
    with pytest.raises(ValueError, match="unexpected stderr"):
        tier1_adapters.run_tier1_sector(spec, ROOT)

    # Vacuous empty result set
    monkeypatch.setattr(
        tier1_adapters.subprocess,
        "run",
        lambda *a, **kw: subprocess.CompletedProcess(
            a[0], 0, stdout='{"results": [], "passed": 0, "total": 0}', stderr=""
        ),
    )
    with pytest.raises(ValueError, match="expected 83/83"):
        tier1_adapters.run_tier1_sector(spec, ROOT)

    # TimeoutExpired produces clean sanitized FAIL canonical report (exit 1, valid schema, no leaked paths)
    def raise_timeout(argv, *a, **kw):
        raise subprocess.TimeoutExpired(cmd=argv, timeout=1)

    monkeypatch.setattr(tier1_adapters.subprocess, "run", raise_timeout)
    timeout_report = tmp_path / "timeout_report.json"
    rc_to = engine_main(["--sector", "native_closure_wave", "--report", str(timeout_report)])
    _check(rc_to == 1)
    to_raw = timeout_report.read_text(encoding="utf-8")
    to_rep = loads_zero_float(to_raw)
    validate_report(to_rep)
    _check(to_rep["outcomes_summary"] == {"total_executed": 1, "PASS": 0, "FAIL": 1})
    _check(str(ROOT) not in to_raw)
    _check(sys.executable not in to_raw)

    # Bound read-only input mutation during Tier-1 subprocess execution fails closed
    mut_repo = tmp_path / "mut_repo"
    to_spec = SECTOR_MAP["temporal_observation"]
    _copy_files(mut_repo, to_spec.input_paths)
    mut_target = mut_repo / "manual/data/temporal_observation/temporal.json"

    def mutating_run(argv, *a, **kw):
        mut_target.write_text(mut_target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        out_json = json.dumps(
            {
                "status": "reconstructed",
                "output": str(mut_target.resolve()),
                "atomic_prediction": "incomplete",
            }
        )
        return subprocess.CompletedProcess(argv, 0, stdout=out_json, stderr="")

    monkeypatch.setattr(tier1_adapters.subprocess, "run", mutating_run)
    with pytest.raises(ValueError, match="mutated bound read-only inputs"):
        tier1_adapters.run_tier1_sector(to_spec, mut_repo)

    # Missing input file fails closed through CLI (exit 1)
    bad_repo = tmp_path / "missing_repo"
    _copy_files(bad_repo, ["contracts/scientific/CANONICAL_BINDINGS.json"])
    report_out = tmp_path / "fail_report.json"
    rc = engine_main(["--repo-root", str(bad_repo), "--sector", "dec_ledger", "--report", str(report_out)])
    _check(rc == 1)
    rep = loads_zero_float(report_out.read_text(encoding="utf-8"))
    validate_report(rep)
    _check(rep["outcomes_summary"] == {"total_executed": 1, "PASS": 0, "FAIL": 1})


def test_g5_tier1_failure_and_stderr_observability_with_report_flag(
    monkeypatch, capsys, tmp_path: Path
):
    # 1. Non-zero Tier-1 subprocess exit includes sanitized stderr tail in report AND emits FAIL line to stderr
    monkeypatch.setattr(
        tier1_adapters.subprocess,
        "run",
        lambda argv, *a, **kw: subprocess.CompletedProcess(
            argv,
            2,
            stdout="",
            stderr="Traceback (most recent call last):\nValueError: /home/secret/work/script.py failed with sentinel_err\n",
        ),
    )
    out_rc = tmp_path / "obs_rc_fail.json"
    rc1 = engine_main(["--sector", "native_closure_wave", "--report", str(out_rc)])
    captured1 = capsys.readouterr()
    _check(rc1 == 1)
    raw1 = out_rc.read_text(encoding="utf-8")
    rep1 = loads_zero_float(raw1)
    validate_report(rep1)
    _check(rep1["outcomes_summary"] == {"total_executed": 1, "PASS": 0, "FAIL": 1})
    sec_err1 = rep1["sectors"][0]["error"]
    _check("exited with code 2" in sec_err1 and "sentinel_err" in sec_err1, sec_err1)
    _check("/home/secret/work" not in raw1 and str(ROOT) not in raw1)
    _check("FAIL sector=native_closure_wave:" in captured1.err, captured1.err)
    _check("sentinel_err" in captured1.err, captured1.err)
    _check("/home/secret/work" not in captured1.err and str(ROOT) not in captured1.err)

    # 2. Zero exit with unexpected stderr includes sanitized first stderr line in report AND emits FAIL line to stderr
    monkeypatch.setattr(
        tier1_adapters.subprocess,
        "run",
        lambda argv, *a, **kw: subprocess.CompletedProcess(
            argv,
            0,
            stdout="{}",
            stderr="DeprecationWarning: legacy_warn at /tmp/leak_dir/mod.py\nsecond line\n",
        ),
    )
    out_se = tmp_path / "obs_stderr_fail.json"
    rc2 = engine_main(["--sector", "native_closure_wave", "--report", str(out_se)])
    captured2 = capsys.readouterr()
    _check(rc2 == 1)
    raw2 = out_se.read_text(encoding="utf-8")
    rep2 = loads_zero_float(raw2)
    validate_report(rep2)
    sec_err2 = rep2["sectors"][0]["error"]
    _check("unexpected stderr" in sec_err2 and "legacy_warn" in sec_err2, sec_err2)
    _check("/tmp/leak_dir" not in raw2 and str(ROOT) not in raw2)
    _check("FAIL sector=native_closure_wave:" in captured2.err, captured2.err)
    _check("legacy_warn" in captured2.err, captured2.err)
    _check("/tmp/leak_dir" not in captured2.err and str(ROOT) not in captured2.err)


def test_g5_frozen_csv_tamper_and_parent_symlinks_rejected(tmp_path: Path):
    spec = SECTOR_MAP["dec_ledger"]
    tamper_root = tmp_path / "tamper"
    _copy_files(tamper_root, ["contracts/scientific/CANONICAL_BINDINGS.json", *spec.input_paths])
    target = tamper_root / "manual/data/dec/dec_one_node_ledger_example.csv"
    target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="frozen SHA-256 mismatch"):
        tier2_exact.run_tier2_sector(spec, tamper_root)

    # Tier-2 parent directory symlink fails closed
    t2_sym = tmp_path / "t2_sym"
    real_dec = tmp_path / "outside_dec"
    shutil.copytree(ROOT / "manual/data/dec", real_dec)
    _copy_files(t2_sym, ["contracts/scientific/CANONICAL_BINDINGS.json"])
    (t2_sym / "manual/data").mkdir(parents=True)
    (t2_sym / "manual/data/dec").symlink_to(real_dec)
    with pytest.raises(ValueError, match="symlink parent forbidden"):
        tier2_exact.run_tier2_sector(spec, t2_sym)

    # Tier-3 parent directory symlink fails closed
    t3_sym = tmp_path / "t3_sym"
    t3_spec = SECTOR_MAP["provenance_quarantine"]
    _copy_files(t3_sym, ["contracts/scientific/CANONICAL_BINDINGS.json", *t3_spec.input_paths])
    real_tau = tmp_path / "outside_tau"
    shutil.move(str(t3_sym / "manual/data/tau"), str(real_tau))
    (t3_sym / "manual/data/tau").symlink_to(real_tau)
    with pytest.raises(ValueError, match="symlink parent forbidden"):
        tier3_quarantine.run_tier3_sector(t3_spec, t3_sym)


def test_g5_cycle_shedding_and_sparc_bound_violations_rejected(tmp_path: Path):
    # 1. Cycle shedding: perturb padar_burden on tick 10 by 1e-6 (> 1e-12 inherited bound)
    cs_root = tmp_path / "cs"
    cs_spec = SECTOR_MAP["cycle_shedding"]
    _copy_files(cs_root, ["contracts/scientific/CANONICAL_BINDINGS.json", *cs_spec.input_paths])
    csv_path = cs_root / "wavelet_shedding_simulation.csv"
    lines = csv_path.read_text(encoding="utf-8").splitlines()
    cells = lines[11].split(",")
    cells[5] = "0.999999"
    lines[11] = ",".join(cells)
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="exceeds inherited 1/10\\^12 bound"):
        tier2_exact.run_tier2_sector(cs_spec, cs_root)

    # 2. SPARC: perturb U_AO on row 0 by +1.0 (>= 1e-9 inherited check) and repin temp digest
    sp_root = tmp_path / "sparc"
    sp_spec = SECTOR_MAP["sparc_five_galaxy"]
    _copy_files(sp_root, ["contracts/scientific/CANONICAL_BINDINGS.json", *sp_spec.input_paths])
    bin_rel = "manual/data/derived/sparc_five_galaxy_per_bin.csv"
    bin_path = sp_root / bin_rel
    blines = bin_path.read_text(encoding="utf-8").splitlines()
    bcells = blines[1].split(",")
    bcells[21] = "300.06085"
    blines[1] = ",".join(bcells)
    bin_path.write_text("\n".join(blines) + "\n", encoding="utf-8")
    _repin_temp_bindings(sp_root, bin_rel)
    with pytest.raises(ValueError, match="inherited check"):
        tier2_exact.run_tier2_sector(sp_spec, sp_root)


def test_g5_tau_conflation_control_rejected(tmp_path: Path):
    # Direct unit negative control: conflating summary 1:2:10 with 9/20 fails
    with pytest.raises(ValueError, match="conflation breach"):
        tier3_quarantine.verify_tau_non_conflation(
            Fraction(9, 20),
            [Fraction(9, 20), Fraction(9, 20), Fraction(9, 20)],
        )
    # Direct unit negative control: overwriting diagnostic 1:2:10 with 23/50 fails
    with pytest.raises(ValueError, match="exact 9/20"):
        tier3_quarantine.verify_tau_non_conflation(
            Fraction(23, 50),
            [Fraction(23, 50), Fraction(23, 50), Fraction(23, 50)],
        )
    # Tampering with frozen tau file fails digest guard
    spec = SECTOR_MAP["provenance_quarantine"]
    _copy_files(tmp_path, ["contracts/scientific/CANONICAL_BINDINGS.json", *spec.input_paths])
    diag = tmp_path / "manual/data/derived/tau_ring_diagnostic.csv"
    diag.write_text(diag.read_text(encoding="utf-8").replace(",0.45,", ",0.46,"), encoding="utf-8")
    with pytest.raises(ValueError, match="digest mismatch"):
        tier3_quarantine.run_tier3_sector(spec, tmp_path)


def test_g5_higgs_target_quarantine_breach_rejected(tmp_path: Path):
    spec = SECTOR_MAP["higgs_trace"]
    _copy_files(tmp_path, ["contracts/scientific/CANONICAL_BINDINGS.json", *spec.input_paths])
    rel = "manual/data/higgs/higgs_trace_internal_candidates_selection.csv"
    target = tmp_path / rel
    lines = target.read_text(encoding="utf-8").splitlines()
    lines[0] = lines[0] + ",mass_GeV"
    for i in range(1, len(lines)):
        lines[i] = lines[i] + ",125.09"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _repin_temp_bindings(tmp_path, rel)
    with pytest.raises(ValueError, match="target quarantine breach"):
        tier2_exact.run_tier2_sector(spec, tmp_path)


def test_g5_unsafe_report_diagnostics_symlink_traversal_crossroot_and_collisions_rejected(tmp_path: Path):
    for unsafe in (
        ROOT / "manual/engine/leaked.json",
        ROOT / "manual/leaked.jsonl",
        ROOT / "tests/leaked.json",
        ROOT / "root_leaked.json",
        ROOT / "_build/s2/../../manual/engine/dotdot_leaked.json",
    ):
        with pytest.raises(ValueError, match="distributable repository"):
            validate_runtime_output_path(unsafe, ROOT, flag_name="--report")
        proc = _run_cli(["--check-zero-float", "--report", str(unsafe)])
        _check(proc.returncode == 2, f"unsafe report path not rejected: {unsafe}")
        _check(not unsafe.resolve().exists())

    unsafe_diag = ROOT / "manual/engine/diag_leak"
    proc_d = _run_cli(["--check-zero-float", "--diagnostics-dir", str(unsafe_diag)])
    _check(proc_d.returncode == 2)
    _check(not unsafe_diag.exists())

    # Cross-root --repo-root leak into live checkout distributable tree is rejected (exit 2)
    other_repo = tmp_path / "other_repo"
    other_repo.mkdir()
    cross_leak = ROOT / "manual/engine/cross_root_leak.json"
    proc_cross = _run_cli(
        ["--repo-root", str(other_repo), "--check-zero-float", "--report", str(cross_leak)]
    )
    _check(proc_cross.returncode == 2, proc_cross.stderr)
    _check(not cross_leak.exists())

    # Pre-resolution symlink escape inside _build/ (and symlink target file) rejected with exit 2
    outside_dir = tmp_path / "outside_target"
    outside_dir.mkdir()
    (other_repo / "_build").mkdir()
    (other_repo / "_build/escape").symlink_to(outside_dir)
    sym_escape = other_repo / "_build/escape/escaped.json"
    with pytest.raises(ValueError, match="symlink"):
        validate_runtime_output_path(sym_escape, other_repo, flag_name="--report")
    proc_sym = _run_cli(["--repo-root", str(other_repo), "--check-zero-float", "--report", str(sym_escape)])
    _check(proc_sym.returncode == 2, proc_sym.stderr)
    _check(not (outside_dir / "escaped.json").exists())

    (other_repo / "_build/s2").mkdir()
    sym_file = other_repo / "_build/s2/link.json"
    sym_file.symlink_to(outside_dir / "real.json")
    proc_sym_file = _run_cli(
        ["--repo-root", str(other_repo), "--check-zero-float", "--report", str(sym_file)]
    )
    _check(proc_sym_file.returncode == 2, proc_sym_file.stderr)

    # Existing directory passed to --report and existing regular file passed to --diagnostics-dir -> exit 2
    existing_dir = tmp_path / "existing_dir"
    existing_dir.mkdir()
    proc_dir_col = _run_cli(["--check-zero-float", "--report", str(existing_dir)])
    _check(proc_dir_col.returncode == 2, proc_dir_col.stderr)

    existing_file = tmp_path / "existing_file.txt"
    existing_file.write_text("file\n", encoding="utf-8")
    proc_file_col = _run_cli(["--check-zero-float", "--diagnostics-dir", str(existing_file)])
    _check(proc_file_col.returncode == 2, proc_file_col.stderr)

    # Excluded _build/s2/ is explicitly allowed
    allowed = validate_runtime_output_path(ROOT / "_build/s2/allowed.json", ROOT, flag_name="--report")
    _check(allowed == (ROOT / "_build/s2/allowed.json").resolve())


# ---------------------------------------------------------------------------
# Gate G6 — Distribution (Non-Git source.zip Round-Trip Inventory Proof)
# ---------------------------------------------------------------------------


def test_g6_source_zip_extraction_runs_all_fast_15_and_coverage_preserves_inventory(
    tmp_path: Path, monkeypatch
):
    # Verify zero .json files anywhere under manual/engine/
    _check(list((ROOT / "manual/engine").rglob("*.json")) == [])

    builder = _load_module("s2_test_release_builder", ROOT / "scripts/build_release_bundle.py")
    ci_test = _load_module("s2_test_ci_release", ROOT / "tests/test_ci_release_builder.py")

    source_dir = builder.build_source_tree(tmp_path / "stage1")
    archive = tmp_path / "source.zip"
    builder.zip_dir(source_dir, archive)

    extracted = tmp_path / "extracted_non_git"
    with zipfile.ZipFile(archive) as zf:
        for info in zf.infolist():
            dst = extracted / info.filename
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(zf.read(info))
            dst.chmod((info.external_attr >> 16) & 0o777)

    _check(not (extracted / ".git").exists())
    inv_before = ci_test.expected_source_inventory(extracted)

    # Verify complete 18-subdir / 159-file + root data coverage on extracted non-Git archive
    ext_cov = verify_data_coverage(extracted)
    _check(ext_cov["status"] == "PASS")
    _check(ext_cov["manual_data_subdirs"] == 18)
    _check(ext_cov["manual_data_files"] == 160)
    _check(ext_cov["uncovered_files"] == 0)

    # Run all 17 fast sectors + AST audit + 59 golden vectors from extracted non-Git archive
    ext_report = tmp_path / "external_report.json"
    args = [
        "--check-zero-float",
        "--verify-vectors",
        "--report",
        str(ext_report),
    ]
    for sid in FAST_15_SECTORS:
        args.extend(["--sector", sid])

    proc = _run_cli(args, cwd=extracted)
    _check(proc.returncode == 0, proc.stderr)
    parsed = loads_zero_float(ext_report.read_text(encoding="utf-8"))
    validate_report(parsed)
    _check(parsed["outcomes_summary"] == {"total_executed": 17, "PASS": 17, "FAIL": 0})
    _check(
        parsed["scientific_status_summary"]
        == {
            "AUTHENTICATED_EXACT": 10,
            "CONFORMANT_DECLARED_FIXTURE": 2,
            "RETAINED_DATA_CONFORMANT": 4,
            "UNRESOLVED_PROVENANCE_QUARANTINED": 1,
        }
    )
    _check(parsed["zero_float_policy_audit"]["status"] == "PASS")
    _check(parsed["vectors_verification"]["status"] == "PASS")

    # Inventory before == after execution AND repackaging matches identically
    inv_after = ci_test.expected_source_inventory(extracted)
    _check(inv_after == inv_before)

    monkeypatch.setattr(builder, "ROOT", extracted)
    repacked = builder.build_source_tree(tmp_path / "stage2")
    archive2 = tmp_path / "source2.zip"
    builder.zip_dir(repacked, archive2)
    _check(ci_test.archive_inventory(archive2) == inv_before)


# ---------------------------------------------------------------------------
# Gate G7 — Preservation & Additive CI Workflow Integration
# ---------------------------------------------------------------------------


def test_g7_build_yml_s2_step_ordering_and_172_frozen_hashes_intact():
    workflow = (ROOT / ".github/workflows/build.yml").read_text(encoding="utf-8")
    audit_cmd = "python3 scripts/audit_scientific_sources.py ."
    s2_step = "Verify S2 zero-float reference engine (normal and -O)"
    s2_norm = "python3 -B -m manual.engine --verify-all --check-zero-float --verify-vectors --report _build/s2/engine_norm.json --timing-out _build/s2/timing_norm.txt"
    s2_opt = "python3 -B -O -m manual.engine --verify-all --check-zero-float --verify-vectors --report _build/s2/engine_opt.json --timing-out _build/s2/timing_opt.txt"
    s2_cmp = "cmp _build/s2/engine_norm.json _build/s2/engine_opt.json"
    pytest_cmd = "pytest -q --durations=30 --junitxml=_build/pytest_junit.xml | tee tests.txt"
    bundle_cmd = "scripts/build_release_bundle.py --outdir dist"

    for snippet in (audit_cmd, s2_step, s2_norm, s2_opt, s2_cmp, pytest_cmd, bundle_cmd):
        _check(snippet in workflow, f"missing workflow snippet: {snippet}")
    pkg_block = workflow.split("package-release:", 1)[1]
    for dep in ("publication-and-audit", "s2-reference-engine", "rust-s4-core", "test-suite"):
        _check(f"- {dep}" in pkg_block, f"missing package-release dependency: {dep}")
    _check(workflow.index(audit_cmd) < workflow.index("package-release:"))
    _check(workflow.index(s2_step) < workflow.index("package-release:"))
    _check(workflow.index(pytest_cmd) < workflow.index("package-release:"))
    _check(workflow.index("package-release:") < workflow.index(bundle_cmd))

    # All 192 pinned frozen_sha256 entries remain byte-identical
    cb = loads_zero_float((ROOT / "contracts/scientific/CANONICAL_BINDINGS.json").read_text(encoding="utf-8"))
    _check(isinstance(cb, dict))
    frozen = cb["frozen_sha256"]
    _check(len(frozen) == 192)
    for rel, expected_sha in frozen.items():
        actual_sha = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        _check(actual_sha == expected_sha, f"frozen file drifted: {rel}")


def test_g7_cli_timing_out_sidecar_is_separate_and_safe(tmp_path: Path):
    from manual.engine import cli as engine_cli

    rep_plain = tmp_path / "plain.json"
    rep_timed = tmp_path / "timed.json"
    timing_file = tmp_path / "timing.txt"

    rc_plain = engine_cli.main(["--sector", "dec_ledger", "--check-zero-float", "--report", str(rep_plain)])
    rc_timed = engine_cli.main([
        "--sector", "dec_ledger", "--check-zero-float",
        "--report", str(rep_timed), "--timing-out", str(timing_file),
    ])
    _check(rc_plain == 0 and rc_timed == 0)
    # Deterministic scientific report bytes must be unaffected by --timing-out
    _check(rep_plain.read_bytes() == rep_timed.read_bytes())
    timing_text = timing_file.read_text(encoding="utf-8")
    _check("sector dec_ledger " in timing_text)
    _check("stage zero_float_policy " in timing_text)
    _check("total elapsed_ms=" in timing_text)
    # Reject aliasing --timing-out with --report or pointing inside protected repo paths
    rc_alias = engine_cli.main(["--sector", "dec_ledger", "--report", str(rep_timed), "--timing-out", str(rep_timed)])
    _check(rc_alias == 2)
    rc_protected = engine_cli.main(["--sector", "dec_ledger", "--timing-out", str(ROOT / "typst/timing.txt")])
    _check(rc_protected == 2)

    # F12 controls: --timing-out / --report must never collide with --diagnostics-dir stdout/stderr outputs
    raw_dir = tmp_path / "raw_diag"
    metro_rep = tmp_path / "metro_report.json"
    rc_stdout_col = engine_cli.main([
        "--sector", "temporal_metrology",
        "--report", str(metro_rep),
        "--diagnostics-dir", str(raw_dir),
        "--timing-out", str(raw_dir / "temporal_metrology.stdout.txt"),
    ])
    _check(rc_stdout_col == 2)
    _check(not (raw_dir / "temporal_metrology.stdout.txt").exists())

    rc_stderr_col = engine_cli.main([
        "--sector", "temporal_metrology",
        "--report", str(metro_rep),
        "--diagnostics-dir", str(raw_dir),
        "--timing-out", str(raw_dir / "temporal_metrology.stderr.txt"),
    ])
    _check(rc_stderr_col == 2)
    _check(not (raw_dir / "temporal_metrology.stderr.txt").exists())

    rc_rep_diag_col = engine_cli.main([
        "--sector", "temporal_metrology",
        "--report", str(raw_dir / "temporal_metrology.stdout.txt"),
        "--diagnostics-dir", str(raw_dir),
    ])
    _check(rc_rep_diag_col == 2)

    # Non-colliding positive control: preserves deterministic report, raw stdout/stderr, and timing sidecar
    metro_timing = tmp_path / "metro_timing.txt"
    metro_rep_plain = tmp_path / "metro_report_plain.json"
    rc_pos_plain = engine_cli.main([
        "--sector", "temporal_metrology",
        "--report", str(metro_rep_plain),
    ])
    rc_pos_full = engine_cli.main([
        "--sector", "temporal_metrology",
        "--report", str(metro_rep),
        "--diagnostics-dir", str(raw_dir),
        "--timing-out", str(metro_timing),
    ])
    _check(rc_pos_plain == 0 and rc_pos_full == 0)
    _check(metro_rep.read_bytes() == metro_rep_plain.read_bytes())
    raw_stdout = (raw_dir / "temporal_metrology.stdout.txt").read_text(encoding="utf-8")
    _check("temporal metrology report verified" in raw_stdout)
    _check("s2_timing" not in raw_stdout)
    _check((raw_dir / "temporal_metrology.stderr.txt").is_file())
    _check("sector temporal_metrology " in metro_timing.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Bounded Repair Regressions — S2-F1 (Output Safety), S2-F2 (Typed Equality),
# and S2-F3 (Finite Source-Binding Selector Validation)
# ---------------------------------------------------------------------------


def _build_detached_native_copy(stage_root: Path) -> tuple[Path, Path]:
    """Create a complete detached non-Git repo copy containing engine, scripts, and typst/main.typ."""
    builder = _load_module("s2_f1_release_builder", ROOT / "scripts/build_release_bundle.py")
    detached = builder.build_source_tree(stage_root)
    return detached, detached / "typst/main.typ"


def test_s2_f1_diagnostics_child_symlinks_and_report_hardlinks_preserve_protected_source(
    tmp_path: Path, monkeypatch
):
    from manual.engine import cli as engine_cli, report as engine_report

    # Re-export compatibility from manual.engine.cli -> manual.engine.report
    _check(engine_cli.validate_runtime_output_path is engine_report.validate_runtime_output_path)
    _check(engine_cli.default_repo_root is engine_report.default_repo_root)
    _check(engine_cli._ALLOWED_IN_REPO_OUTPUT_ROOTS is engine_report._ALLOWED_IN_REPO_OUTPUT_ROOTS)
    _check(engine_cli._path_within_lexical is engine_report._path_within_lexical)
    _check(engine_cli._reject_pre_resolution_symlinks is engine_report._reject_pre_resolution_symlinks)

    # Trailing directory-specifier suffixes and normalized symlink targets fail closed
    ext_base = tmp_path / "suffix_checks"
    ext_base.mkdir()
    for bad_spec in (
        f"{ext_base}/out/",
        f"{ext_base}/out\\",
        f"{ext_base}/out/.",
        f"{ext_base}/out\\.",
        f"{ext_base}/out/..",
        f"{ext_base}/out\\..",
        ".",
        "..",
    ):
        with pytest.raises(ValueError):
            validate_runtime_output_path(bad_spec, ROOT, flag_name="--report", expect_dir=False)
    proc_slash = _run_cli(["--check-zero-float", "--report", f"{ext_base}/slash_rep/"])
    _check(proc_slash.returncode == 2, proc_slash.stderr)
    proc_dot = _run_cli(["--check-zero-float", "--report", f"{ext_base}/dot_rep/."])
    _check(proc_dot.returncode == 2, proc_dot.stderr)

    real_dir = ext_base / "real_dir"
    real_dir.mkdir()
    sym_dir_link = ext_base / "sym_dir_link"
    sym_dir_link.symlink_to(real_dir)
    with pytest.raises(ValueError, match="symlink"):
        validate_runtime_output_path(
            f"{sym_dir_link}/.", ROOT, flag_name="--diagnostics-dir", expect_dir=True
        )
    proc_sym_dot = _run_cli(["--check-zero-float", "--diagnostics-dir", f"{sym_dir_link}/."])
    _check(proc_sym_dot.returncode == 2, proc_sym_dot.stderr)

    # Detached repo copy with protected typst/main.typ
    detached, protected_main = _build_detached_native_copy(tmp_path / "detached_stage")
    orig_bytes = protected_main.read_bytes()
    orig_sha = hashlib.sha256(orig_bytes).hexdigest()
    orig_stat = protected_main.stat()

    def _assert_protected_unchanged(*, check_nlink: bool = False) -> None:
        cur_bytes = protected_main.read_bytes()
        cur_stat = protected_main.stat()
        _check(cur_bytes == orig_bytes, "protected typst/main.typ bytes were mutated")
        _check(hashlib.sha256(cur_bytes).hexdigest() == orig_sha)
        _check(cur_stat.st_mode == orig_stat.st_mode)
        _check(cur_stat.st_ino == orig_stat.st_ino)
        if check_nlink:
            _check(cur_stat.st_nlink == 1, f"expected st_nlink == 1, got {cur_stat.st_nlink}")

    # 1. CLI stdout child symlink -> typst/main.typ fails closed (exit 2), zero bytes written
    diag_sym_out = tmp_path / "diag_sym_stdout"
    diag_sym_out.mkdir()
    (diag_sym_out / "native_closure_wave.stdout.txt").symlink_to(protected_main)
    rep_sym_out = tmp_path / "rep_sym_stdout.json"
    p1 = _run_cli(
        [
            "--repo-root",
            str(detached),
            "--sector",
            "native_closure_wave",
            "--diagnostics-dir",
            str(diag_sym_out),
            "--report",
            str(rep_sym_out),
        ],
        cwd=detached,
    )
    _check(p1.returncode == 2, f"expected rc=2, got {p1.returncode}: {p1.stderr}")
    _check("symlink" in p1.stderr.lower(), p1.stderr)
    _check(not rep_sym_out.exists())
    _check(not (diag_sym_out / "native_closure_wave.stderr.txt").exists())
    _assert_protected_unchanged()

    # 2. CLI stderr child symlink -> typst/main.typ fails closed (exit 2), zero bytes written
    diag_sym_err = tmp_path / "diag_sym_stderr"
    diag_sym_err.mkdir()
    (diag_sym_err / "native_closure_wave.stderr.txt").symlink_to(protected_main)
    rep_sym_err = tmp_path / "rep_sym_stderr.json"
    p2 = _run_cli(
        [
            "--repo-root",
            str(detached),
            "--sector",
            "native_closure_wave",
            "--diagnostics-dir",
            str(diag_sym_err),
            "--report",
            str(rep_sym_err),
        ],
        cwd=detached,
    )
    _check(p2.returncode == 2, f"expected rc=2, got {p2.returncode}: {p2.stderr}")
    _check("symlink" in p2.stderr.lower(), p2.stderr)
    _check(not rep_sym_err.exists())
    _check(not (diag_sym_err / "native_closure_wave.stdout.txt").exists())
    _assert_protected_unchanged()

    # 3. Direct run_tier1_sector call with failing subprocess + child symlink fails BEFORE launching subprocess
    launched: list[list[str]] = []

    def fail_spy(argv, *a, **kw):
        launched.append(list(argv))
        return subprocess.CompletedProcess(argv, 1, stdout="poison", stderr="poison_err")

    with monkeypatch.context() as mp:
        mp.setattr(tier1_adapters.subprocess, "run", fail_spy)
        with pytest.raises(ValueError, match="symlink"):
            tier1_adapters.run_tier1_sector(
                SECTOR_MAP["native_closure_wave"],
                detached,
                diagnostics_dir=diag_sym_out,
            )
    _check(launched == [], "subprocess must never launch when diagnostics child path is a symlink")
    _assert_protected_unchanged()

    # 3b. Direct run_tier1_sector where a hostile subprocess plants a symlink mid-flight fails before writing either child
    diag_mid = tmp_path / "diag_midflight"
    diag_mid.mkdir()

    def hostile_midflight(argv, *a, **kw):
        (diag_mid / "native_closure_wave.stderr.txt").symlink_to(protected_main)
        return subprocess.CompletedProcess(argv, 1, stdout="poison", stderr="poison_err")

    with monkeypatch.context() as mp:
        mp.setattr(tier1_adapters.subprocess, "run", hostile_midflight)
        with pytest.raises(ValueError, match="symlink"):
            tier1_adapters.run_tier1_sector(
                SECTOR_MAP["native_closure_wave"],
                detached,
                diagnostics_dir=diag_mid,
            )
    _check(not (diag_mid / "native_closure_wave.stdout.txt").exists())
    _assert_protected_unchanged()

    # 4. External hard links for BOTH diagnostics child and --report leave protected source inode untouched
    diag_hl = tmp_path / "diag_hardlink"
    diag_hl.mkdir()
    hl_stdout = diag_hl / "native_closure_wave.stdout.txt"
    os.link(protected_main, hl_stdout)
    hl_report = tmp_path / "hardlinked_report.json"
    os.link(protected_main, hl_report)
    _check(protected_main.stat().st_nlink == 3)

    p_hl = _run_cli(
        [
            "--repo-root",
            str(detached),
            "--sector",
            "native_closure_wave",
            "--diagnostics-dir",
            str(diag_hl),
            "--report",
            str(hl_report),
        ],
        cwd=detached,
    )
    _check(p_hl.returncode == 0, p_hl.stderr)
    _assert_protected_unchanged(check_nlink=True)
    _check(hl_stdout.stat().st_ino != orig_stat.st_ino)
    _check(hl_report.stat().st_ino != orig_stat.st_ino)
    hl_parsed = loads_zero_float(hl_report.read_text(encoding="utf-8"))
    validate_report(hl_parsed)
    _check(hl_parsed["outcomes_summary"] == {"total_executed": 1, "PASS": 1, "FAIL": 0})
    hl_stdout_parsed = loads_zero_float(hl_stdout.read_text(encoding="utf-8"))
    _check(isinstance(hl_stdout_parsed, dict) and hl_stdout_parsed["passed"] == 83)
    _check((diag_hl / "native_closure_wave.stderr.txt").read_text(encoding="utf-8") == "")

    # 5. Positive control: ordinary external --diagnostics-dir succeeds and writes both files cleanly
    diag_ok = tmp_path / "diag_ordinary"
    rep_ok = tmp_path / "rep_ordinary.json"
    p_ok = _run_cli(
        [
            "--repo-root",
            str(detached),
            "--sector",
            "native_closure_wave",
            "--diagnostics-dir",
            str(diag_ok),
            "--report",
            str(rep_ok),
        ],
        cwd=detached,
    )
    _check(p_ok.returncode == 0, p_ok.stderr)
    ok_rep = loads_zero_float(rep_ok.read_text(encoding="utf-8"))
    validate_report(ok_rep)
    _check(ok_rep["outcomes_summary"] == {"total_executed": 1, "PASS": 1, "FAIL": 0})
    _check((diag_ok / "native_closure_wave.stdout.txt").is_file())
    _check((diag_ok / "native_closure_wave.stderr.txt").is_file())
    _check((diag_ok / "native_closure_wave.stderr.txt").read_text(encoding="utf-8") == "")


def test_s2_f2_exact_typed_equality_rejects_bool_int_substitutions(tmp_path: Path):
    # All 59 committed vectors pass baseline
    baseline = verify_all_vectors(ROOT)
    _check(baseline["status"] == "PASS", baseline)
    _check(baseline["passed_vectors"] == 60 and baseline["failed_vectors"] == 0)

    rc_raw_lines = (ROOT / "manual/engine/vectors/rational_core.jsonl").read_text(encoding="utf-8").splitlines()
    rc_records = [loads_zero_float(line) for line in rc_raw_lines if line.strip()]
    rc_by_id = {str(rec["case_id"]): rec for rec in rc_records}

    mutations: tuple[tuple[str, tuple[str | int, ...], object, str], ...] = (
        ("RC-005", ("hamming_distance",), True, "$.hamming_distance"),
        ("RC-005", ("neighbors", 2), True, "$.neighbors[2]"),
        ("RC-009", ("selected_slot",), False, "$.selected_slot"),
        ("RC-010", ("no_delay_stable_at_one",), 1, "$.no_delay_stable_at_one"),
        ("RC-010", ("extra_delay_stable_at_one",), 0, "$.extra_delay_stable_at_one"),
    )

    # Prepare a detached copy containing manual/engine/ plus all bound source files for verify_all_vectors
    vec_repo = tmp_path / "vec_repo"
    bound_files: set[str] = set()
    for vec_rel in (
        "manual/engine/vectors/rational_core.jsonl",
        "manual/engine/vectors/symbolic_and_display.jsonl",
    ):
        for line in (ROOT / vec_rel).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = loads_zero_float(line)
            for comp in str(rec["source_binding"]).split(";"):
                rel_p = comp.partition("#")[0]
                if not rel_p.startswith("manual/engine/"):
                    bound_files.add(rel_p)
    _copy_files(vec_repo, sorted(bound_files))
    shutil.copytree(
        ROOT / "manual/engine",
        vec_repo / "manual/engine",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    orig_rc_text = (vec_repo / "manual/engine/vectors/rational_core.jsonl").read_text(encoding="utf-8")

    for case_id, field_path, mutated_value, expected_path in mutations:
        mutated_rec = deepcopy(rc_by_id[case_id])
        target_container: object = mutated_rec["expected_outcome"]["exact_value"]
        for key in field_path[:-1]:
            target_container = target_container[key]
        target_container[field_path[-1]] = mutated_value

        # 1. Direct verify_single_vector rejects with crisp type-mismatch diagnostic
        with pytest.raises(ValueError) as exc_info:
            verify_single_vector(mutated_rec, repo_root=ROOT)
        err_msg = str(exc_info.value)
        _check("type mismatch" in err_msg and expected_path in err_msg, err_msg)

        # 2. Full verify_all_vectors rejects the mutated JSONL record
        mutated_lines: list[str] = []
        for rec in rc_records:
            if rec["case_id"] == case_id:
                mutated_lines.append(json.dumps(mutated_rec, separators=(",", ":")))
            else:
                mutated_lines.append(json.dumps(rec, separators=(",", ":")))
        (vec_repo / "manual/engine/vectors/rational_core.jsonl").write_text(
            "\n".join(mutated_lines) + "\n", encoding="utf-8"
        )
        res = verify_all_vectors(vec_repo)
        _check(res["status"] == "FAIL", f"{case_id} mutation unexpectedly passed: {res}")
        _check(res["failed_vectors"] == 1 and res["passed_vectors"] == 59, res)
        _check(res["failures"][0]["case_id"] == case_id)
        _check(
            "type mismatch" in res["failures"][0]["error"]
            and expected_path in res["failures"][0]["error"],
            res["failures"][0]["error"],
        )

    # Restore unmodified rational_core.jsonl and confirm full pass on detached repo
    (vec_repo / "manual/engine/vectors/rational_core.jsonl").write_text(orig_rc_text, encoding="utf-8")
    restored = verify_all_vectors(vec_repo)
    _check(restored["status"] == "PASS" and restored["passed_vectors"] == 60, restored)


def test_s2_f3_source_binding_selectors_verified_and_broken_bindings_rejected(tmp_path: Path):
    # Confirm RC-005 and RC-008 point to their real defining Typst files and all 62 components pass
    rc_lines = (ROOT / "manual/engine/vectors/rational_core.jsonl").read_text(encoding="utf-8").splitlines()
    sd_lines = (ROOT / "manual/engine/vectors/symbolic_and_display.jsonl").read_text(encoding="utf-8").splitlines()
    all_records = [loads_zero_float(line) for line in (*rc_lines, *sd_lines) if line.strip()]
    by_id = {str(rec["case_id"]): rec for rec in all_records}

    _check(by_id["RC-005"]["source_binding"] == "typst/sections/03_afc_basis.typ#eq:atomic-h1")
    _check(by_id["RC-008"]["source_binding"] == "typst/sections/06_field.typ#eq:afc-stokes-used")

    component_count = 0
    for rec in all_records:
        sb = str(rec["source_binding"])
        component_count += len(sb.split(";"))
        validate_source_binding(ROOT, sb)
    _check(component_count == 124, f"expected 124 source_binding components, got {component_count}")

    # Negative controls on live repo
    bad_bindings = (
        ("missing/not_a_source.typ#missing-label", "missing"),
        ("typst/sections/04_cut_running_fractal_tesseract.typ#eq:atomic-h1", "defining Typst label"),
        ("typst/sections/05_curl_closure_duon_current.typ#eq:afc-stokes-used", "defining Typst label"),
        ("typst/sections/03_afc_basis.typ#eq:does-not-exist", "defining Typst label"),
        ("manual/scripts/aod_awareness.py#nonexistent_function", "top-level function"),
        ("manual/scripts/generate_cycle_shedding_fixture.py#L1-999999", "out of bounds"),
        ("manual/scripts/generate_cycle_shedding_fixture.py#L50-20", "out of bounds"),
        ("manual/scripts/generate_cycle_shedding_fixture.py#bad-selector!", "unsupported Python selector"),
        ("manual/data/mapping_error/mapping_error.json#original_historical_laws.cases.MISSING", "missing segment"),
        ("manual/data/mapping_error/mapping_error.json#original_historical_laws..cases", "empty JSON key"),
        ("manual/data/derived/sparc_five_galaxy_per_bin.csv#row9999", "out of bounds"),
        ("manual/data/derived/sparc_five_galaxy_per_bin.csv#row00", "non-canonical CSV row selector"),
        ("manual/data/derived/sparc_five_galaxy_per_bin.csv#row078", "non-canonical CSV row selector"),
        ("manual/data/derived/sparc_five_galaxy_per_bin.csv#row78_WRONG_GALAXY", "does not contain token"),
        ("manual/data/higgs/higgs_external_lhc_mass_comparison_after_freeze.csv#NONEXISTENT_CELL", "not found"),
        ("manual/data/higgs/higgs_trace_score_formula.md#unsupported", "unsupported source_binding selector suffix"),
        ("manual/engine/numeric.py#", "empty selector"),
        ("manual/engine/numeric.py#a#b", "multiple '#'"),
        ("/etc/passwd", "absolute path"),
        ("../outside.py", "unsafe relative path"),
        ("manual\\engine\\numeric.py", "backslash"),
        ("", "non-empty"),
    )
    for bad_sb, expected_substr in bad_bindings:
        with pytest.raises(ValueError) as exc_info:
            validate_source_binding(ROOT, bad_sb)
        _check(
            expected_substr in str(exc_info.value),
            f"binding {bad_sb!r} raised unexpected message: {exc_info.value}",
        )

    # Typst labels hidden inside comments, nested comments, strings, escaped quotes,
    # raw inline/fenced blocks, escapes, or native reference calls must be rejected
    fake_repo = tmp_path / "fake_typ_repo"
    (fake_repo / "typst").mkdir(parents=True)
    (fake_repo / "typst/comment_only.typ").write_text(
        '// <eq:commented>\n'
        '/* <eq:blocked> */\n'
        '/* outer /* inner */ <eq:nested> */\n'
        '#eqref("eq:quoted")\n'
        '"<eq:strlit>"\n'
        '"a \\" <eq:escstr>"\n'
        '\\<eq:escaped>\n'
        '`<eq:raw>`\n'
        '```typ\n<eq:rawblock>\n```\n'
        '#ref(<eq:refonly>)\n'
        '#link(<eq:linkonly>)[x]\n'
        '#cite(<eq:citeonly>)\n'
        '#query(<eq:queryonly>)\n'
        '#selector(<eq:selonly>)\n',
        encoding="utf-8",
    )
    for hidden in (
        "eq:commented",
        "eq:blocked",
        "eq:nested",
        "eq:quoted",
        "eq:strlit",
        "eq:escstr",
        "eq:escaped",
        "eq:raw",
        "eq:rawblock",
        "eq:refonly",
        "eq:linkonly",
        "eq:citeonly",
        "eq:queryonly",
        "eq:selonly",
    ):
        with pytest.raises(ValueError, match="defining Typst label"):
            validate_source_binding(fake_repo, f"typst/comment_only.typ#{hidden}")

    # Positive check: raw `"` and `/*` and empty `` before a real defining label do NOT corrupt parsing
    (fake_repo / "typst/raw_before_real.typ").write_text(
        'Inline quote `"` and block opener `/*` and empty `` and escaped \\`.\n'
        '$ x = 1 $ <eq:real>\n',
        encoding="utf-8",
    )
    validate_source_binding(fake_repo, "typst/raw_before_real.typ#eq:real")

    # Symlinked bound file and symlinked parent directory must be rejected
    outside_src = tmp_path / "outside_real.py"
    outside_src.write_text("def ok_fn():\n    return 1\n", encoding="utf-8")
    (fake_repo / "sym_target.py").symlink_to(outside_src)
    with pytest.raises(ValueError, match="symlink target"):
        validate_source_binding(fake_repo, "sym_target.py#ok_fn")

    outside_dir = tmp_path / "outside_dir"
    outside_dir.mkdir()
    (outside_dir / "real.py").write_text("def ok_fn():\n    return 1\n", encoding="utf-8")
    (fake_repo / "sym_dir").symlink_to(outside_dir)
    with pytest.raises(ValueError, match="symlink parent"):
        validate_source_binding(fake_repo, "sym_dir/real.py#ok_fn")

    # Broken source_binding fails closed inside verify_single_vector for BOTH OK and REJECT vectors
    bad_ok_vec = deepcopy(by_id["RC-005"])
    bad_ok_vec["source_binding"] = "typst/sections/04_cut_running_fractal_tesseract.typ#eq:atomic-h1"
    with pytest.raises(ValueError, match="defining Typst label"):
        verify_single_vector(bad_ok_vec, repo_root=ROOT)

    bad_reject_vec = deepcopy(by_id["RC-022"])
    bad_reject_vec["source_binding"] = "manual/engine/numeric.py#nonexistent_validator"
    with pytest.raises(ValueError, match="top-level function"):
        verify_single_vector(bad_reject_vec, repo_root=ROOT)

    # CLI --verify-vectors --report with hostile absolute source_binding "/etc/passwd"
    # must write a schema-valid sanitized FAIL report and exit 1 without leaking "/etc/passwd"
    hostile_repo = tmp_path / "hostile_sb_repo"
    bound_files: set[str] = {"manual/__init__.py"}
    for rec in all_records:
        for comp in str(rec["source_binding"]).split(";"):
            rel_p = comp.partition("#")[0]
            if not rel_p.startswith("manual/engine/"):
                bound_files.add(rel_p)
    _copy_files(hostile_repo, sorted(bound_files))
    shutil.copytree(
        ROOT / "manual/engine",
        hostile_repo / "manual/engine",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    hostile_rc_records = [loads_zero_float(line) for line in rc_lines if line.strip()]
    hostile_rc_records[4]["source_binding"] = "/etc/passwd"
    (hostile_repo / "manual/engine/vectors/rational_core.jsonl").write_text(
        "\n".join(json.dumps(r, separators=(",", ":")) for r in hostile_rc_records) + "\n",
        encoding="utf-8",
    )
    hostile_report = tmp_path / "hostile_sb_report.json"
    proc_hostile = _run_cli(
        [
            "--repo-root",
            str(hostile_repo),
            "--verify-vectors",
            "--report",
            str(hostile_report),
        ],
        cwd=hostile_repo,
    )
    _check(proc_hostile.returncode == 1, f"expected rc=1, got {proc_hostile.returncode}: {proc_hostile.stderr}")
    _check(hostile_report.is_file(), "sanitized FAIL report was not written")
    raw_hostile_report = hostile_report.read_text(encoding="utf-8")
    _check("/etc/passwd" not in raw_hostile_report, raw_hostile_report)
    _check("/etc/passwd" not in proc_hostile.stderr, proc_hostile.stderr)
    parsed_hostile = loads_zero_float(raw_hostile_report)
    validate_report(parsed_hostile)
    vv_hostile = parsed_hostile["vectors_verification"]
    _check(vv_hostile["status"] == "FAIL", vv_hostile)
    _check(vv_hostile["failed_vectors"] == 1 and vv_hostile["passed_vectors"] == 59, vv_hostile)
    _check(vv_hostile["failures"][0]["case_id"] == "RC-005", vv_hostile["failures"])
    _check("<HOST_PATH>" in vv_hostile["failures"][0]["error"], vv_hostile["failures"])


def test_boundary_sadar_five_boundary_tau_debris_higgs_and_tamper_rejection(tmp_path: Path):
    spec = SECTOR_MAP["boundary_sadar"]
    res = tier2_exact.run_tier2_sector(spec, ROOT)
    _check(res["check_outcome"] == "PASS", res)
    _check(res["scientific_status"] == "AUTHENTICATED_EXACT")
    vc = res["verified_counts"]
    _check(vc["boundary_sadar_csvs_verified"] == 20)
    _check(vc["rest_energy_carriers_verified"] == 10)
    _check(vc["higgs_saddle_candidates_scanned"] == 20)
    _check(vc["hydrogen_transitions_verified"] == 14)
    _check(vc["sparc_pooled_bins_verified"] == 209)
    es = res["exact_residuals_summary"]
    _check(es["tau_winner"] == "1:2:9_yro")
    _check(es["tau_miss_conditional_exo"] == "31/50")
    _check(es["higgs_saddle_winner"] == "3:3:7_yro")
    _check(es["common_bit_window_span"] == 8160 and es["summed_8_lineage_closures"] == 9104)

    # Even if CANONICAL_BINDINGS frozen_sha256 is re-pinned to a tampered CSV,
    # verify_boundary_sadar must reject divergence from live Boundary-Full SADAR execution.
    tamper_root = tmp_path / "tamper_sadar"
    _copy_files(tamper_root, ["contracts/scientific/CANONICAL_BINDINGS.json", *spec.input_paths])
    tau_rel = "manual/data/boundary_sadar/tau_five_boundary_sadar_trace.csv"
    tau_csv_path = tamper_root / tau_rel
    tau_csv_path.write_text(
        tau_csv_path.read_text(encoding="utf-8").replace("31/50", "29/50", 1),
        encoding="utf-8",
    )
    _repin_temp_bindings(tamper_root, tau_rel)
    with pytest.raises(ValueError, match="diverges from live Boundary-Full SADAR engine output"):
        tier2_exact.run_tier2_sector(spec, tamper_root)

    # Canonical G0 SPARC 209-bin pooled exact CSV matches 26.57055342 (230/228 digits)
    import csv as _csv

    sparc_csv_rows = list(
        _csv.DictReader(
            (ROOT / "manual/data/boundary_sadar/sparc_pooled_primary_exact.csv")
            .read_text(encoding="utf-8")
            .splitlines()
        )
    )
    _check(len(sparc_csv_rows) == 1)
    sparc_row = sparc_csv_rows[0]
    _check(sparc_row["N_total"] == "209" and sparc_row["N_scored"] == "209")
    _check(sparc_row["MAPE_U_display_8dp"] == "26.57055342")
    _check(len(sparc_row["MAPE_U_num"]) == 230 and len(sparc_row["MAPE_U_den"]) == 228)

    # Cross-sector exact consistency with tier2_exact sparc_five_galaxy G0 per-bin scores
    sparc5_res = tier2_exact.run_tier2_sector(SECTOR_MAP["sparc_five_galaxy"], ROOT)
    _check(sparc5_res["check_outcome"] == "PASS")
    per_bin_rows = list(
        _csv.DictReader(
            (ROOT / "manual/data/derived/sparc_five_galaxy_per_bin.csv")
            .read_text(encoding="utf-8")
            .splitlines()
        )
    )
    _check(len(per_bin_rows) == 209)
    # Recompute exact weighted pooled MAPE_U from raw .dat files via tier2_exact G0 formula
    g0_sum = Fraction(0)
    g0_n = 0
    for gal in ("NGC2403", "NGC3198", "NGC6503", "NGC2841", "DDO154"):
        for line in (ROOT / f"manual/data/sparc/{gal}_rotmod.dat").read_text(encoding="utf-8").splitlines():
            st = line.strip()
            if not st or st.startswith("#"):
                continue
            parts = st.split()
            r_v = parse_printed_rational(parts[0])
            vo = parse_printed_rational(parts[1])
            vg = parse_printed_rational(parts[3])
            vd = parse_printed_rational(parts[4])
            vb = parse_printed_rational(parts[5])
            uo = vo * vo
            if uo > 0:
                ubar = vg * vg + Fraction(1, 2) * vd * vd + Fraction(7, 10) * vb * vb
                uao = ubar + Fraction(8, 1) * r_v * (abs(vg) + abs(vd) + abs(vb))
                g0_sum += abs(uao - uo) / uo
                g0_n += 1
    _check(g0_n == 209)
    g0_mape = Fraction(100, 1) * g0_sum / Fraction(g0_n, 1)
    _check(
        Fraction(int(sparc_row["MAPE_U_num"]), int(sparc_row["MAPE_U_den"])) == g0_mape,
        "boundary_sadar SPARC pooled exact rational diverges from tier2_exact G0 law",
    )

    # Tau 50-microslot Q4 x mu rotor rejects conflicting optional legacy overrides in normal & -O
    from manual.engine.sectors.boundary_sadar import eval_sadar_pp_tau_five_boundary

    with pytest.raises(ValueError, match="conflicts with Q4 x mu impedance rotor"):
        eval_sadar_pp_tau_five_boundary({"lead_lag": 8, "window_duons": 3, "shed_endo_slots": 14})
    with pytest.raises(ValueError, match="conflicts with Q4 x mu impedance rotor"):
        eval_sadar_pp_tau_five_boundary({"lead_lag": 8, "window_duons": 3, "sensor_missing_slots": 30})

