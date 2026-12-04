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
        cwd=ROOT, check=True, timeout=60,
    )
    return out_eng


def test_zero_rust_in_repo_and_zero_python_in_dec_and_manual():
    rust_files = [
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*.rs")
        if ".git" not in p.parts and "_build" not in p.parts
    ]
    assert rust_files == [], f"Unexpected Rust files in rpoyau/aod: {rust_files}"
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
    assert data["data_coverage_audit"] == {"covered_files": 163, "status": "PASS"}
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
