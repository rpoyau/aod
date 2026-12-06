"""End-to-end verification of Main CICode declaration `aod.main.cadence_ratio` v1,
Manual I RC-035 folded-pair unit, Manual I shared-cadence consumer, and finite `Q_4`
ternary boundary & retained-memory worked unit (`R08.MAIN_DECLARATION`, `MANUAL_PAGES`,
`TERNARY_STOCHASTICS`).
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import pytest

ROOT = Path(__file__).resolve().parents[1]

PREBUILT_DEC_R08 = Path("/home/antigravity/rpoyau/r08_swarm_delivery/aod_compiler/dec_r08")
PREBUILT_DEC_INTEGRATED = Path("/home/antigravity/rpoyau/r04_swarm_delivery/toolchain/dec_integrated")
PREBUILT_CICODE = Path("/home/antigravity/rpoyau/r08_swarm_delivery/cicode/bin/cicode")


def _require(condition: bool, message: str = "requirement failed") -> None:
    if not condition:
        raise AssertionError(message)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_blob_oid(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def _find_dec_bin() -> Path | None:
    env_dec = os.environ.get("AOD_DEC_BIN")
    if env_dec and Path(env_dec).is_file():
        return Path(env_dec).resolve()
    for cand in (
        ROOT / "_build/bin/dec",
        PREBUILT_DEC_R08,
        PREBUILT_DEC_INTEGRATED,
        Path("/tmp/dec_bin"),
    ):
        if cand.is_file():
            return cand.resolve()
    found = shutil.which("dec")
    return Path(found).resolve() if found else None


def _find_cicode_bin() -> Path | None:
    env_ci = os.environ.get("CICODE_BIN")
    if env_ci and Path(env_ci).is_file():
        return Path(env_ci).resolve()
    if PREBUILT_CICODE.is_file():
        return PREBUILT_CICODE.resolve()
    found = shutil.which("cicode")
    return Path(found).resolve() if found else None


def _make_python_absent_bin_dir(dest: Path) -> Path:
    """Create a minimal tool directory containing no Python interpreter."""
    dest.mkdir(parents=True, exist_ok=True)
    for tool in ("sh", "cmp", "cat", "env"):
        src = shutil.which(tool)
        if src:
            (dest / tool).symlink_to(Path(src).resolve())
    # Explicitly verify python / python3 are absent from this PATH
    for py_name in ("python", "python3"):
        _require(shutil.which(py_name, path=str(dest)) is None, f"{py_name} unexpectedly present in {dest}")
    return dest


def test_main_relational_cadence_declaration_binds_live_section06_and_signature():
    sec06 = ROOT / "typst/sections/06_wave_state_relational_time.typ"
    decl_ci = ROOT / "cicode/main/relational_cadence.ci"
    decl_json_path = ROOT / "cicode/main/relational_cadence.declaration.json"

    _require(sec06.is_file(), "Missing typst/sections/06_wave_state_relational_time.typ")
    _require(decl_ci.is_file(), "Missing cicode/main/relational_cadence.ci")
    _require(decl_json_path.is_file(), "Missing cicode/main/relational_cadence.declaration.json")

    sec06_bytes = sec06.read_bytes()
    sec06_txt = sec06_bytes.decode("utf-8")
    live_blob = _git_blob_oid(sec06_bytes)
    live_sha256 = hashlib.sha256(sec06_bytes).hexdigest()

    decl_txt = decl_ci.read_text(encoding="utf-8")
    m_src = re.search(
        r'source\s+driver\s+"typst/main\.typ"\s+unit\s+"typst/sections/06_wave_state_relational_time\.typ"\s+'
        r'blob\s+"([0-9a-f]{40})"\s+sha256\s+"([0-9a-f]{64})"',
        decl_txt,
    )
    _require(m_src is not None, "Missing source driver/unit/blob/sha256 binding in relational_cadence.ci")
    _require(m_src.group(1) == live_blob, f"Stale Section 06 blob {m_src.group(1)} != {live_blob}")
    _require(m_src.group(2) == live_sha256, f"Stale Section 06 sha256 {m_src.group(2)} != {live_sha256}")

    # Verify canonical equations and labels remain intact in Section 06
    for lbl in (
        "eq:coupling-trace",
        "eq:wavelet-overlap-dedup",
        "eq:cadence-ratio",
        "eq:wavelet-reference-timing",
    ):
        _require(f"<{lbl}>" in sec06_txt, f"Missing canonical label <{lbl}> in Section 06")
        _require(f'"{lbl}"' in decl_txt, f"Missing premise {lbl} in relational_cadence.ci")

    # Verify rendered signature and all 8 open roles match between relational_cadence.ci and Section 06
    expected_sig = (
        "evaluate_cadence compared_lineage relative_to reference_lineage "
        "at boundary over window with bound_contacts under profile -> cadence_outcome"
    )
    _require("aod.main.cadence_ratio" in sec06_txt, "Missing semantic ID in Section 06 remark")
    _require("cicode/main/relational_cadence.ci" in sec06_txt, "Missing canonical path in Section 06 remark")
    _require(expected_sig in sec06_txt, "Rendered signature mismatch in Section 06 remark")
    _require(
        "evaluate_cadence compared_lineage relative_to reference_lineage at boundary over window with bound_contacts under profile"
        in decl_txt,
        "Action clause mismatch in relational_cadence.ci",
    )

    desc = json.loads(decl_json_path.read_text(encoding="utf-8"))
    _require(desc["schema"] == "cicode.declaration.v1", f"Unexpected schema {desc['schema']!r}")
    _require(desc["semantic_id"] == "aod.main.cadence_ratio" and desc["version"] == 1)
    _require(
        not ({"operative_source", "source_anchors", "source_anchor_bindings"} & set(desc.keys())),
        "Forbidden scientific-contract top-level keys in declaration descriptor",
    )
    _require(desc["source"]["blob"] == live_blob and desc["source"]["sha256"] == live_sha256)
    decl_sha = desc["declaration_sha256"]
    _require(len(decl_sha) == 64)

    expected_roles = [
        "compared_lineage",
        "reference_lineage",
        "boundary",
        "window",
        "bound_contacts",
        "compared_returns",
        "reference_returns",
        "profile",
    ]
    _require([r["name"] for r in desc["roles"]] == expected_roles, "Open role order mismatch")
    for role_name in expected_roles:
        _require(f'#raw("{role_name}")' in sec06_txt, f"Open role {role_name} missing from Section 06 remark")

    # Verify Manual I consumer pins the exact same declaration_sha256
    m1_consumer = (ROOT / "manual/cicode/cadence/cadence_import.ci").read_text(encoding="utf-8")
    _require(
        f'use declaration aod.main.cadence_ratio from "../../../cicode/main/relational_cadence.ci" sha256 "{decl_sha}"'
        in m1_consumer,
        "Manual I cadence_import.ci does not pin the live Main declaration_sha256",
    )


def test_manual_dec_units_audit_compile_reproduce_stdout_and_reject_wrong_projection(tmp_path: Path):
    dec_bin = _find_dec_bin()
    if dec_bin is None:
        pytest.skip("Self-hosted dec binary not prebuilt in local environment")

    dec_units = [
        ROOT / "manual/cicode/rc035/example.dec",
        ROOT / "manual/cicode/rc035/manual_one_view.dec",
        ROOT / "manual/cicode/cadence/cadence_import.dec",
        ROOT / "manual/cicode/cadence/manual_one_cadence_adapter.dec",
        ROOT / "manual/cicode/q4_ternary/q4_ternary_trace.dec",
    ]
    audit_bin = tmp_path / "dec-audit"
    subprocess.run(
        [str(dec_bin), "build", "dec/tools/dec_audit.dec", "-o", str(audit_bin)],
        cwd=ROOT, check=True, timeout=120,
    )
    for unit in dec_units:
        res = subprocess.run(
            [str(audit_bin), str(unit), "strict_num"],
            cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
        )
        rep = json.loads(res.stdout.splitlines()[0])
        _require(rep["status"] == "PASS" and rep["hooks_passed"] == 6 and rep["strict_num_only"] is True)

    # Compile and execute all 3 Manual I runnable entry units and verify byte-identical expected.stdout
    for name, entry_rel, stdout_rel in (
        ("rc035", "manual/cicode/rc035/example.dec", "manual/cicode/rc035/expected.stdout"),
        ("cadence", "manual/cicode/cadence/cadence_import.dec", "manual/cicode/cadence/expected.stdout"),
        ("q4_ternary", "manual/cicode/q4_ternary/q4_ternary_trace.dec", "manual/cicode/q4_ternary/expected.stdout"),
    ):
        out_bin = tmp_path / f"bin_{name}"
        subprocess.run(
            [str(dec_bin), "build", "-I", str(ROOT), entry_rel, "-o", str(out_bin)],
            cwd=ROOT, check=True, timeout=120,
        )
        run_res = subprocess.run([str(out_bin)], cwd=ROOT, check=True, capture_output=True, timeout=60)
        expected_bytes = (ROOT / stdout_rel).read_bytes()
        _require(
            run_res.stdout == expected_bytes,
            f"Native stdout mismatch for {entry_rel}:\n{run_res.stdout.decode('utf-8', 'replace')}",
        )

    # RC-035 wrong-projection seam control: projecting only surviving images of the original outside boundary
    # misses the folded interior seam and yields `after 3` instead of `after 4`!
    ctrl_dir = tmp_path / "rc035_seam_control"
    ctrl_dir.mkdir()
    shutil.copy2(ROOT / "manual/cicode/rc035/example.dec", ctrl_dir / "example.dec")
    orig_view = (ROOT / "manual/cicode/rc035/manual_one_view.dec").read_text(encoding="utf-8")
    wrong_view = orig_view.replace(
        "    let after = len(vsm_cell2d_bdry(image_cells[0]))",
        "    let projected = vsm_eval_cellular_fold_chain35()\n    let after = projected.surv_bdry",
        1,
    )
    _require(wrong_view != orig_view, "Failed to locate RC-035 seam control target in manual_one_view.dec")
    (ctrl_dir / "manual_one_view.dec").write_text(wrong_view, encoding="utf-8")
    ctrl_bin = tmp_path / "rc035_wrong_bin"
    subprocess.run(
        [str(dec_bin), "build", "-I", str(ROOT), str(ctrl_dir / "example.dec"), "-o", str(ctrl_bin)],
        cwd=ROOT, check=True, timeout=120,
    )
    ctrl_out = subprocess.run([str(ctrl_bin)], cwd=ROOT, check=True, capture_output=True, text=True, timeout=60).stdout
    _require("stage exposed_perimeter_u\nbefore 6\nafter 3\n" in ctrl_out, f"Unexpected control stdout:\n{ctrl_out}")
    _require(
        ctrl_out != (ROOT / "manual/cicode/rc035/expected.stdout").read_text(encoding="utf-8"),
        "Wrong-projection seam control must fail comparison against expected.stdout",
    )


def test_cicode_python_absent_replay_jit_and_stale_declaration_rejection(tmp_path: Path):
    cicode_bin = _find_cicode_bin()
    dec_bin = _find_dec_bin()
    if cicode_bin is None or dec_bin is None:
        pytest.skip("cicode and self-hosted dec binaries required for live AOT/JIT Python-absent replay")

    py_absent_bin = _make_python_absent_bin_dir(tmp_path / "no_python_bin")
    clean_env = {
        "PATH": str(py_absent_bin),
        "HOME": str(tmp_path),
        "TMPDIR": str(tmp_path),
    }

    # 1. Re-export canonical Main declaration with Python absent from PATH
    exp_res = subprocess.run(
        [str(cicode_bin), "declare-export", str(ROOT / "cicode/main/relational_cadence.ci")],
        cwd=ROOT, env=clean_env, check=True, capture_output=True, text=True, timeout=60,
    )
    committed_decl = (ROOT / "cicode/main/relational_cadence.declaration.json").read_text(encoding="utf-8")
    _require(exp_res.stdout == committed_decl, "Live cicode declare-export differs from committed declaration JSON")

    # 2. RC-035 compact compile + AOT + JIT with Python absent from PATH
    exp_ci_out = tmp_path / "rc035_expanded.ci"
    smap_out = tmp_path / "rc035_source_map.json"
    dec_out = tmp_path / "rc035_example.dec"
    subprocess.run(
        [
            str(cicode_bin), "compile", str(ROOT / "manual/cicode/rc035/example.ci"),
            "--compact", "--target", "dec-native-manual",
            "--expanded-out", str(exp_ci_out),
            "--source-map", str(smap_out),
            "-o", str(dec_out),
        ],
        cwd=ROOT, env=clean_env, check=True, timeout=60,
    )
    _require(exp_ci_out.read_bytes() == (ROOT / "manual/cicode/rc035/expanded.ci").read_bytes())
    _require(dec_out.read_bytes() == (ROOT / "manual/cicode/rc035/example.dec").read_bytes())

    expected_rc035_stdout = (ROOT / "manual/cicode/rc035/expected.stdout").read_bytes()
    aot_rc035 = subprocess.run(
        [
            str(cicode_bin), "run", "--backend", "dec-aot",
            "--dec-bin", str(dec_bin), "-I", str(ROOT),
            str(ROOT / "manual/cicode/rc035/example.ci"),
        ],
        cwd=ROOT, env=clean_env, check=True, capture_output=True, timeout=120,
    )
    _require(aot_rc035.stdout == expected_rc035_stdout)

    rc035_ev = tmp_path / "rc035_jit.jsonl"
    jit_rc035 = subprocess.run(
        [
            str(cicode_bin), "jit", "--target", "dec-native-manual",
            "--dec-bin", str(dec_bin), "-I", str(ROOT),
            "--cache-dir", str(tmp_path / "jit_cache_rc035"),
            "--evidence", str(rc035_ev),
            str(ROOT / "manual/cicode/rc035/example.ci"),
        ],
        cwd=ROOT, env=clean_env, check=True, capture_output=True, timeout=120,
    )
    _require(jit_rc035.stdout == expected_rc035_stdout)
    ev_kinds = [json.loads(ln)["event"] for ln in rc035_ev.read_text(encoding="utf-8").splitlines() if ln.strip()]
    _require("entered" in ev_kinds and "returned" in ev_kinds, f"Missing native JIT entered/returned events: {ev_kinds}")

    # 3. Manual I shared Main cadence consumer compile + AOT + JIT with Python absent from PATH
    cad_dec_out = tmp_path / "cadence_import.dec"
    subprocess.run(
        [
            str(cicode_bin), "compile", str(ROOT / "manual/cicode/cadence/cadence_import.ci"),
            "--target", "dec-cadence", "-o", str(cad_dec_out),
        ],
        cwd=ROOT, env=clean_env, check=True, timeout=60,
    )
    _require(cad_dec_out.read_bytes() == (ROOT / "manual/cicode/cadence/cadence_import.dec").read_bytes())

    expected_cad_stdout = (ROOT / "manual/cicode/cadence/expected.stdout").read_bytes()
    aot_cad = subprocess.run(
        [
            str(cicode_bin), "run", "--backend", "dec-aot",
            "--dec-bin", str(dec_bin), "-I", str(ROOT),
            str(ROOT / "manual/cicode/cadence/cadence_import.ci"),
        ],
        cwd=ROOT, env=clean_env, check=True, capture_output=True, timeout=120,
    )
    _require(aot_cad.stdout == expected_cad_stdout)

    cad_ev = tmp_path / "cadence_jit.jsonl"
    jit_cad = subprocess.run(
        [
            str(cicode_bin), "jit", "--target", "dec-cadence",
            "--dec-bin", str(dec_bin), "-I", str(ROOT),
            "--cache-dir", str(tmp_path / "jit_cache_cad"),
            "--evidence", str(cad_ev),
            str(ROOT / "manual/cicode/cadence/cadence_import.ci"),
        ],
        cwd=ROOT, env=clean_env, check=True, capture_output=True, timeout=120,
    )
    _require(jit_cad.stdout == expected_cad_stdout)

    # 4. Stale-declaration-digest rejection: mutating Main condition (`<` -> `<=`) behind unchanged labels
    # invalidates declaration_sha256 and causes consumer check/compile to fail with DeclarationDigestMismatch!
    mut_ws = tmp_path / "stale_decl_ws"
    (mut_ws / "cicode/main").mkdir(parents=True)
    (mut_ws / "manual/cicode/cadence").mkdir(parents=True)
    orig_decl = (ROOT / "cicode/main/relational_cadence.ci").read_text(encoding="utf-8")
    (mut_ws / "cicode/main/relational_cadence.ci").write_text(
        orig_decl.replace("window.start < window.end", "window.start <= window.end"),
        encoding="utf-8",
    )
    shutil.copy2(
        ROOT / "manual/cicode/cadence/cadence_import.ci",
        mut_ws / "manual/cicode/cadence/cadence_import.ci",
    )
    stale_chk = subprocess.run(
        [str(cicode_bin), "check", "--strict", str(mut_ws / "manual/cicode/cadence/cadence_import.ci")],
        cwd=mut_ws, env=clean_env, capture_output=True, text=True, timeout=60,
    )
    _require(stale_chk.returncode != 0, "Consumer must reject mutated Main declaration behind unchanged labels")
    _require(
        "DeclarationDigestMismatch" in (stale_chk.stdout + stale_chk.stderr),
        f"Expected DeclarationDigestMismatch, got:\n{stale_chk.stdout}\n{stale_chk.stderr}",
    )
