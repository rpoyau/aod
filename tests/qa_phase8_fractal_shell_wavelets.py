"""Phase 8 QA suite for RC-046 scale-invariant fractal shell & localized duon-wavelet atlas.

Runs identically under normal Python and `-O` Python with zero bare `assert`, zero `float`
literals or references, zero `/` division operators, and zero external workspace dependencies.
"""
from __future__ import annotations

import ast
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from manual.engine.policy import loads_zero_float, require_no_floats  # noqa: E402
from manual.engine.sectors.manual_dec_examples import (  # noqa: E402
    eval_dec_fractal_shell_wavelet_atlas,
)
from manual.engine.vectors import (  # noqa: E402
    RATIONAL_CORE_REL,
    SYMBOLIC_DISPLAY_REL,
    load_vector_file,
    verify_all_vectors,
    verify_single_vector,
)


def _check(condition: bool, message: object = "") -> None:
    if not condition:
        raise AssertionError(str(message) if message else "check failed")


def _check_eq(actual: object, expected: object, label: str) -> None:
    if actual != expected:
        raise AssertionError(f"{label} mismatch: actual={actual!r}, expected={expected!r}")


def test_qa_p8_rc046_python_and_rust_parity_and_invariants(tmp_path: Path) -> None:
    """Verify RC-046 exact Python/Rust parity, Markov Q4 t=4 distribution, Coord-0 beats, Balmer series, and r=0..3 ranks."""
    _, rc_rows = load_vector_file(REPO_ROOT.joinpath(RATIONAL_CORE_REL))
    _, sd_rows = load_vector_file(REPO_ROOT.joinpath(SYMBOLIC_DISPLAY_REL))
    _check_eq(len(rc_rows), 51, "rational_core count")
    _check_eq(len(sd_rows), 8, "symbolic_and_display count")

    rc046 = rc_rows[45]
    _check_eq(rc046["case_id"], "RC-046", "rc046 case_id")
    _check_eq(rc046["operation"], "dec_fractal_shell_wavelet_atlas", "rc046 operation")
    verify_single_vector(rc046, repo_root=REPO_ROOT)

    vv = verify_all_vectors(REPO_ROOT)
    _check_eq(vv["status"], "PASS", "verify_all_vectors status")
    _check_eq(vv["total_vectors"], 59, "total_vectors")
    _check_eq(vv["passed_vectors"], 59, "passed_vectors")
    _check_eq(vv["failed_vectors"], 0, "failed_vectors")

    inputs = rc046["inputs"]
    _check(isinstance(inputs, dict), "RC-046 inputs dict")
    py_out = eval_dec_fractal_shell_wavelet_atlas(copy.deepcopy(inputs))
    require_no_floats(py_out, path="rc046.py_out")

    _check_eq(
        py_out["q4_shell_distribution"],
        [["1", "9"], ["0", "1"], ["2", "3"], ["0", "1"], ["2", "9"]],
        "Q4 non-backtracking t=4 shell distribution",
    )
    _check_eq(py_out["q4_antipode_arrival"], ["2", "9"], "Q4 t=4 antipode arrival")
    _check_eq(py_out["q4_square_face_reclosure"], ["1", "9"], "Q4 t=4 square-face reclosure")
    _check_eq(py_out["invalid_1_1_1_rejected"], True, "1:1:1 rejected")
    _check_eq(py_out["protium_counter_chiral_beat"], ["61", "52"], "Protium 1:0:0::6 beat")
    _check_eq(py_out["deuterium_counter_chiral_beat"], ["137", "76"], "Deuterium 1:1:0::6 beat")
    _check_eq(py_out["rotor_endo_plus_visible"], 32, "50-microslot rotor E(Q4) sum")
    _check_eq(py_out["coord0_hold_gate"], "HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP", "Coord-0 hold gate")
    _check_eq(
        py_out["balmer_ratios"],
        [["1", "1"], ["27", "20"], ["189", "125"], ["8", "5"]],
        "Balmer normalized ratios",
    )
    _check_eq(py_out["balmer_series_limit"], ["9", "5"], "Balmer series limit")
    _check_eq(py_out["wavelet_raw_bip_sum"], 11, "wavelet raw bip sum")
    _check_eq(py_out["wavelet_dedup_bip_count"], 9, "wavelet dedup bip count")
    _check_eq(py_out["wavelet_open_duon_has_hinge"], True, "open_duon 0_H hinge")
    _check_eq(py_out["wavelet_seated_duad_has_hinge"], True, "seated_duad 0_H hinge")
    _check_eq(py_out["wavelet_opposing_net_current"], ["0", "1"], "opposing net current")
    _check_eq(py_out["wavelet_retained_standing_pressure"], 36, "retained standing pressure")

    ranks = py_out["fractal_ranks"]
    _check(isinstance(ranks, list) and len(ranks) == 4, "4 fractal ranks")
    _check_eq(ranks[0]["gate_status"], "HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP", "rank 0 gate")
    _check_eq(ranks[1]["gap_X_shedding"], 3, "rank 1 ring gap shedding")
    _check_eq(ranks[1]["seated_X_shedding"], 0, "rank 1 seated duad retention")
    _check_eq(ranks[2]["gate_status"], "HOLD_MISSING_NATIVE_SOLAR_PRODUCER", "rank 2 solar gate")
    _check_eq(ranks[3]["U_bar_exact"], ["5225", "1"], "rank 3 sample U_bar")
    _check_eq(ranks[3]["U_AO_exact"], ["14425", "1"], "rank 3 sample U_AO")

    # Positive control: lawful Dimon-bearing Main App. B count-basis form `1:0:1::6` is accepted
    dimon_inputs = copy.deepcopy(inputs)
    dimon_inputs["invalid_support_spec"] = "1:0:1::6"
    dimon_out = eval_dec_fractal_shell_wavelet_atlas(dimon_inputs)
    _check_eq(dimon_out, py_out, "lawful 1:0:1::6 count-basis parity")

    # Negative controls: missing `::L`, empty basis, odd enclosure, negative exponent fail closed
    for bad_spec, err_pat in (
        ("1:1:1", "invalid support spec '1:1:1'"),
        ("0:0:0::6", "empty count-basis support forbidden"),
        ("1:1:0::5", "even enclosure >= 6 required"),
        ("-1:0:0::6", "non-negative count-basis exponents required"),
    ):
        bad_inputs = copy.deepcopy(inputs)
        bad_inputs["invalid_support_spec"] = bad_spec
        with pytest.raises(ValueError, match=err_pat):
            eval_dec_fractal_shell_wavelet_atlas(bad_inputs)

    # Rust parity if cargo is installed
    if shutil.which("cargo") is not None and shutil.which("rustc") is not None:
        cargo_target = tmp_path.joinpath("cargo_target")
        crate_manifest = REPO_ROOT.joinpath("crates", "aod-core", "Cargo.toml")
        cmd = [
            "cargo",
            "run",
        ]
        if sys.platform == "darwin":
            cmd.extend(["--config", 'target.aarch64-apple-darwin.linker="/usr/bin/clang"'])
        cmd.extend(
            [
                "--manifest-path",
                str(crate_manifest),
                "--target-dir",
                str(cargo_target),
                "--offline",
                "--locked",
                "--",
                "--eval-op",
                "dec_fractal_shell_wavelet_atlas",
                "--input-stdin",
            ]
        )
        proc = subprocess.run(
            cmd,
            input=json.dumps(inputs, sort_keys=True),
            cwd=REPO_ROOT,
            env=dict(os.environ),
            capture_output=True,
            text=True,
            timeout=120,
        )
        _check(proc.returncode == 0, f"Rust eval-op failed:\n{proc.stderr}")
        rs_out = loads_zero_float(proc.stdout)
        _check_eq(rs_out, py_out, "RC-046 Python vs Rust parity")


def test_qa_p8_typst_and_generated_tex_bindings_present() -> None:
    """Verify Typst and generated LaTeX Manual §1, §10, and §15 contain RC-046 sections and labels."""
    s10 = REPO_ROOT.joinpath("typst", "manual", "sections", "02_hydrogen_facing_shell_tests.typ").read_text(
        encoding="utf-8"
    )
    s15 = REPO_ROOT.joinpath("typst", "manual", "sections", "09_prediction_test_fixture_registry.typ").read_text(
        encoding="utf-8"
    )
    s10_tex_path = REPO_ROOT.joinpath("latex", "manual", "sections", "02_hydrogen_facing_shell_tests.tex")
    atlas_csv = REPO_ROOT.joinpath("manual", "data", "boundary_sadar", "fractal_shell_wavelet_atlas_live.csv").read_text(
        encoding="utf-8"
    )
    for tok in (
        "manual:hydrogen:fractal-shell-wavelet-atlas",
        "tab:manual-fractal-shell-wavelet-atlas",
        "RC-046",
        "HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP",
        "/manual/data/boundary_sadar/fractal_shell_wavelet_atlas_live.csv",
    ):
        _check(tok in s10, f"02_hydrogen_facing_shell_tests.typ missing {tok!r}")
    _check(
        "HOLD_MISSING_NATIVE_SOLAR_PRODUCER" in atlas_csv,
        "fractal_shell_wavelet_atlas_live.csv missing 'HOLD_MISSING_NATIVE_SOLAR_PRODUCER'",
    )
    _check("RC-046" in s15 and "fifty-nine" in s15, "09_prediction_test_fixture_registry.typ missing RC-046/59")
    if s10_tex_path.is_file():
        s10_tex = s10_tex_path.read_text(encoding="utf-8")
        _check("RC-046" in s10_tex, "02_hydrogen_facing_shell_tests.tex missing RC-046")


def test_qa_p8_self_ast_hygiene() -> None:
    """Enforce zero bare assert, zero float, zero `/` division, and zero prohibited tokens in this QA file."""
    self_path = Path(__file__).resolve()
    src = self_path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(self_path))

    assert_lines = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    _check(not assert_lines, f"forbidden bare assert at lines: {assert_lines}")

    float_consts = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value).__name__ == "float"]
    _check(not float_consts, f"forbidden float literal at lines: {float_consts}")

    float_names = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "float"]
    _check(not float_names, f"forbidden float name at lines: {float_names}")

    float_attrs = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "float"]
    _check(not float_attrs, f"forbidden .float attr at lines: {float_attrs}")

    div_lines = [
        n.lineno
        for n in ast.walk(tree)
        if isinstance(n, (ast.BinOp, ast.AugAssign)) and isinstance(n.op, ast.Div)
    ]
    _check(not div_lines, f"forbidden `/` division at lines: {div_lines}")
