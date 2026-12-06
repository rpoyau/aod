"""Self-hosted `dec` compiler & canonical reference engine verification suite."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import pytest

ROOT = Path(__file__).resolve().parents[1]

FORBIDDEN_SCALAR_TOKENS = re.compile(
    r"\b(?:bool|true|false|bytes|str|trit|t1|trit_ratio|int|ratio|b8|b64|addr8|float)\b"
)


def _strip_comments_and_strings(src: str) -> str:
    out = []
    for raw_line in src.splitlines():
        i = 0
        n = len(raw_line)
        line_chars = []
        while i < n:
            ch = raw_line[i]
            if ch == "#":
                break
            if ch == '"':
                i += 1
                while i < n and raw_line[i] != '"':
                    i += 2 if raw_line[i] == "\\" else 1
                i += 1
                line_chars.append('""')
                continue
            line_chars.append(ch)
            i += 1
        out.append("".join(line_chars))
    return "\n".join(out)


def _find_dec_bin() -> Path | None:
    env_dec = os.environ.get("AOD_DEC_BIN")
    if env_dec and Path(env_dec).is_file():
        return Path(env_dec).resolve()
    for cand in (ROOT / "_build/bin/dec", Path("/tmp/dec_bin")):
        if cand.is_file():
            return cand.resolve()
    w = shutil.which("dec")
    return Path(w).resolve() if w else None


def _find_dec_engine(tmp_path: Path) -> Path | None:
    env_eng = os.environ.get("AOD_DEC_ENGINE_BIN")
    if env_eng and Path(env_eng).is_file():
        return Path(env_eng).resolve()
    for cand in (ROOT / "_build/bin/dec-engine", Path("/tmp/dec_engine")):
        if cand.is_file():
            return cand.resolve()
    dec_bin = _find_dec_bin()
    if dec_bin is None:
        return None
    out_eng = tmp_path / "dec-engine"
    subprocess.run(
        [str(dec_bin), "build", "dec/engine/cli.dec", "-o", str(out_eng)],
        cwd=ROOT, check=True, timeout=180,
    )
    return out_eng


def test_zero_rust_in_repo_and_zero_python_in_dec_and_manual():
    rust_files = [
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*.rs")
        if ".git" not in p.parts and "_build" not in p.parts and p.relative_to(ROOT).parts[0] != "markov"
    ]
    assert rust_files == [], f"Unexpected Rust files outside markov/ in rpoyau/aod: {rust_files}"
    assert not (ROOT / "crates").exists()
    assert not (ROOT / "manual" / "engine").exists()
    assert not (ROOT / "manual" / "scripts").exists()

    dec_py = [p.relative_to(ROOT).as_posix() for p in (ROOT / "dec").rglob("*.py")]
    assert dec_py == [], f"Unexpected Python files in dec/: {dec_py}"

    preserved_hist_roots = (
        ROOT / "manual" / "data" / "temporal_anchor" / "source",
        ROOT / "manual" / "data" / "historical_metrology",
    )
    manual_py = [
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "manual").rglob("*.py")
        if not any(p.is_relative_to(hr) for hr in preserved_hist_roots)
    ]
    assert manual_py == [], f"Unexpected Python files in manual/: {manual_py}"


def test_bootstrap_seed_provenance_and_pure_num_surface():
    seed_meta = json.loads((ROOT / "dec/BOOTSTRAP_SEED.json").read_text(encoding="utf-8"))
    assert seed_meta["schema"] == "aod.dec.bootstrap_seed.v1"
    assert seed_meta["origin_repository"] == "https://github.com/rpoyau/aod-dec"
    assert len(seed_meta["origin_commit"]) == 40
    assert len(seed_meta["seed_elf64_sha256"]) == 64
    assert (ROOT / "dec/bootstrap.sh").is_file()
    assert (ROOT / "dec/src/dec.dec").is_file()
    assert (ROOT / "dec/engine/cli.dec").is_file()
    assert (ROOT / "dec/engine/sectors.dec").is_file()
    assert (ROOT / "dec/engine/vec_core.dec").is_file()
    assert (ROOT / "dec/engine/vec_sadar_manual.dec").is_file()
    assert (ROOT / "dec/engine/vec_cluster_heavy.dec").is_file()

    # Check active non-negative-control .dec sources enforce sole-primitive `num`
    active_dec = [
        p for p in sorted((ROOT / "dec").rglob("*.dec"))
        if "negative_controls" not in p.parts
    ]
    assert len(active_dec) >= 35
    for path in active_dec:
        cleaned = _strip_comments_and_strings(path.read_text(encoding="utf-8"))
        m = FORBIDDEN_SCALAR_TOKENS.search(cleaned)
        assert m is None, f"Forbidden non-num scalar token {m.group(0)!r} in {path.relative_to(ROOT)}"


def test_self_hosted_dec_engine_verifies_all_18_sectors_and_60_vectors(tmp_path):
    eng = _find_dec_engine(tmp_path)
    if eng is None:
        pytest.skip("Self-hosted dec binary not prebuilt in local environment")

    rep1 = tmp_path / "engine_run1.json"
    rep2 = tmp_path / "engine_run2.json"
    subprocess.run(
        [str(eng), "--verify-all", "--verify-vectors", "--check-zero-float", "--report", str(rep1)],
        cwd=ROOT, check=True, timeout=120,
    )
    subprocess.run(
        [str(eng), "--verify-all", "--verify-vectors", "--check-zero-float", "--report", str(rep2)],
        cwd=ROOT, check=True, timeout=120,
    )
    raw1 = rep1.read_bytes()
    assert raw1 == rep2.read_bytes(), "Self-hosted dec-engine report must be byte-for-byte deterministic"

    data = json.loads(raw1.decode("utf-8"))
    assert data["schema"] == "aod.dec.engine.report.v1"
    assert data["sector_count"] == 18
    assert data["outcomes_summary"] == {"FAIL": 0, "PASS": 18, "total_executed": 18}
    assert data["zero_float_policy_audit"]["status"] == "PASS"
    assert data["data_coverage_audit"] == {"covered_files": 166, "status": "PASS"}
    vv = data["vectors_verification"]
    assert vv["status"] == "PASS"
    assert vv["rational_core_count"] == 52
    assert vv["symbolic_and_display_count"] == 8
    assert vv["passed_vectors"] == 60
    assert vv["failed_vectors"] == 0
    assert vv["failures"] == []

    # Verify canonical golden vector digests match dec/vectors/*.jsonl
    rc_sha = hashlib.sha256((ROOT / "dec/vectors/rational_core.jsonl").read_bytes()).hexdigest()
    sd_sha = hashlib.sha256((ROOT / "dec/vectors/symbolic_and_display.jsonl").read_bytes()).hexdigest()
    assert vv["file_digests"] == {
        "dec/vectors/rational_core.jsonl": rc_sha,
        "dec/vectors/symbolic_and_display.jsonl": sd_sha,
    }


def _make_disposable_ws(td: Path, rel_target: str, new_bytes: bytes) -> None:
    for entry in ROOT.iterdir():
        if entry.name in (".git", "_build"):
            continue
        if entry.name == "manual":
            (td / "manual" / "data" / "boundary_sadar").mkdir(parents=True)
            for sub in (ROOT / "manual").iterdir():
                if sub.name != "data":
                    (td / "manual" / sub.name).symlink_to(sub)
            for dsub in (ROOT / "manual" / "data").iterdir():
                if dsub.name != "boundary_sadar":
                    (td / "manual" / "data" / dsub.name).symlink_to(dsub)
            for bsub in (ROOT / "manual" / "data" / "boundary_sadar").iterdir():
                rel = f"manual/data/boundary_sadar/{bsub.name}"
                if rel == rel_target:
                    (td / rel).write_bytes(new_bytes)
                else:
                    (td / rel).symlink_to(bsub)
        else:
            (td / entry.name).symlink_to(entry)


def test_r04_f09_four_cut_recurrence_and_csv_header_binding(tmp_path):
    dec_bin = _find_dec_bin()
    eng = _find_dec_engine(tmp_path)
    if dec_bin is None or eng is None:
        pytest.skip("Self-hosted dec binary not prebuilt in local environment")

    # 1. Both awareness sector spellings pass 57 checks
    for sector_name in ("awareness", "awareness_octaves_reos"):
        res = subprocess.run(
            [str(eng), "--sector", sector_name, "--check-zero-float"],
            cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
        )
        rep = json.loads(res.stdout)
        assert rep["sectors"][0]["checks_passed"] == 57
        assert rep["sectors"][0]["check_outcome"] == "PASS"

    # 2. Standalone R04 F09 four-cut replay probe & M2-OCT-005 committed-vertex end cuts
    probe_src = tmp_path / "r04_f09_probe.dec"
    probe_bin = tmp_path / "r04_f09_probe"
    probe_src.write_text(
        """use aod::sys:
    write_stdout, num_to_text
use dec::stdlib::text:
    join_text
use dec::engine::sectors:
    AwStepState, aw_certify_h1_return, aw_step_transition, aw_step_equal, aw_verify_f09_four_cut_control

dec run_arm(verts: [num], dwell: num, start_cut: num) -> [num]:
    let cert = aw_certify_h1_return(verts, dwell, start_cut)
    let travs = cert[0]
    let retained = (2 * 1) - travs + 1
    let st0 = AwStepState(34, 2, 0, 1, 0, 0, 2)
    let st1 = aw_step_transition(st0, 34, 1, retained, 1, 0)
    let st2 = aw_step_transition(st1, 35, 1, retained, 1, 0)
    let st3 = aw_step_transition(st2, 36, 1, retained, 1, 0)
    let st4 = aw_step_transition(st3, 37, 1, retained, 1, 0)
    assert st1.current == 1 and st2.current == 2 and st3.current == 3 and st4.current == 4
    assert st1.vertex == 3 and st2.vertex == 2 and st3.vertex == 3 and st4.vertex == 2
    assert aw_step_equal(st4, AwStepState(38, 2, 0, 1, 4, 3, 2)) == 1
    [st1.current, st2.current, st3.current, st4.current]

dec main() -> ():
    let a = run_arm([0, 1, 0], 1, 14)
    let b = run_arm([0, 2, 0], 1, 18)
    assert a == b
    let c_live = aw_certify_h1_return([0, 1, 3, 2, 0], 2, 14)
    let c_play = aw_certify_h1_return([0, 1, 0], 0, 21)
    assert c_live[2] == 20 and c_play[2] == 23
    assert aw_verify_f09_four_cut_control() == 1
    let _ = write_stdout("R04_PROBE_OK\\n")
""",
        encoding="utf-8",
    )
    subprocess.run(
        [str(dec_bin), "build", "-I", str(ROOT), str(probe_src), "-o", str(probe_bin)],
        cwd=ROOT, check=True, timeout=180,
    )
    out = subprocess.run(
        [str(probe_bin)], cwd=ROOT, check=True, capture_output=True, text=True, timeout=30
    )
    assert "R04_PROBE_OK" in out.stdout

    # 3. Hostile R04 CSV header swap (measured_value <-> unit) MUST fail closed
    qext_rel = "manual/data/boundary_sadar/heavy_metals_qext_observations.csv"
    qext_lines = (ROOT / qext_rel).read_text(encoding="utf-8").splitlines(True)
    hdr = qext_lines[0].rstrip("\r\n").split(",")
    i_mv, i_un = hdr.index("measured_value"), hdr.index("unit")
    hdr_swapped = list(hdr)
    hdr_swapped[i_mv], hdr_swapped[i_un] = hdr_swapped[i_un], hdr_swapped[i_mv]
    ws_hdr = tmp_path / "ws_hdr"
    ws_hdr.mkdir()
    _make_disposable_ws(ws_hdr, qext_rel, (",".join(hdr_swapped) + "\n" + "".join(qext_lines[1:])).encode("utf-8"))
    r_hdr = subprocess.run([str(eng), "--sector", "cluster_sadar_live_tables"], cwd=ws_hdr, capture_output=True)
    assert r_hdr.returncode != 0, "Swapping measured_value and unit headers must fail closed"

    # 4. Hostile R03 Yb-171 hyperfine cell swap MUST fail closed
    rows = [ln.rstrip("\r\n").split(",") for ln in qext_lines[1:]]
    rows[1][i_mv], rows[2][i_mv] = rows[2][i_mv], rows[1][i_mv]
    ws_yb = tmp_path / "ws_yb"
    ws_yb.mkdir()
    _make_disposable_ws(ws_yb, qext_rel, (qext_lines[0] + "".join(",".join(r) + "\n" for r in rows)).encode("utf-8"))
    r_yb = subprocess.run([str(eng), "--sector", "cluster_sadar_live_tables"], cwd=ws_yb, capture_output=True)
    assert r_yb.returncode != 0, "Swapping Yb-171 hyperfine cells must fail closed"


def _make_disposable_root_ws(td: Path, overrides: dict[str, bytes]) -> None:
    """Create a disposable workspace allowing overrides at root, contracts/scientific/, or manual/data/boundary_sadar/."""
    for entry in ROOT.iterdir():
        if entry.name in (".git", "_build"):
            continue
        if entry.name in overrides:
            (td / entry.name).write_bytes(overrides[entry.name])
        elif entry.name == "contracts" and any(k.startswith("contracts/") for k in overrides):
            (td / "contracts" / "scientific").mkdir(parents=True)
            for csub in (ROOT / "contracts").iterdir():
                if csub.name != "scientific":
                    (td / "contracts" / csub.name).symlink_to(csub)
            for sfile in (ROOT / "contracts" / "scientific").iterdir():
                rel = f"contracts/scientific/{sfile.name}"
                if rel in overrides:
                    (td / rel).write_bytes(overrides[rel])
                else:
                    (td / rel).symlink_to(sfile)
        elif entry.name == "manual" and any(k.startswith("manual/data/boundary_sadar/") for k in overrides):
            (td / "manual" / "data" / "boundary_sadar").mkdir(parents=True)
            for sub in (ROOT / "manual").iterdir():
                if sub.name != "data":
                    (td / "manual" / sub.name).symlink_to(sub)
            for dsub in (ROOT / "manual" / "data").iterdir():
                if dsub.name != "boundary_sadar":
                    (td / "manual" / "data" / dsub.name).symlink_to(dsub)
            for bsub in (ROOT / "manual" / "data" / "boundary_sadar").iterdir():
                rel = f"manual/data/boundary_sadar/{bsub.name}"
                if rel in overrides:
                    (td / rel).write_bytes(overrides[rel])
                else:
                    (td / rel).symlink_to(bsub)
        else:
            (td / entry.name).symlink_to(entry)


def test_r05_sector17_live_csv_and_cycle_shedding_hostile_swaps(tmp_path):
    dec_bin = _find_dec_bin()
    eng = _find_dec_engine(tmp_path)
    if dec_bin is None or eng is None:
        pytest.skip("Self-hosted dec binary not prebuilt in local environment")

    # 1. Hostile swap in hydrogen_shell_radii_live.csv (S2 <-> S3 r_n_over_r1: 4 <-> 9)
    rad_rel = "manual/data/boundary_sadar/hydrogen_shell_radii_live.csv"
    rad_lines = (ROOT / rad_rel).read_text(encoding="utf-8").splitlines()
    rad_rows = [ln.split(",") for ln in rad_lines[1:]]
    rad_rows[1][2], rad_rows[2][2] = rad_rows[2][2], rad_rows[1][2]
    ws_rad = tmp_path / "ws_rad"
    ws_rad.mkdir()
    _make_disposable_ws(ws_rad, rad_rel, ("\n".join([rad_lines[0], *(",".join(r) for r in rad_rows)]) + "\n").encode("utf-8"))
    r_rad = subprocess.run([str(eng), "--sector", "cluster_sadar_live_tables"], cwd=ws_rad, capture_output=True)
    assert r_rad.returncode != 0, "Swapping r_n_over_r1 in hydrogen_shell_radii_live.csv must fail closed"

    # 2. Hostile swap in solar_o0_display_live.csv (ao_display / residual_display across rows 0 & 1)
    sol_rel = "manual/data/boundary_sadar/solar_o0_display_live.csv"
    sol_lines = (ROOT / sol_rel).read_text(encoding="utf-8").splitlines()
    sol_rows = [ln.split(",") for ln in sol_lines[1:]]
    sol_rows[0][3], sol_rows[1][3] = sol_rows[1][3], sol_rows[0][3]
    sol_rows[0][5], sol_rows[1][5] = sol_rows[1][5], sol_rows[0][5]
    ws_sol = tmp_path / "ws_sol"
    ws_sol.mkdir()
    _make_disposable_ws(ws_sol, sol_rel, ("\n".join([sol_lines[0], *(",".join(r) for r in sol_rows)]) + "\n").encode("utf-8"))
    r_sol = subprocess.run([str(eng), "--sector", "cluster_sadar_live_tables"], cwd=ws_sol, capture_output=True)
    assert r_sol.returncode != 0, "Swapping ao_display/residual_display in solar_o0_display_live.csv must fail closed"

    # 3. Hostile row swap in tetratrion_decay_and_hdt_shells.csv (Deuterium <-> Tritium rows)
    tet_rel = "manual/data/boundary_sadar/tetratrion_decay_and_hdt_shells.csv"
    tet_lines = (ROOT / tet_rel).read_text(encoding="utf-8").splitlines(True)
    tet_swapped = list(tet_lines)
    tet_swapped[4], tet_swapped[5] = tet_swapped[5], tet_swapped[4]
    ws_tet = tmp_path / "ws_tet"
    ws_tet.mkdir()
    _make_disposable_ws(ws_tet, tet_rel, "".join(tet_swapped).encode("utf-8"))
    r_tet = subprocess.run([str(eng), "--sector", "cluster_sadar_live_tables"], cwd=ws_tet, capture_output=True)
    assert r_tet.returncode != 0, "Swapping Deuterium and Tritium rows in tetratrion_decay_and_hdt_shells.csv must fail closed"

    # 4. Hostile lead <-> lag column swap in wavelet_shedding_simulation.csv
    shed_rel = "wavelet_shedding_simulation.csv"
    shed_lines = (ROOT / shed_rel).read_text(encoding="utf-8").splitlines()
    shed_rows = [ln.split(",") for ln in shed_lines[1:]]
    for r in shed_rows:
        r[1], r[2] = r[2], r[1]
    shed_swapped_bytes = ("\n".join([shed_lines[0], *(",".join(r) for r in shed_rows)]) + "\n").encode("utf-8")

    # 4a. Fails closed against CANONICAL_BINDINGS.json frozen_sha256
    ws_shed_frozen = tmp_path / "ws_shed_frozen"
    ws_shed_frozen.mkdir()
    _make_disposable_root_ws(ws_shed_frozen, {shed_rel: shed_swapped_bytes})
    r_sf = subprocess.run([str(eng), "--sector", "cycle_shedding"], cwd=ws_shed_frozen, capture_output=True)
    assert r_sf.returncode != 0, "Swapping lead and lag in wavelet_shedding_simulation.csv must fail frozen_sha256"

    # 4b. Even if CANONICAL_BINDINGS.json is re-hashed, verify_shed_rows_loop STILL fails closed on signed lead-lag!
    cb_copy = json.loads((ROOT / "contracts/scientific/CANONICAL_BINDINGS.json").read_text(encoding="utf-8"))
    cb_copy["frozen_sha256"][shed_rel] = hashlib.sha256(shed_swapped_bytes).hexdigest()
    ws_shed_live = tmp_path / "ws_shed_live"
    ws_shed_live.mkdir()
    _make_disposable_root_ws(
        ws_shed_live,
        {
            shed_rel: shed_swapped_bytes,
            "contracts/scientific/CANONICAL_BINDINGS.json": (json.dumps(cb_copy, indent=2) + "\n").encode("utf-8"),
        },
    )
    r_sl = subprocess.run([str(eng), "--sector", "cycle_shedding"], cwd=ws_shed_live, capture_output=True)
    assert r_sl.returncode != 0, "verify_shed_rows_loop must reject swapped lead and lag trajectories independently of SHA lock"


