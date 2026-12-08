"""Verification suite for standalone Rust ``markov_ref``, Python/SymPy ``markov/``,
and blinded native ``07_markov_reference_parity.dec`` (`R08.MARKOV` & `TERNARY_STOCHASTICS`).
"""
from __future__ import annotations

import ast
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import markov
import markov.exact_v1 as exact_v1
from markov.empirical import (
    EVIDENCE_KIND_EMPIRICAL,
    estimate_kernel_and_evaluate,
    sample_variance_denominator,
    validate_estimated_kernel_record,
)

CANONICAL_SHARED_SETUP_BYTES = (
    b'{\n'
    b'  "r05_q4": {\n'
    b'    "model": "four-bit cube with single-axis flips",\n'
    b'    "axes": [0, 1, 2, 3],\n'
    b'    "origin_vertex": 0,\n'
    b'    "initial_incoming_axis": null,\n'
    b'    "path_law": "uniform over admissible axes at every step",\n'
    b'    "window_steps": [0, 4],\n'
    b'    "observable": "Hamming weight of the final vertex",\n'
    b'    "shell_order": [0, 1, 2, 3, 4],\n'
    b'    "cases": {\n'
    b'      "incoming_axis_memory": "exclude immediate reversal",\n'
    b'      "immediate_reversal_control": "allow immediate reversal"\n'
    b'    }\n'
    b'  },\n'
    b'  "r07_current": {\n'
    b'    "model": "conditional coupled-preparation first round",\n'
    b'    "support": "ordered cyclic ring",\n'
    b'    "initial_orientation_response": 0,\n'
    b'    "initial_reflection_memory": 0,\n'
    b'    "orientation_law": "independent signs on the carriers",\n'
    b'    "sign_masses": {"-1": "1/2", "+1": "1/2"},\n'
    b'    "commit_offset": "r[i] * (r[i] + r[previous])",\n'
    b'    "boundary": "post-formation oriented contacts at the prepared outer closure",\n'
    b'    "window": "end of formation through the first outer commit",\n'
    b'    "observable": "sum -sign[i] * r[i] where offset[i] < offset[next]",\n'
    b'    "duration_by_carrier": {"proton": 61, "neutron": 137, "electron": 9},\n'
    b'    "rings": {\n'
    b'      "1H": ["proton", "electron"],\n'
    b'      "2H": ["proton", "neutron", "electron"],\n'
    b'      "3H": ["proton", "neutron", "neutron", "electron"]\n'
    b'    }\n'
    b'  }\n'
    b'}\n'
)
CANONICAL_SETUP_SHA256 = "69ec44e133df037cc4c22c7f2dc28079c96f6e658b9026b8aef0463c9a6a21a8"


def _require(condition: bool, message: str = "requirement failed") -> None:
    """Assertion helper active under both normal Python and optimized Python (-O)."""
    if not condition:
        raise AssertionError(message)


def _find_spec_root() -> Path | None:
    for env_var in ("R08_REQUEST_ROOT", "R04_REQUEST_ROOT"):
        env_p = os.environ.get(env_var)
        if env_p and Path(env_p).is_dir():
            return Path(env_p).resolve()
    return None


def _find_dec_bin() -> Path | None:
    env_dec = os.environ.get("AOD_DEC_BIN")
    if env_dec and Path(env_dec).is_file():
        return Path(env_dec).resolve()
    cand = ROOT / "_build/bin/dec"
    if cand.is_file():
        return cand.resolve()
    found = shutil.which("dec")
    return Path(found).resolve() if found else None


@pytest.fixture(scope="module")
def native_parity_bin(tmp_path_factory: pytest.TempPathFactory) -> Path:
    dec_bin = _find_dec_bin()
    if dec_bin is None:
        pytest.skip("Self-hosted dec binary not prebuilt in local environment")
    build_dir = tmp_path_factory.mktemp("markov_native_bin")
    out_bin = build_dir / "07_markov_reference_parity"
    subprocess.run(
        [
            str(dec_bin),
            "build",
            "-I",
            str(ROOT),
            "dec/examples/selfhost/07_markov_reference_parity.dec",
            "-o",
            str(out_bin),
        ],
        cwd=ROOT,
        check=True,
        timeout=180,
    )
    return out_bin


@pytest.fixture(scope="module")
def rust_markov_bin(tmp_path_factory: pytest.TempPathFactory) -> Path:
    env_markov = os.environ.get("AOD_MARKOV_BIN")
    if env_markov and Path(env_markov).is_file():
        return Path(env_markov).resolve()
    rustc = shutil.which("rustc")
    cargo = shutil.which("cargo")
    if rustc is None or cargo is None:
        pytest.skip("Rust toolchain (rustc/cargo) not installed")

    build_dir = tmp_path_factory.mktemp("markov_rust_bin")
    rustc_bin = build_dir / "markov_ref_rustc"
    subprocess.run(
        [
            rustc,
            "-D",
            "warnings",
            "--edition",
            "2021",
            str(ROOT / "markov/src/main.rs"),
            "-O",
            "-o",
            str(rustc_bin),
        ],
        cwd=build_dir,
        check=True,
        timeout=120,
    )

    cargo_target = build_dir / "cargo_target"
    cargo_env = dict(os.environ)
    cargo_env["CARGO_TARGET_DIR"] = str(cargo_target)
    cargo_env["RUSTFLAGS"] = "-D warnings"
    subprocess.run(
        [
            cargo,
            "build",
            "--manifest-path",
            str(ROOT / "markov/Cargo.toml"),
            "--release",
            "--offline",
        ],
        cwd=build_dir,
        env=cargo_env,
        check=True,
        timeout=120,
    )
    cargo_bin = cargo_target / "release/markov_ref"
    _require(cargo_bin.is_file(), "cargo release binary missing")
    _require(not (ROOT / "markov/target").exists(), "markov/target must never be created inside repo")
    return cargo_bin


def _python_env(*, include_repo: bool = True) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if include_repo:
        env["PYTHONPATH"] = str(ROOT)
    else:
        env.pop("PYTHONPATH", None)
    return env


def _isolated_env() -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("PYTHONPATH", None)
    env.pop("AOD_ROOT", None)
    return env


def _expected_neutral_payload() -> dict:
    return {
        "contract": "aod.markov.fixture.v1",
        "evidence_kind": "declared_finite_exact",
        "setup_sha256": CANONICAL_SETUP_SHA256,
        "cases": [
            {
                "case": "q4/incoming_axis_memory",
                "total_paths": 108,
                "bins": [
                    {"label": 0, "count": 12, "mass": "1/9"},
                    {"label": 1, "count": 0, "mass": "0"},
                    {"label": 2, "count": 72, "mass": "2/3"},
                    {"label": 3, "count": 0, "mass": "0"},
                    {"label": 4, "count": 24, "mass": "2/9"},
                ],
            },
            {
                "case": "q4/immediate_reversal_control",
                "total_paths": 256,
                "bins": [
                    {"label": 0, "count": 40, "mass": "5/32"},
                    {"label": 1, "count": 0, "mass": "0"},
                    {"label": 2, "count": 192, "mass": "3/4"},
                    {"label": 3, "count": 0, "mass": "0"},
                    {"label": 4, "count": 24, "mass": "3/32"},
                ],
            },
            {
                "case": "current/1H",
                "total_paths": 4,
                "bins": [
                    {"label": -9, "count": 2, "mass": "1/2"},
                    {"label": 9, "count": 2, "mass": "1/2"},
                ],
                "mean": "0",
                "variance": "81",
            },
            {
                "case": "current/2H",
                "total_paths": 8,
                "bins": [
                    {"label": -70, "count": 2, "mass": "1/4"},
                    {"label": -52, "count": 2, "mass": "1/4"},
                    {"label": 52, "count": 2, "mass": "1/4"},
                    {"label": 70, "count": 2, "mass": "1/4"},
                ],
                "mean": "0",
                "variance": "3802",
            },
            {
                "case": "current/3H",
                "total_paths": 16,
                "bins": [
                    {"label": -207, "count": 2, "mass": "1/8"},
                    {"label": -189, "count": 2, "mass": "1/8"},
                    {"label": -85, "count": 2, "mass": "1/8"},
                    {"label": -67, "count": 2, "mass": "1/8"},
                    {"label": 67, "count": 2, "mass": "1/8"},
                    {"label": 85, "count": 2, "mass": "1/8"},
                    {"label": 189, "count": 2, "mass": "1/8"},
                    {"label": 207, "count": 2, "mass": "1/8"},
                ],
                "mean": "0",
                "variance": "22571",
            },
        ],
        "q4_memory_adjacent_step_tv": [
            {"step": 4, "value": "25/432"},
            {"step": 10, "value": "871/314928"},
        ],
    }


def test_dependency_isolation_ast_rust_and_runtime_audit(tmp_path: Path) -> None:
    """Prove Python markov/, Rust markov_ref, and 07_markov_reference_parity.dec have zero oracle/cross dependencies."""
    markov_dir = ROOT / "markov"
    py_files = sorted(markov_dir.glob("*.py"))
    _require(len(py_files) == 4, f"expected 4 Python modules in markov/, got {py_files}")

    allowed_external = {
        "__future__",
        "argparse",
        "collections",
        "fractions",
        "hashlib",
        "itertools",
        "json",
        "math",
        "os",
        "pathlib",
        "re",
        "sympy",
        "sys",
        "tempfile",
        "typing",
    }
    forbidden_strings = (
        "exact_results.json",
        "markov_example.json",
        "AOD_Coupled_Current",
        "07_markov_reference_parity",
        "05_markov_stochastic_convergence",
        "dec_baseline",
    )
    forbidden_calls = {"system", "popen", "Popen", "check_output"}

    for py_path in py_files:
        src = py_path.read_text(encoding="utf-8")
        for needle in forbidden_strings:
            _require(needle not in src, f"forbidden oracle reference {needle!r} in {py_path.name}")
        tree = ast.parse(src, filename=str(py_path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".", 1)[0]
                    _require(
                        top in allowed_external,
                        f"disallowed import {alias.name!r} in {py_path.name}",
                    )
            elif isinstance(node, ast.ImportFrom):
                if node.level > 0:
                    _require(
                        node.module in {None, "empirical", "exact_v1"},
                        f"unexpected relative import {node.module!r} in {py_path.name}",
                    )
                else:
                    top = (node.module or "").split(".", 1)[0]
                    _require(
                        top in allowed_external,
                        f"disallowed from-import {node.module!r} in {py_path.name}",
                    )
            elif isinstance(node, ast.Attribute) and node.attr in forbidden_calls:
                raise AssertionError(f"forbidden process-spawn call {node.attr!r} in {py_path.name}")

    # Static audit of Rust markov_ref: zero external dependencies, forbid(unsafe_code), zero floats.
    cargo_toml = (markov_dir / "Cargo.toml").read_text(encoding="utf-8")
    deps_section = cargo_toml.split("[dependencies]", 1)[1].strip()
    _require(deps_section == "", f"Cargo.toml [dependencies] must be empty, got {deps_section!r}")

    rs_files = sorted((markov_dir / "src").glob("*.rs"))
    _require(len(rs_files) >= 2, "expected Rust sources under markov/src/")
    for root_rs in ("lib.rs", "main.rs"):
        root_txt = (markov_dir / "src" / root_rs).read_text(encoding="utf-8")
        _require("#![forbid(unsafe_code)]" in root_txt, f"missing forbid(unsafe_code) in {root_rs}")
    for rs_path in rs_files:
        rs_txt = rs_path.read_text(encoding="utf-8")
        for needle in (*forbidden_strings, "Command::new", "python3", "sympy"):
            _require(needle not in rs_txt, f"forbidden token {needle!r} in {rs_path.name}")
        for float_tok in ("f32", "f64"):
            _require(float_tok not in rs_txt, f"forbidden float token {float_tok!r} in {rs_path.name}")

    # Runtime sys.modules audit in a fresh Python interpreter.
    spec_root = _find_spec_root()
    spec_str = str(spec_root) if spec_root is not None else ""
    probe = subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            (
                "import json, pathlib, sys, markov\n"
                f"res = markov.exact({CANONICAL_SHARED_SETUP_BYTES!r})\n"
                f"root = pathlib.Path({str(ROOT)!r}).resolve()\n"
                "markov_pkg = (root / 'markov').resolve()\n"
                f"spec_s = {spec_str!r}\n"
                "spec_p = pathlib.Path(spec_s).resolve() if spec_s else None\n"
                "bad = []\n"
                "for name, mod in sorted(sys.modules.items()):\n"
                "    f = getattr(mod, '__file__', None)\n"
                "    if not f:\n"
                "        continue\n"
                "    fp = pathlib.Path(f).resolve()\n"
                "    if fp.is_relative_to(root) and not fp.is_relative_to(markov_pkg):\n"
                "        bad.append(f'{name}:{fp}')\n"
                "    if spec_p is not None and fp.is_relative_to(spec_p):\n"
                "        bad.append(f'{name}:{fp}')\n"
                "print(json.dumps({'ok': res['setup_sha256'], 'bad': bad}))\n"
            ),
        ],
        cwd=tmp_path,
        env=_python_env(include_repo=True),
        check=True,
        capture_output=True,
        text=True,
    )
    runtime_info = json.loads(probe.stdout)
    _require(runtime_info["ok"] == CANONICAL_SETUP_SHA256)
    _require(runtime_info["bad"] == [], f"unexpected loaded repo/oracle modules: {runtime_info['bad']}")

    # Static audit of blinded native producer 07_markov_reference_parity.dec.
    dec_src = (ROOT / "dec/examples/selfhost/07_markov_reference_parity.dec").read_text(encoding="utf-8")
    code_lines = [
        ln.split("#", 1)[0]
        for ln in dec_src.splitlines()
        if not ln.lstrip().startswith("#")
    ]
    joined_code = "\n".join(code_lines)
    for forbidden_code in (
        "exec_capture",
        "exec_status",
        "python",
        "sympy",
        "exact_results",
        "markov_example",
        "shared_setup.json",
    ):
        _require(
            forbidden_code not in joined_code.lower(),
            f"forbidden code token {forbidden_code!r} in native producer",
        )
    _require(joined_code.count("read_file(") == 1, "native producer must call read_file only on cfg.setup_path")
    _require("read_file(cfg.setup_path)" in joined_code, "native producer must read only cfg.setup_path")


def test_three_way_blinded_parity_and_downstream_consumer(
    tmp_path: Path, native_parity_bin: Path, rust_markov_bin: Path
) -> None:
    """Run blinded Python/SymPy, standalone Rust markov_ref, and native ELF in isolated dirs and verify byte-identical parity."""
    _require(hashlib.sha256(CANONICAL_SHARED_SETUP_BYTES).hexdigest() == CANONICAL_SETUP_SHA256)

    spec_root = _find_spec_root()
    if spec_root is not None:
        _require((spec_root / "worked/shared_setup.json").read_bytes() == CANONICAL_SHARED_SETUP_BYTES)

    # 1. Verify Python API directly.
    api_payload = markov.exact(CANONICAL_SHARED_SETUP_BYTES, contract="aod.markov.fixture.v1")
    _require(api_payload == _expected_neutral_payload(), "Python API payload differs from expected exact values")

    # 2. Isolated blinded Python reference producer directory.
    ref_dir = tmp_path / "blind_py"
    ref_dir.mkdir()
    ref_setup = ref_dir / "setup.json"
    ref_out = ref_dir / "reference_py.json"
    ref_setup.write_bytes(CANONICAL_SHARED_SETUP_BYTES)

    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "exact",
            "--contract",
            "aod.markov.fixture.v1",
            "--setup",
            str(ref_setup),
            "--output",
            str(ref_out),
        ],
        cwd=ref_dir,
        env=_python_env(include_repo=True),
        check=True,
        timeout=60,
    )

    # 3. Isolated blinded standalone Rust producer directory.
    rust_dir = tmp_path / "blind_rust"
    rust_dir.mkdir()
    rust_setup = rust_dir / "setup.json"
    rust_out = rust_dir / "reference_rust.json"
    rust_setup.write_bytes(CANONICAL_SHARED_SETUP_BYTES)

    subprocess.run(
        [
            str(rust_markov_bin),
            "exact",
            "--contract",
            "aod.markov.fixture.v1",
            "--setup",
            str(rust_setup),
            "--output",
            str(rust_out),
        ],
        cwd=rust_dir,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )

    # 4. Isolated blinded native ELF producer directory.
    nat_dir = tmp_path / "blind_native"
    nat_dir.mkdir()
    nat_setup = nat_dir / "setup.json"
    nat_out = nat_dir / "native.json"
    nat_setup.write_bytes(CANONICAL_SHARED_SETUP_BYTES)

    subprocess.run(
        [str(native_parity_bin), "--setup", str(nat_setup), "--output", str(nat_out)],
        cwd=nat_dir,
        env=_isolated_env(),
        check=True,
        timeout=60,
    )

    py_bytes = ref_out.read_bytes()
    rust_bytes = rust_out.read_bytes()
    nat_bytes = nat_out.read_bytes()
    _require(py_bytes == rust_bytes, "Python and Rust markov_ref outputs must be byte-for-byte identical")
    _require(rust_bytes == nat_bytes, "Rust markov_ref and native ELF outputs must be byte-for-byte identical")
    _require(json.loads(rust_bytes.decode("utf-8")) == _expected_neutral_payload())

    # Cross-check with `markov_ref compare`.
    cmp_out = tmp_path / "cmp_report.json"
    subprocess.run(
        [
            str(rust_markov_bin),
            "compare",
            "--left",
            str(rust_out),
            "--right",
            str(nat_out),
            "--output",
            str(cmp_out),
        ],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    cmp_doc = json.loads(cmp_out.read_text(encoding="utf-8"))
    _require(cmp_doc["status"] == "PASS" and cmp_doc["first_difference"] is None)

    # 5. Verify default regression mode of 07_markov_reference_parity + dec_fmt + dec_audit.
    default_run = subprocess.run(
        [str(native_parity_bin)],
        cwd=nat_dir,
        env=_isolated_env(),
        check=True,
        capture_output=True,
        timeout=30,
    )
    expected_stdout = (ROOT / "dec/examples/selfhost/07_markov_reference_parity.stdout").read_bytes()
    _require(default_run.stdout == expected_stdout, "07_markov_reference_parity default stdout mismatch")

    dec_bin = _find_dec_bin()
    if dec_bin is not None:
        subprocess.run(
            [
                str(dec_bin),
                "run",
                "dec/tools/dec_fmt.dec",
                "--",
                "check",
                "dec/examples/selfhost/07_markov_reference_parity.dec",
            ],
            cwd=ROOT,
            check=True,
            timeout=60,
        )
        subprocess.run(
            [
                str(dec_bin),
                "run",
                "dec/tools/dec_audit.dec",
                "--",
                "dec/examples/selfhost/07_markov_reference_parity.dec",
                "strict_num",
            ],
            cwd=ROOT,
            check=True,
            timeout=60,
        )

    # 6. Run issued check_reference_contract.py under -B and -OB on all three outputs.
    if spec_root is not None:
        checker = spec_root / "checks/check_reference_contract.py"
        for flags in (["-B"], ["-OB"]):
            for candidate in (ref_out, rust_out, nat_out):
                res = subprocess.run(
                    [sys.executable, *flags, str(checker), "--self-test", str(candidate)],
                    cwd=tmp_path,
                    env=_isolated_env(),
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                _require("PASS: exact fixture payload matches 5 labeled cases" in res.stdout)

    # 7. Downstream H/D/T consumer check across all three producers.
    rust_doc = json.loads(rust_bytes.decode("utf-8"))
    nat_doc = json.loads(nat_bytes.decode("utf-8"))
    rust_iso = {c["case"]: c for c in rust_doc["cases"] if c["case"].startswith("current/")}
    nat_iso = {c["case"]: c for c in nat_doc["cases"] if c["case"].startswith("current/")}
    _require(list(rust_iso.keys()) == ["current/1H", "current/2H", "current/3H"])
    _require(rust_iso == nat_iso)
    _require(
        [rust_iso[k]["variance"] for k in ("current/1H", "current/2H", "current/3H")]
        == ["81", "3802", "22571"]
    )


def test_shuffled_json_key_order_three_way_parity(
    tmp_path: Path, native_parity_bin: Path, rust_markov_bin: Path
) -> None:
    """Permuting JSON object keys at every nesting level preserves mathematical outputs across Python, Rust, and native D.E.C."""
    shuffled_setup = {
        "r07_current": {
            "rings": {
                "3H": ["proton", "neutron", "neutron", "electron"],
                "1H": ["proton", "electron"],
                "2H": ["proton", "neutron", "electron"],
            },
            "duration_by_carrier": {"electron": 9, "neutron": 137, "proton": 61},
            "observable": "sum -sign[i] * r[i] where offset[i] < offset[next]",
            "window": "end of formation through the first outer commit",
            "boundary": "post-formation oriented contacts at the prepared outer closure",
            "commit_offset": "r[i] * (r[i] + r[previous])",
            "sign_masses": {"+1": "1/2", "-1": "1/2"},
            "orientation_law": "independent signs on the carriers",
            "initial_reflection_memory": 0,
            "initial_orientation_response": 0,
            "support": "ordered cyclic ring",
            "model": "conditional coupled-preparation first round",
        },
        "r05_q4": {
            "cases": {
                "immediate_reversal_control": "allow immediate reversal",
                "incoming_axis_memory": "exclude immediate reversal",
            },
            "shell_order": [0, 1, 2, 3, 4],
            "observable": "Hamming weight of the final vertex",
            "window_steps": [0, 4],
            "path_law": "uniform over admissible axes at every step",
            "initial_incoming_axis": None,
            "origin_vertex": 0,
            "axes": [0, 1, 2, 3],
            "model": "four-bit cube with single-axis flips",
        },
    }
    shuffled_bytes = (json.dumps(shuffled_setup, indent=2) + "\n").encode("utf-8")
    shuffled_sha = hashlib.sha256(shuffled_bytes).hexdigest()
    _require(shuffled_sha != CANONICAL_SETUP_SHA256)

    py_dir = tmp_path / "shuf_py"
    rs_dir = tmp_path / "shuf_rs"
    dc_dir = tmp_path / "shuf_dec"
    for d in (py_dir, rs_dir, dc_dir):
        d.mkdir()
        (d / "setup.json").write_bytes(shuffled_bytes)

    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "exact",
            "--setup",
            str(py_dir / "setup.json"),
            "--output",
            str(py_dir / "out.json"),
        ],
        cwd=py_dir,
        env=_python_env(include_repo=True),
        check=True,
        timeout=60,
    )
    subprocess.run(
        [
            str(rust_markov_bin),
            "exact",
            "--setup",
            str(rs_dir / "setup.json"),
            "--output",
            str(rs_dir / "out.json"),
        ],
        cwd=rs_dir,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    subprocess.run(
        [
            str(native_parity_bin),
            "--setup",
            str(dc_dir / "setup.json"),
            "--output",
            str(dc_dir / "out.json"),
        ],
        cwd=dc_dir,
        env=_isolated_env(),
        check=True,
        timeout=60,
    )

    py_raw = (py_dir / "out.json").read_bytes()
    rs_raw = (rs_dir / "out.json").read_bytes()
    dc_raw = (dc_dir / "out.json").read_bytes()
    _require(py_raw == rs_raw == dc_raw, "Three-way shuffled JSON outputs must be byte-identical")

    expected = _expected_neutral_payload()
    expected["setup_sha256"] = shuffled_sha
    parsed = json.loads(rs_raw.decode("utf-8"))
    _require(parsed == expected, "Shuffled setup must hash raw bytes while emitting canonical case order")
    _require(
        [c["case"] for c in parsed["cases"]]
        == [
            "q4/incoming_axis_memory",
            "q4/immediate_reversal_control",
            "current/1H",
            "current/2H",
            "current/3H",
        ]
    )


def test_original_05_markov_stochastic_convergence_replay(tmp_path: Path) -> None:
    """Compile and replay 05_markov_stochastic_convergence.dec byte-for-byte and run check_q4_mixing.py."""
    dec_bin = _find_dec_bin()
    if dec_bin is None:
        pytest.skip("Self-hosted dec binary not prebuilt in local environment")
    q4_bin = tmp_path / "q4_05"
    subprocess.run(
        [
            str(dec_bin),
            "build",
            "-I",
            str(ROOT),
            "dec/examples/selfhost/05_markov_stochastic_convergence.dec",
            "-o",
            str(q4_bin),
        ],
        cwd=ROOT,
        check=True,
        timeout=180,
    )
    run_res = subprocess.run(
        [str(q4_bin)],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        timeout=60,
    )
    expected_bytes = (ROOT / "dec/examples/selfhost/05_markov_stochastic_convergence.stdout").read_bytes()
    _require(run_res.stdout == expected_bytes, "05_markov_stochastic_convergence stdout mismatch")

    stdout_path = tmp_path / "q4-baseline.txt"
    stdout_path.write_bytes(run_res.stdout)
    lines = stdout_path.read_text(encoding="utf-8").splitlines()
    _require(lines[:2] == ["25/432", "871/314928"])

    spec_root = _find_spec_root()
    if spec_root is not None:
        mixing_script = spec_root / "worked/check_q4_mixing.py"
        if mixing_script.is_file():
            try:
                mix_res = subprocess.run(
                    [sys.executable, "-B", str(mixing_script), "--stdout", str(stdout_path)],
                    cwd=tmp_path,
                    env=_isolated_env(),
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if mix_res.returncode != 0:
                    mix_res = subprocess.run(
                        [sys.executable, "-B", str(mixing_script)],
                        cwd=spec_root,
                        env=_isolated_env(),
                        check=True,
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )
                _require("25/432" in mix_res.stdout and "871/314928" in mix_res.stdout)
            except subprocess.CalledProcessError as exc:
                raise AssertionError(f"check_q4_mixing.py failed: {exc.stderr}") from exc


def test_anti_cache_challenge_q4_origin_15(
    tmp_path: Path, native_parity_bin: Path, rust_markov_bin: Path
) -> None:
    """Challenge (a): Q4 origin_vertex = 15 complements shells s -> 4 - s across Python, Rust, and native D.E.C."""
    setup_obj = json.loads(CANONICAL_SHARED_SETUP_BYTES.decode("utf-8"))
    setup_obj["r05_q4"]["origin_vertex"] = 15
    setup_bytes = (json.dumps(setup_obj, indent=2) + "\n").encode("utf-8")
    expected_sha = hashlib.sha256(setup_bytes).hexdigest()
    _require(expected_sha != CANONICAL_SETUP_SHA256)

    ref_dir = tmp_path / "c1_ref"
    rs_dir = tmp_path / "c1_rs"
    nat_dir = tmp_path / "c1_nat"
    for d in (ref_dir, rs_dir, nat_dir):
        d.mkdir()
        (d / "setup.json").write_bytes(setup_bytes)

    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "exact",
            "--contract",
            "aod.markov.fixture.v1",
            "--setup",
            str(ref_dir / "setup.json"),
            "--output",
            str(ref_dir / "out.json"),
        ],
        cwd=ref_dir,
        env=_python_env(include_repo=True),
        check=True,
        timeout=60,
    )
    subprocess.run(
        [
            str(rust_markov_bin),
            "exact",
            "--contract",
            "aod.markov.fixture.v1",
            "--setup",
            str(rs_dir / "setup.json"),
            "--output",
            str(rs_dir / "out.json"),
        ],
        cwd=rs_dir,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    subprocess.run(
        [
            str(native_parity_bin),
            "--setup",
            str(nat_dir / "setup.json"),
            "--output",
            str(nat_dir / "out.json"),
        ],
        cwd=nat_dir,
        env=_isolated_env(),
        check=True,
        timeout=60,
    )

    ref_raw = (ref_dir / "out.json").read_bytes()
    rs_raw = (rs_dir / "out.json").read_bytes()
    nat_raw = (nat_dir / "out.json").read_bytes()
    _require(ref_raw == rs_raw == nat_raw, "Origin-15 three-way outputs must match byte-for-byte")

    out = json.loads(rs_raw.decode("utf-8"))
    _require(out["setup_sha256"] == expected_sha)
    _require(
        out["cases"][0]
        == {
            "case": "q4/incoming_axis_memory",
            "total_paths": 108,
            "bins": [
                {"label": 0, "count": 24, "mass": "2/9"},
                {"label": 1, "count": 0, "mass": "0"},
                {"label": 2, "count": 72, "mass": "2/3"},
                {"label": 3, "count": 0, "mass": "0"},
                {"label": 4, "count": 12, "mass": "1/9"},
            ],
        }
    )
    _require(
        out["cases"][1]
        == {
            "case": "q4/immediate_reversal_control",
            "total_paths": 256,
            "bins": [
                {"label": 0, "count": 24, "mass": "3/32"},
                {"label": 1, "count": 0, "mass": "0"},
                {"label": 2, "count": 192, "mass": "3/4"},
                {"label": 3, "count": 0, "mass": "0"},
                {"label": 4, "count": 40, "mass": "5/32"},
            ],
        }
    )
    _require(
        out["q4_memory_adjacent_step_tv"]
        == [
            {"step": 4, "value": "25/432"},
            {"step": 10, "value": "871/314928"},
        ]
    )


def test_anti_cache_challenge_2x_carrier_durations(
    tmp_path: Path, native_parity_bin: Path, rust_markov_bin: Path
) -> None:
    """Challenge (b): 2x carrier durations (122, 274, 18) doubles current labels and quadruples variances across all 3 producers."""
    setup_obj = json.loads(CANONICAL_SHARED_SETUP_BYTES.decode("utf-8"))
    setup_obj["r07_current"]["duration_by_carrier"] = {
        "proton": 122,
        "neutron": 274,
        "electron": 18,
    }
    setup_bytes = (json.dumps(setup_obj, indent=2) + "\n").encode("utf-8")
    expected_sha = hashlib.sha256(setup_bytes).hexdigest()
    _require(expected_sha != CANONICAL_SETUP_SHA256)

    ref_dir = tmp_path / "c2_ref"
    rs_dir = tmp_path / "c2_rs"
    nat_dir = tmp_path / "c2_nat"
    for d in (ref_dir, rs_dir, nat_dir):
        d.mkdir()
        (d / "setup.json").write_bytes(setup_bytes)

    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "exact",
            "--contract",
            "aod.markov.fixture.v1",
            "--setup",
            str(ref_dir / "setup.json"),
            "--output",
            str(ref_dir / "out.json"),
        ],
        cwd=ref_dir,
        env=_python_env(include_repo=True),
        check=True,
        timeout=60,
    )
    subprocess.run(
        [
            str(rust_markov_bin),
            "exact",
            "--contract",
            "aod.markov.fixture.v1",
            "--setup",
            str(rs_dir / "setup.json"),
            "--output",
            str(rs_dir / "out.json"),
        ],
        cwd=rs_dir,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    subprocess.run(
        [
            str(native_parity_bin),
            "--setup",
            str(nat_dir / "setup.json"),
            "--output",
            str(nat_dir / "out.json"),
        ],
        cwd=nat_dir,
        env=_isolated_env(),
        check=True,
        timeout=60,
    )

    ref_raw = (ref_dir / "out.json").read_bytes()
    rs_raw = (rs_dir / "out.json").read_bytes()
    nat_raw = (nat_dir / "out.json").read_bytes()
    _require(ref_raw == rs_raw == nat_raw, "2x-duration three-way outputs must match byte-for-byte")

    out = json.loads(rs_raw.decode("utf-8"))
    _require(out["setup_sha256"] == expected_sha)
    by_case = {c["case"]: c for c in out["cases"]}
    _require(
        by_case["current/1H"]
        == {
            "case": "current/1H",
            "total_paths": 4,
            "bins": [
                {"label": -18, "count": 2, "mass": "1/2"},
                {"label": 18, "count": 2, "mass": "1/2"},
            ],
            "mean": "0",
            "variance": "324",
        }
    )
    _require(
        by_case["current/2H"]
        == {
            "case": "current/2H",
            "total_paths": 8,
            "bins": [
                {"label": -140, "count": 2, "mass": "1/4"},
                {"label": -104, "count": 2, "mass": "1/4"},
                {"label": 104, "count": 2, "mass": "1/4"},
                {"label": 140, "count": 2, "mass": "1/4"},
            ],
            "mean": "0",
            "variance": "15208",
        }
    )
    _require(
        by_case["current/3H"]
        == {
            "case": "current/3H",
            "total_paths": 16,
            "bins": [
                {"label": -414, "count": 2, "mass": "1/8"},
                {"label": -378, "count": 2, "mass": "1/8"},
                {"label": -170, "count": 2, "mass": "1/8"},
                {"label": -134, "count": 2, "mass": "1/8"},
                {"label": 134, "count": 2, "mass": "1/8"},
                {"label": 170, "count": 2, "mass": "1/8"},
                {"label": 378, "count": 2, "mass": "1/8"},
                {"label": 414, "count": 2, "mass": "1/8"},
            ],
            "mean": "0",
            "variance": "90284",
        }
    )


def test_full_state_within_shell_swap_caught_by_compare(
    tmp_path: Path, rust_markov_bin: Path
) -> None:
    """Prove markov_ref compare --require-full-states catches within-shell (vertex, incoming_axis) mass swaps
    even when all 5 projected Hamming shell bins [12, 0, 72, 0, 24]/108 remain identical.
    """
    setup_path = tmp_path / "setup.json"
    setup_path.write_bytes(CANONICAL_SHARED_SETUP_BYTES)

    rs_full_path = tmp_path / "rust_full.json"
    py_full_path = tmp_path / "py_full.json"
    rs_shell_only_path = tmp_path / "rust_shell_only.json"

    subprocess.run(
        [
            str(rust_markov_bin),
            "exact",
            "--setup",
            str(setup_path),
            "--include-full-states",
            "--output",
            str(rs_full_path),
        ],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "exact",
            "--setup",
            str(setup_path),
            "--include-full-states",
            "--output",
            str(py_full_path),
        ],
        cwd=tmp_path,
        env=_python_env(include_repo=True),
        check=True,
        timeout=60,
    )
    subprocess.run(
        [
            str(rust_markov_bin),
            "exact",
            "--setup",
            str(setup_path),
            "--output",
            str(rs_shell_only_path),
        ],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )

    _require(
        rs_full_path.read_bytes() == py_full_path.read_bytes(),
        "Full 64-state distributions from Rust and Python/SymPy must match byte-for-byte",
    )
    full_doc = json.loads(rs_full_path.read_text(encoding="utf-8"))
    mem_case = full_doc["cases"][0]
    _require(len(mem_case["full_states"]) == 64)
    _require(mem_case["reachable_states"] == 32)

    # Positive compare with --require-full-states passes.
    ok_rep = tmp_path / "cmp_ok.json"
    subprocess.run(
        [
            str(rust_markov_bin),
            "compare",
            "--left",
            str(rs_full_path),
            "--right",
            str(py_full_path),
            "--require-full-states",
            "--output",
            str(ok_rep),
        ],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    ok_doc = json.loads(ok_rep.read_text(encoding="utf-8"))
    _require(ok_doc["status"] == "PASS" and ok_doc["full_states_compared"] is True)

    # --require-full-states rejects records lacking full_states.
    missing_fs = subprocess.run(
        [
            str(rust_markov_bin),
            "compare",
            "--left",
            str(rs_full_path),
            "--right",
            str(rs_shell_only_path),
            "--require-full-states",
        ],
        cwd=tmp_path,
        env=_isolated_env(),
        capture_output=True,
        text=True,
        timeout=30,
    )
    _require(missing_fs.returncode != 0 and "lacks full_states" in missing_fs.stderr)

    # Swap mass between two distinct (vertex, incoming_axis) states in Hamming shell w = 2:
    # (vertex=3, incoming_axis=0) [count=2, mass="1/54"] <-> (vertex=3, incoming_axis=2) [count=4, mass="1/27"].
    swapped_doc = deepcopy(full_doc)
    fs_list = swapped_doc["cases"][0]["full_states"]
    idx_a = 4 * 3 + 0
    idx_b = 4 * 3 + 2
    _require(fs_list[idx_a]["shell"] == 2 and fs_list[idx_b]["shell"] == 2)
    _require(fs_list[idx_a]["count"] == 2 and fs_list[idx_b]["count"] == 4)
    fs_list[idx_a]["count"], fs_list[idx_b]["count"] = fs_list[idx_b]["count"], fs_list[idx_a]["count"]
    fs_list[idx_a]["mass"], fs_list[idx_b]["mass"] = fs_list[idx_b]["mass"], fs_list[idx_a]["mass"]

    # Confirm all 5 shell totals remain [12, 0, 72, 0, 24]/108!
    shell_sums = [0, 0, 0, 0, 0]
    for st in fs_list:
        shell_sums[st["shell"]] += st["count"]
    _require(shell_sums == [12, 0, 72, 0, 24])
    _require(swapped_doc["cases"][0]["bins"] == full_doc["cases"][0]["bins"])

    swapped_path = tmp_path / "swapped_w2.json"
    swapped_path.write_text(json.dumps(swapped_doc, indent=2) + "\n", encoding="utf-8")
    fail_rep = tmp_path / "cmp_swapped_report.json"

    swap_res = subprocess.run(
        [
            str(rust_markov_bin),
            "compare",
            "--left",
            str(rs_full_path),
            "--right",
            str(swapped_path),
            "--require-full-states",
            "--output",
            str(fail_rep),
        ],
        cwd=tmp_path,
        env=_isolated_env(),
        capture_output=True,
        text=True,
        timeout=30,
    )
    _require(swap_res.returncode != 0, "Within-shell full-state mass swap must be rejected")
    rep_doc = json.loads(fail_rep.read_text(encoding="utf-8"))
    _require(rep_doc["status"] == "FAIL")
    _require(rep_doc["full_states_compared"] is True)
    diff = rep_doc["first_difference"]
    _require(diff["case"] == "q4/incoming_axis_memory")
    _require(diff["scope"] == "full_state")
    _require(diff["label"] == "(vertex=3, incoming_axis=0)")
    _require(diff["shell"] == 2)
    _require(diff["left_count"] == 2 and diff["right_count"] == 4)
    _require(diff["left_mass"] == "1/54" and diff["right_mass"] == "1/27")
    _require(diff["shells_identical"] is True)


def test_fault_control_positive_q4_allowing_reversal_and_output_mutations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Altering positive Q4 solver to allow reversal fails at changed labeled bins 0, 2, 4."""
    expected = _expected_neutral_payload()
    monkeypatch.setattr(exact_v1, "_q4_positive_excludes_reversal", lambda: False)
    corrupted = markov.exact(CANONICAL_SHARED_SETUP_BYTES, contract="aod.markov.fixture.v1")

    changed_bins = [
        (exp_b["label"], exp_b["mass"], got_b["mass"])
        for exp_b, got_b in zip(
            expected["cases"][0]["bins"], corrupted["cases"][0]["bins"], strict=True
        )
        if exp_b != got_b
    ]
    _require(
        changed_bins == [(0, "1/9", "5/32"), (2, "2/3", "3/4"), (4, "2/9", "3/32")],
        f"unexpected changed bins under reversal fault injection: {changed_bins}",
    )

    spec_root = _find_spec_root()
    if spec_root is not None:
        checker = spec_root / "checks/check_reference_contract.py"
        bad_q4_file = tmp_path / "fault_q4_reversal.json"
        bad_q4_file.write_text(json.dumps(corrupted, indent=2) + "\n", encoding="utf-8")
        r_rev = subprocess.run(
            [sys.executable, "-B", str(checker), str(bad_q4_file)],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(r_rev.returncode != 0 and "$.cases[0]" in r_rev.stderr)

        bins_only = deepcopy(expected)
        bins_only["cases"][0]["bins"] = corrupted["cases"][0]["bins"]
        mutation_cases = [
            ("altered_positive_bins", bins_only, "$.cases[0].bins[0]"),
            (
                "permuted_bins",
                {
                    **deepcopy(expected),
                    "cases": [
                        {
                            **expected["cases"][0],
                            "bins": list(reversed(expected["cases"][0]["bins"])),
                        },
                        *deepcopy(expected["cases"][1:]),
                    ],
                },
                "$.cases[0].bins[0].label",
            ),
            (
                "dropped_bin",
                {
                    **deepcopy(expected),
                    "cases": [
                        *deepcopy(expected["cases"][:3]),
                        {**expected["cases"][3], "bins": expected["cases"][3]["bins"][1:]},
                        deepcopy(expected["cases"][4]),
                    ],
                },
                "$.cases[3].bins",
            ),
            (
                "wrong_isotope",
                {
                    **deepcopy(expected),
                    "cases": [
                        *deepcopy(expected["cases"][:4]),
                        {**deepcopy(expected["cases"][4]), "case": "current/4H"},
                    ],
                },
                "$.cases[4].case",
            ),
            (
                "malformed_rational",
                {
                    **deepcopy(expected),
                    "cases": [
                        {
                            **expected["cases"][0],
                            "bins": [
                                {**expected["cases"][0]["bins"][0], "mass": "2/18"},
                                *deepcopy(expected["cases"][0]["bins"][1:]),
                            ],
                        },
                        *deepcopy(expected["cases"][1:]),
                    ],
                },
                "$.cases[0].bins[0].mass",
            ),
            (
                "corrupted_digest",
                {**deepcopy(expected), "setup_sha256": "0" * 64},
                "$.setup_sha256",
            ),
            (
                "changed_tv",
                {
                    **deepcopy(expected),
                    "q4_memory_adjacent_step_tv": [
                        {"step": 4, "value": "25/432"},
                        {"step": 10, "value": "871/314927"},
                    ],
                },
                "$.q4_memory_adjacent_step_tv[1].value",
            ),
        ]
        for tag, payload_mut, expected_err_path in mutation_cases:
            p = tmp_path / f"mut_{tag}.json"
            p.write_text(json.dumps(payload_mut, indent=2) + "\n", encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-B", str(checker), str(p)],
                cwd=tmp_path,
                env=_isolated_env(),
                capture_output=True,
                text=True,
            )
            _require(
                res.returncode != 0 and expected_err_path in res.stderr,
                f"mutation {tag} was not rejected at {expected_err_path}: rc={res.returncode} stderr={res.stderr!r}",
            )


def test_strict_input_validation_and_output_preservation_on_failure(
    tmp_path: Path, rust_markov_bin: Path
) -> None:
    """Reject invalid inputs across Python API/CLI, Rust markov_ref, and native ELF without clobbering pre-existing --output."""
    base_obj = json.loads(CANONICAL_SHARED_SETUP_BYTES.decode("utf-8"))

    def make_bytes(mutator) -> bytes:
        cloned = deepcopy(base_obj)
        mutator(cloned)
        return json.dumps(cloned).encode("utf-8")

    bad_payloads: list[tuple[str, bytes, str]] = [
        ("invalid_utf8", b"\xff\xfe\x00", "aod.markov.fixture.v1"),
        ("invalid_json", b'{"r05_q4": [1, 2', "aod.markov.fixture.v1"),
        (
            "duplicate_key",
            CANONICAL_SHARED_SETUP_BYTES[:-2]
            + b',\n  "r05_q4": {}\n}\n',
            "aod.markov.fixture.v1",
        ),
        (
            "nan_constant",
            CANONICAL_SHARED_SETUP_BYTES.replace(b'"origin_vertex": 0', b'"origin_vertex": NaN'),
            "aod.markov.fixture.v1",
        ),
        (
            "float_duration",
            CANONICAL_SHARED_SETUP_BYTES.replace(b'"proton": 61', b'"proton": 61.0'),
            "aod.markov.fixture.v1",
        ),
        (
            "bool_as_int_vertex",
            CANONICAL_SHARED_SETUP_BYTES.replace(b'"origin_vertex": 0', b'"origin_vertex": false'),
            "aod.markov.fixture.v1",
        ),
        (
            "bool_as_int_duration",
            CANONICAL_SHARED_SETUP_BYTES.replace(b'"electron": 9', b'"electron": true'),
            "aod.markov.fixture.v1",
        ),
        ("bad_contract", CANONICAL_SHARED_SETUP_BYTES, "aod.markov.fixture.v2"),
        (
            "missing_field",
            make_bytes(lambda d: d["r05_q4"].pop("shell_order")),
            "aod.markov.fixture.v1",
        ),
        (
            "extra_field",
            make_bytes(lambda d: d["r07_current"].__setitem__("extra", 1)),
            "aod.markov.fixture.v1",
        ),
        (
            "unknown_law",
            make_bytes(lambda d: d["r05_q4"].__setitem__("path_law", "weighted drift")),
            "aod.markov.fixture.v1",
        ),
        (
            "positive_case_wrong_rule",
            make_bytes(
                lambda d: d["r05_q4"]["cases"].__setitem__(
                    "incoming_axis_memory", "allow immediate reversal"
                )
            ),
            "aod.markov.fixture.v1",
        ),
        (
            "permuted_shells",
            make_bytes(lambda d: d["r05_q4"].__setitem__("shell_order", [4, 3, 2, 1, 0])),
            "aod.markov.fixture.v1",
        ),
        (
            "invalid_axes",
            make_bytes(lambda d: d["r05_q4"].__setitem__("axes", [0, 1, 2, 4])),
            "aod.markov.fixture.v1",
        ),
        (
            "origin_out_of_range_high",
            make_bytes(lambda d: d["r05_q4"].__setitem__("origin_vertex", 16)),
            "aod.markov.fixture.v1",
        ),
        (
            "origin_out_of_range_neg",
            make_bytes(lambda d: d["r05_q4"].__setitem__("origin_vertex", -1)),
            "aod.markov.fixture.v1",
        ),
        (
            "zero_duration",
            make_bytes(lambda d: d["r07_current"]["duration_by_carrier"].__setitem__("electron", 0)),
            "aod.markov.fixture.v1",
        ),
        (
            "negative_duration",
            make_bytes(lambda d: d["r07_current"]["duration_by_carrier"].__setitem__("proton", -61)),
            "aod.markov.fixture.v1",
        ),
        (
            "negative_sign_mass",
            make_bytes(
                lambda d: d["r07_current"].__setitem__(
                    "sign_masses", {"-1": "-1/2", "+1": "3/2"}
                )
            ),
            "aod.markov.fixture.v1",
        ),
        (
            "unnormalized_sign_mass",
            make_bytes(
                lambda d: d["r07_current"].__setitem__(
                    "sign_masses", {"-1": "1/2", "+1": "1/3"}
                )
            ),
            "aod.markov.fixture.v1",
        ),
    ]

    sentinel = b'{"preserved_prior_output": true, "tag": "DO_NOT_CLOBBER"}\n'
    out_file = tmp_path / "protected_output.json"
    out_file.write_bytes(sentinel)

    for name, raw_setup, contract_id in bad_payloads:
        with pytest.raises(ValueError):
            markov.exact(raw_setup, contract=contract_id)

        bad_setup_path = tmp_path / f"bad_{name}.json"
        bad_setup_path.write_bytes(raw_setup)
        res = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "markov",
                "exact",
                "--contract",
                contract_id,
                "--setup",
                str(bad_setup_path),
                "--output",
                str(out_file),
            ],
            cwd=tmp_path,
            env=_python_env(include_repo=True),
            capture_output=True,
            text=True,
        )
        _require(res.returncode != 0, f"Python CLI unexpectedly succeeded on {name}")
        _require("markov error:" in res.stderr, f"missing Python stderr diagnostic on {name}")
        _require(out_file.read_bytes() == sentinel, f"Python clobbered output on {name}")

        rres = subprocess.run(
            [
                str(rust_markov_bin),
                "exact",
                "--contract",
                contract_id,
                "--setup",
                str(bad_setup_path),
                "--output",
                str(out_file),
            ],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(rres.returncode != 0, f"Rust CLI unexpectedly succeeded on {name}")
        _require("markov_ref error:" in rres.stderr, f"missing Rust stderr diagnostic on {name}")
        _require(out_file.read_bytes() == sentinel, f"Rust clobbered output on {name}")

    dec_bin = _find_dec_bin()
    if dec_bin is not None:
        native_bin = tmp_path / "native_guard_bin"
        subprocess.run(
            [
                str(dec_bin),
                "build",
                "-I",
                str(ROOT),
                "dec/examples/selfhost/07_markov_reference_parity.dec",
                "-o",
                str(native_bin),
            ],
            cwd=ROOT,
            check=True,
            timeout=180,
        )
        for name in ("invalid_utf8", "duplicate_key", "float_duration", "permuted_shells", "zero_duration"):
            bad_setup_path = tmp_path / f"bad_{name}.json"
            nres = subprocess.run(
                [str(native_bin), "--setup", str(bad_setup_path), "--output", str(out_file)],
                cwd=tmp_path,
                env=_isolated_env(),
                capture_output=True,
            )
            _require(nres.returncode != 0, f"native binary unexpectedly accepted {name}")
            _require(out_file.read_bytes() == sentinel, f"native binary clobbered output on {name}")


def test_empirical_kernel_estimation_leakage_rejection_and_undefined_rows(
    tmp_path: Path, rust_markov_bin: Path
) -> None:
    """Verify disjoint train/held-out transition estimation, leakage rejection, and undefined unvisited rows."""
    train = [
        {
            "history_id": "tr_run_01",
            "lineage_id": "lin_train_A",
            "window": [0, 6],
            "states": [0, 1, 2, 1, 0, 1, 2],
        },
        {
            "history_id": "tr_run_02",
            "lineage_id": "lin_train_B",
            "window": [0, 5],
            "states": [0, 1, 2, 3, 2, 1],
        },
    ]
    held_out = [
        {
            "history_id": "ho_run_01",
            "lineage_id": "lin_held_C",
            "window": [0, 5],
            "states": [0, 1, 2, 3, 4, 3],
        }
    ]

    report = estimate_kernel_and_evaluate(
        train,
        held_out,
        state_space=[0, 1, 2, 3, 4],
        projection="q4_hamming_shell",
    )
    _require(report["evidence_kind"] == EVIDENCE_KIND_EMPIRICAL)
    _require(report["smoothing"] == "none")
    rows = report["state_rows"]
    _require(rows["0"]["status"] == "supported" and rows["0"]["exposure_count"] == 3)
    _require(rows["0"]["transition_masses"] == {"1": "1"})
    # State "4" was never visited in training and MUST remain status="undefined" with empty {} masses.
    _require(rows["4"]["status"] == "undefined")
    _require(rows["4"]["exposure_count"] == 0)
    _require(rows["4"]["transition_counts"] == {})
    _require(rows["4"]["transition_masses"] == {})
    _require(report["held_out_evaluation"]["supported_transitions"] == 4)
    _require(report["held_out_evaluation"]["undefined_row_transitions"] == 1)
    _require(report["held_out_evaluation"]["encountered_undefined_states"] == ["4"])

    # Verify byte-identical empirical output from Rust `markov_ref estimate` & `validate-empirical`.
    emp_in = tmp_path / "emp_valid_in.json"
    emp_in.write_text(
        json.dumps(
            {
                "train_histories": train,
                "held_out_histories": held_out,
                "state_space": [0, 1, 2, 3, 4],
                "projection": "q4_hamming_shell",
            }
        ),
        encoding="utf-8",
    )
    rs_emp_out = tmp_path / "rs_emp_out.json"
    py_emp_out = tmp_path / "py_emp_out.json"
    subprocess.run(
        [str(rust_markov_bin), "estimate", "--input", str(emp_in), "--output", str(rs_emp_out)],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "estimate",
            "--setup",
            str(emp_in),
            "--output",
            str(py_emp_out),
        ],
        cwd=tmp_path,
        env=_python_env(include_repo=True),
        check=True,
        timeout=30,
    )
    _require(rs_emp_out.read_bytes() == py_emp_out.read_bytes(), "Rust and Python empirical outputs must match byte-for-byte")
    subprocess.run(
        [str(rust_markov_bin), "validate-empirical", str(rs_emp_out)],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )

    # Reject history_id leakage.
    with pytest.raises(ValueError, match="history_id leakage"):
        estimate_kernel_and_evaluate(train, [train[0]], state_space=[0, 1, 2, 3, 4])

    # Reject lineage_id leakage across distinct sub-windows of the same run/lineage.
    leaked_window = [
        {
            "history_id": "ho_leaked_window",
            "lineage_id": "lin_train_A",
            "window": [7, 10],
            "states": [2, 1, 0, 1],
        }
    ]
    with pytest.raises(ValueError, match="lineage_id leakage"):
        estimate_kernel_and_evaluate(train, leaked_window, state_space=[0, 1, 2, 3, 4])

    # Reject smoothing or manufactured unvisited rows.
    with pytest.raises(ValueError, match="smoothing"):
        estimate_kernel_and_evaluate(
            train, held_out, state_space=[0, 1, 2, 3, 4], smoothing="laplace"
        )
    with pytest.raises(ValueError, match="manufacture"):
        estimate_kernel_and_evaluate(
            train,
            held_out,
            state_space=[0, 1, 2, 3, 4],
            manufactured_rows={"4": {"3": "1"}},
        )

    for bad_zero_mass in ({"3": "1"}, {"3": "0"}):
        tampered = deepcopy(report)
        tampered["state_rows"]["4"]["transition_masses"] = bad_zero_mass
        with pytest.raises(ValueError):
            validate_estimated_kernel_record(tampered)
        bad_zero_file = tmp_path / "bad_zero_row.json"
        bad_zero_file.write_text(json.dumps(tampered), encoding="utf-8")
        r_bad = subprocess.run(
            [str(rust_markov_bin), "validate-empirical", str(bad_zero_file)],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(r_bad.returncode != 0)

    # Also verify CLI `estimate` subcommand preserves pre-existing output on leakage failure.
    sentinel = b'{"prior_empirical": "untouched"}\n'
    emp_out = tmp_path / "emp_out.json"
    emp_out.write_bytes(sentinel)
    bad_emp_in = tmp_path / "emp_leak.json"
    bad_emp_in.write_text(
        json.dumps(
            {
                "train_histories": train,
                "held_out_histories": leaked_window,
                "state_space": [0, 1, 2, 3, 4],
            }
        ),
        encoding="utf-8",
    )
    for cmd, env in (
        (
            [sys.executable, "-B", "-m", "markov", "estimate", "--setup", str(bad_emp_in), "--output", str(emp_out)],
            _python_env(include_repo=True),
        ),
        (
            [str(rust_markov_bin), "estimate", "--input", str(bad_emp_in), "--output", str(emp_out)],
            _isolated_env(),
        ),
    ):
        cli_leak = subprocess.run(cmd, cwd=tmp_path, env=env, capture_output=True, text=True)
        _require(cli_leak.returncode != 0 and "lineage_id leakage" in cli_leak.stderr)
        _require(emp_out.read_bytes() == sentinel)


def test_empirical_type_preserving_keys_and_reread_validation(
    tmp_path: Path, rust_markov_bin: Path
) -> None:
    """PR_REVIEW Finding 4: prevent composite delimiter collisions, int/str/bool aliasing, and negative/mismatched reread masses."""
    # 1. Delimiter collision: ["a,b", "c"] vs ["a", "b,c"] remain two distinct deterministic rows.
    delim_space = [["a,b", "c"], ["a", "b,c"], "succ_left", "succ_right"]
    delim_train = [
        {
            "history_id": "tr_delim_1",
            "states": [["a,b", "c"], "succ_left", ["a,b", "c"], "succ_left"],
        },
        {
            "history_id": "tr_delim_2",
            "states": [["a", "b,c"], "succ_right", ["a", "b,c"], "succ_right"],
        },
    ]
    delim_held = [
        {
            "history_id": "ho_delim",
            "states": [["a,b", "c"], "succ_left", ["a", "b,c"], "succ_right"],
        }
    ]
    delim_rec = estimate_kernel_and_evaluate(delim_train, delim_held, state_space=delim_space)
    _require(delim_rec["state_rows"]['["a,b","c"]']["transition_masses"] == {'"succ_left"': "1"})
    _require(delim_rec["state_rows"]['["a","b,c"]']["transition_masses"] == {'"succ_right"': "1"})

    delim_in = tmp_path / "delim_in.json"
    delim_out = tmp_path / "delim_out.json"
    delim_in.write_text(
        json.dumps(
            {
                "train_histories": delim_train,
                "held_out_histories": delim_held,
                "state_space": delim_space,
            }
        ),
        encoding="utf-8",
    )
    subprocess.run(
        [str(rust_markov_bin), "estimate", "--input", str(delim_in), "--output", str(delim_out)],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    _require(json.loads(delim_out.read_text(encoding="utf-8")) == delim_rec)

    # 2. int 1 vs str "1": rejected when "1" is not in state_space=[1, "end"]; distinct when both declared.
    base_train = [{"history_id": "train", "states": [1, "end", 1, 1]}]
    base_held = [{"history_id": "held", "states": [1, 1, "end"]}]
    valid_mixed = estimate_kernel_and_evaluate(base_train, base_held, state_space=[1, "end"])
    validate_estimated_kernel_record(valid_mixed)

    bad_str_train = [{"history_id": "train", "states": ["1", "end", 1, 1]}]
    with pytest.raises(ValueError, match="outside declared state_space"):
        estimate_kernel_and_evaluate(bad_str_train, base_held, state_space=[1, "end"])

    bad_str_in = tmp_path / "bad_str_in.json"
    bad_str_in.write_text(
        json.dumps(
            {
                "train_histories": bad_str_train,
                "held_out_histories": base_held,
                "state_space": [1, "end"],
            }
        ),
        encoding="utf-8",
    )
    r_str = subprocess.run(
        [str(rust_markov_bin), "estimate", "--input", str(bad_str_in)],
        cwd=tmp_path,
        env=_isolated_env(),
        capture_output=True,
        text=True,
    )
    _require(r_str.returncode != 0)

    both_int_str = estimate_kernel_and_evaluate(
        [{"history_id": "tr_is", "states": [1, "1", 1]}],
        [{"history_id": "ho_is", "states": ["1", 1]}],
        state_space=[1, "1"],
    )
    _require(set(both_int_str["state_rows"].keys()) == {"1", '"1"'})
    _require(both_int_str["state_rows"]["1"]["transition_masses"] == {'"1"': "1"})
    _require(both_int_str["state_rows"]['"1"']["transition_masses"] == {"1": "1"})

    # 3. bool True vs int 1: bool rejected unless declared in state_space; never collides with int 1.
    with pytest.raises(ValueError, match="boolean state"):
        estimate_kernel_and_evaluate(
            [{"history_id": "tr_b", "states": [True, 0]}],
            [{"history_id": "ho_b", "states": [0, 1]}],
            state_space=[0, 1],
        )
    with pytest.raises(ValueError, match="boolean state"):
        estimate_kernel_and_evaluate(
            [{"history_id": "tr_b2", "states": [True, False]}],
            [{"history_id": "ho_b2", "states": [False, True]}],
        )
    bool_rec = estimate_kernel_and_evaluate(
        [{"history_id": "tr_bok", "states": [True, 1, False, True]}],
        [{"history_id": "ho_bok", "states": [1, False]}],
        state_space=[True, False, 1],
    )
    _require(set(bool_rec["state_rows"].keys()) == {"true", "false", "1"})

    # Duplicate canonical state_space keys rejected (e.g. tuple vs list).
    with pytest.raises(ValueError, match="duplicate canonical state key"):
        estimate_kernel_and_evaluate(
            [{"history_id": "tr_dup", "states": [[1, 2], [1, 2]]}],
            [{"history_id": "ho_dup", "states": [[1, 2], [1, 2]]}],
            state_space=[[1, 2], (1, 2)],
        )

    # 4. Complete reread validation: negative mass with unit sum, count/mass disagreement,
    #    exposure mismatch, bool count, and undeclared target key.
    neg_mass_rec = deepcopy(valid_mixed)
    neg_mass_rec["state_rows"]["1"]["transition_masses"] = {"1": "-1", '"end"': "2"}

    wrong_ratio_rec = deepcopy(
        estimate_kernel_and_evaluate(
            [{"history_id": "tr_wr", "states": [0, 1, 0, 2, 0, 2, 1, 0, 2, 0]}],
            [{"history_id": "ho_wr", "states": [0, 1, 2]}],
            state_space=[0, 1, 2],
        )
    )
    # Exposure is 3 with counts {1: 1, 2: 2}, tamper masses to {"1": "1/2", "2": "1/2"} (valid probs summing to 1, wrong counts!).
    wrong_ratio_rec["state_rows"]["0"]["transition_masses"] = {"1": "1/2", "2": "1/2"}

    bad_exp_rec = deepcopy(valid_mixed)
    bad_exp_rec["state_rows"]["1"]["exposure_count"] = 5

    undeclared_dst_rec = deepcopy(valid_mixed)
    undeclared_dst_rec["state_rows"]["1"]["transition_counts"]["999"] = 1
    undeclared_dst_rec["state_rows"]["1"]["exposure_count"] = 3

    for tag, bad_rec in (
        ("negative_mass", neg_mass_rec),
        ("wrong_ratio", wrong_ratio_rec),
        ("bad_exposure", bad_exp_rec),
        ("undeclared_dst", undeclared_dst_rec),
    ):
        with pytest.raises(ValueError):
            validate_estimated_kernel_record(bad_rec)
        bad_f = tmp_path / f"reread_{tag}.json"
        bad_f.write_text(json.dumps(bad_rec), encoding="utf-8")
        py_v = subprocess.run(
            [sys.executable, "-B", "-m", "markov", "validate-empirical", str(bad_f)],
            cwd=tmp_path,
            env=_python_env(include_repo=True),
            capture_output=True,
            text=True,
        )
        rs_v = subprocess.run(
            [str(rust_markov_bin), "validate-empirical", str(bad_f)],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(py_v.returncode != 0 and rs_v.returncode != 0, f"reread {tag} was not rejected")

    bool_cnt_rec = deepcopy(valid_mixed)
    bool_cnt_rec["state_rows"]['"end"']["transition_counts"]["1"] = True
    with pytest.raises(ValueError, match="strict non-negative int"):
        validate_estimated_kernel_record(bool_cnt_rec)

    # 5. Split held_out_evaluation reread negative controls (Rust + Python CLI + Python API).
    split_base = estimate_kernel_and_evaluate(
        [{"history_id": "tr_ho_chk", "lineage_id": "lin_tr_ho", "states": [0, 1, 0, 2, 1, 2, 2, 0]}],
        [{"history_id": "ho_ho_chk", "lineage_id": "lin_ho_ho", "states": [0, 1, 2, 3, 2, 0]}],
        state_space=[0, 1, 2, 3],
    )
    validate_estimated_kernel_record(split_base)

    bad_tv_malformed = deepcopy(split_base)
    bad_tv_malformed["held_out_evaluation"]["per_state"]["0"]["tv_residual"] = "not_a_rational"

    bad_tv_wrong = deepcopy(split_base)
    bad_tv_wrong["held_out_evaluation"]["per_state"]["0"]["tv_residual"] = "1/15"

    bad_tv_unsupported = deepcopy(split_base)
    bad_tv_unsupported["held_out_evaluation"]["per_state"]["3"]["tv_residual"] = "0"

    bad_var_bound = deepcopy(split_base)
    bad_var_bound["held_out_evaluation"]["per_state"]["0"]["max_sampling_variance_bound"] = "1/99"

    bad_row_status_sup = deepcopy(split_base)
    bad_row_status_sup["held_out_evaluation"]["per_state"]["0"]["row_status"] = "undefined"

    bad_row_status_und = deepcopy(split_base)
    bad_row_status_und["held_out_evaluation"]["per_state"]["3"]["row_status"] = "supported"

    bad_ho_tc_outside = deepcopy(split_base)
    bad_ho_tc_outside["held_out_evaluation"]["per_state"]["0"]["held_out_transition_counts"] = {
        "OUTSIDE_STATE_SPACE": -999
    }

    bad_ho_tc_neg = deepcopy(split_base)
    bad_ho_tc_neg["held_out_evaluation"]["per_state"]["0"]["held_out_transition_counts"] = {
        "1": 2,
        "2": -1,
    }

    bad_ho_tc_sum = deepcopy(split_base)
    bad_ho_tc_sum["held_out_evaluation"]["per_state"]["0"]["held_out_transition_counts"] = {"1": 5}

    bad_brier_div0 = deepcopy(split_base)
    bad_brier_div0["held_out_evaluation"]["mean_brier_loss_supported"] = "-999/0"

    bad_brier_wrong = deepcopy(split_base)
    bad_brier_wrong["held_out_evaluation"]["mean_brier_loss_supported"] = "1/7"

    bad_brier_var_neg = deepcopy(split_base)
    bad_brier_var_neg["held_out_evaluation"]["brier_mean_variance_estimate"] = "-1/4"

    bad_brier_var_wrong = deepcopy(split_base)
    bad_brier_var_wrong["held_out_evaluation"]["brier_mean_variance_estimate"] = "1/7"

    for tag, bad_split in (
        ("ho_tv_malformed", bad_tv_malformed),
        ("ho_tv_wrong", bad_tv_wrong),
        ("ho_tv_unsupported", bad_tv_unsupported),
        ("ho_var_bound", bad_var_bound),
        ("ho_row_status_sup", bad_row_status_sup),
        ("ho_row_status_und", bad_row_status_und),
        ("ho_tc_outside", bad_ho_tc_outside),
        ("ho_tc_neg", bad_ho_tc_neg),
        ("ho_tc_sum", bad_ho_tc_sum),
        ("ho_brier_div0", bad_brier_div0),
        ("ho_brier_wrong", bad_brier_wrong),
        ("ho_brier_var_neg", bad_brier_var_neg),
        ("ho_brier_var_wrong", bad_brier_var_wrong),
    ):
        with pytest.raises(ValueError):
            validate_estimated_kernel_record(bad_split)
        bad_sf = tmp_path / f"reread_{tag}.json"
        bad_sf.write_text(json.dumps(bad_split), encoding="utf-8")
        py_sv = subprocess.run(
            [sys.executable, "-B", "-m", "markov", "validate-empirical", str(bad_sf)],
            cwd=tmp_path,
            env=_python_env(include_repo=True),
            capture_output=True,
            text=True,
        )
        rs_sv = subprocess.run(
            [str(rust_markov_bin), "validate-empirical", str(bad_sf)],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(
            py_sv.returncode != 0 and rs_sv.returncode != 0,
            f"split reread {tag} was not rejected (py={py_sv.returncode}, rs={rs_sv.returncode})",
        )


def test_rust_first_passage_and_q4_hitting_times(
    tmp_path: Path, rust_markov_bin: Path
) -> None:
    """Verify exact BigRational Gaussian elimination on multi-target chains, 16-state Q4 hitting times, and singular rejections."""
    # 1. Biased 4-state walk on {0, 1, 2, 3} with targets {0, 3}: p(right)=2/3, p(left)=1/3.
    #    Exact manual equations:
    #    h_1 = 1 + (2/3) h_2, h_2 = 1 + (1/3) h_1 => (7/9) h_1 = 5/3 => h_1 = 15/7, h_2 = 12/7.
    #    u_{1,3} = (2/3) u_{2,3}, u_{2,3} = 2/3 + (1/3) u_{1,3} => (7/9) u_{1,3} = 4/9 => u_{1,3} = 4/7, u_{2,3} = 6/7.
    biased_in = tmp_path / "fp_biased.json"
    biased_out = tmp_path / "fp_biased_out.json"
    biased_in.write_text(
        json.dumps(
            {
                "state_space": [0, 1, 2, 3],
                "target_states": [0, 3],
                "mode": "absorbing",
                "transitions": {
                    "0": {"0": "1"},
                    "1": {"0": "1/3", "2": "2/3"},
                    "2": {"1": "1/3", "3": "2/3"},
                    "3": {"3": "1"},
                },
            }
        ),
        encoding="utf-8",
    )
    subprocess.run(
        [str(rust_markov_bin), "first-passage", "--input", str(biased_in), "--output", str(biased_out)],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    b_doc = json.loads(biased_out.read_text(encoding="utf-8"))
    _require(b_doc["expected_hitting_times"] == {"0": "0", "1": "15/7", "2": "12/7", "3": "0"})
    _require(
        b_doc["hitting_probabilities"]
        == {
            "0": {"0": "1", "3": "0"},
            "1": {"0": "3/7", "3": "4/7"},
            "2": {"0": "1/7", "3": "6/7"},
            "3": {"0": "0", "3": "1"},
        }
    )

    # 2. Full 16-state unrestricted Q4 walk hitting target vertex 15 (15x15 exact BigRational solve).
    q4_transitions = {}
    for v in range(16):
        q4_transitions[str(v)] = {str(v ^ (1 << ax)): "1/4" for ax in range(4)}
    q4_fp_in = tmp_path / "fp_q4.json"
    q4_fp_out = tmp_path / "fp_q4_out.json"
    q4_fp_in.write_text(
        json.dumps(
            {
                "state_space": list(range(16)),
                "target_states": [15],
                "transitions": q4_transitions,
            }
        ),
        encoding="utf-8",
    )
    subprocess.run(
        [str(rust_markov_bin), "first-passage", "--input", str(q4_fp_in), "--output", str(q4_fp_out)],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    q4_doc = json.loads(q4_fp_out.read_text(encoding="utf-8"))
    ht = q4_doc["expected_hitting_times"]
    _require(ht["0"] == "64/3" and ht["1"] == "61/3" and ht["3"] == "56/3" and ht["7"] == "15" and ht["15"] == "0")
    _require(all(v == "1" for v in q4_doc["total_absorption_probabilities"].values()))

    # 3. Reject singular (I - Q) (disconnected trap at state 2) and non-absorbing leaky target in absorbing mode.
    sentinel = b'{"untouched": true}\n'
    prot_out = tmp_path / "fp_protected.json"
    prot_out.write_bytes(sentinel)

    singular_in = tmp_path / "fp_singular.json"
    singular_in.write_text(
        json.dumps(
            {
                "state_space": [0, 1, 2],
                "target_states": [0],
                "transitions": {
                    "0": {"0": "1"},
                    "1": {"0": "1/2", "2": "1/2"},
                    "2": {"2": "1"},
                },
            }
        ),
        encoding="utf-8",
    )
    leaky_in = tmp_path / "fp_leaky.json"
    leaky_in.write_text(
        json.dumps(
            {
                "state_space": [0, 1],
                "target_states": [0],
                "mode": "absorbing",
                "transitions": {
                    "0": {"0": "1/2", "1": "1/2"},
                    "1": {"0": "1"},
                },
            }
        ),
        encoding="utf-8",
    )
    for bad_fp in (singular_in, leaky_in):
        r_fp = subprocess.run(
            [str(rust_markov_bin), "first-passage", "--input", str(bad_fp), "--output", str(prot_out)],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(r_fp.returncode != 0)
        _require(prot_out.read_bytes() == sentinel)


def test_rust_ternary_boundary_and_machian_flux_controls(
    tmp_path: Path, rust_markov_bin: Path
) -> None:
    """Verify Q4 ternary boundary readout, cut-2/bit-0 symmetry controls, shell TV 37/288, and 2-state flux falsifier."""
    tb_out = tmp_path / "ternary_default.json"
    subprocess.run(
        [str(rust_markov_bin), "ternary-boundary", "--output", str(tb_out)],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    tb = json.loads(tb_out.read_text(encoding="utf-8"))

    tr = tb["trace_readout"]
    _require(tr["vertices"] == [0, 1, 9, 13, 12])
    _require(tr["axes"] == [0, 3, 2, 0])
    _require(tr["boundary_trits"] == [1, 0, 0, -1])
    _require(tr["counts_neg_zero_pos"] == [1, 2, 1])
    _require(tr["reversed_normal_trits"] == [-1, 0, 0, 1])
    # Projected zeros at cuts 2 and 3 retain distinct underlying move axes 3 and 2.
    zero_axes = [ev["move_axis"] for ev in tr["step_events"] if ev["boundary_trit"] == 0]
    _require(zero_axes == [3, 2])

    sym = tb["exact_symmetry_controls"]
    _require(sym["cut2_axis_all_paths"]["counts"] == [27, 27, 27, 27] and sym["cut2_axis_all_paths"]["total"] == 108)
    _require(
        sym["cut2_axis_given_incoming_axis_0"]["counts"] == [0, 9, 9, 9]
        and sym["cut2_axis_given_incoming_axis_0"]["total"] == 27
    )
    _require(
        sym["four_cut_boundary_from_vertex_0"]["counts_neg_zero_pos"] == [24, 324, 84]
        and sym["four_cut_boundary_from_vertex_0"]["total"] == 432
    )
    _require(
        sym["four_cut_boundary_from_vertex_0"]["reversed_normal_counts_neg_zero_pos"] == [84, 324, 24]
    )
    _require(
        sym["four_cut_boundary_bit0_symmetrized"]["counts_neg_zero_pos"] == [108, 648, 108]
        and sym["four_cut_boundary_bit0_symmetrized"]["total"] == 864
    )

    sh_cmp = tb["cut4_shell_comparison"]
    _require(sh_cmp["remembered"]["counts"] == [12, 0, 72, 0, 24] and sh_cmp["remembered"]["total"] == 108)
    _require(sh_cmp["unrestricted"]["counts"] == [40, 0, 192, 0, 24] and sh_cmp["unrestricted"]["total"] == 256)
    _require(sh_cmp["total_variation_distance"] == "37/288")

    flux = tb["two_state_uniform_kernel_swap"]
    _require(flux["kernel_invariant_under_swap"] is True)
    asym = flux["asymmetric_preparation_1_0"]
    _require(asym["flux_01_before_swap"] == "1/2" and asym["flux_01_after_swap"] == "-1/2")
    _require(asym["flux_invariant_under_swap"] is False)
    sym_p = flux["symmetric_preparation_half_half"]
    _require(sym_p["flux_01_before_swap"] == "0" and sym_p["flux_01_after_swap"] == "0")
    _require(sym_p["flux_invariant_under_swap"] is True)

    # Also test --trace-file with valid native trace and reject tampered immediate-reversal trace.
    valid_trace = tmp_path / "trace_valid.txt"
    valid_trace.write_text("0\n-1\n1\n0\n9\n3\n13\n2\n12\n0\n", encoding="utf-8")
    tb_file_out = tmp_path / "ternary_trace_file.json"
    subprocess.run(
        [
            str(rust_markov_bin),
            "ternary-boundary",
            "--trace-file",
            str(valid_trace),
            "--output",
            str(tb_file_out),
        ],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=30,
    )
    tb_f = json.loads(tb_file_out.read_text(encoding="utf-8"))
    _require(tb_f["trace_readout"]["summary"] == "seed-7 vertices [0, 1, 9, 13, 12]; boundary trits [1, 0, 0, -1]; counts [1, 2, 1]")

    bad_trace = tmp_path / "trace_reversal.txt"
    bad_trace.write_text("0\n-1\n1\n0\n0\n0\n8\n3\n12\n2\n", encoding="utf-8")
    bad_tr_res = subprocess.run(
        [str(rust_markov_bin), "ternary-boundary", "--trace-file", str(bad_trace)],
        cwd=tmp_path,
        env=_isolated_env(),
        capture_output=True,
        text=True,
    )
    _require(bad_tr_res.returncode != 0 and "immediate reversal" in bad_tr_res.stderr)


def test_dec_engine_18_sectors_with_rebound_canonical_hashes(tmp_path: Path) -> None:
    """Verify self-hosted dec-engine passes all 18 sectors + 60 vectors in a disposable workspace."""
    dec_bin = _find_dec_bin()
    if dec_bin is None:
        pytest.skip("Self-hosted dec binary not prebuilt in local environment")

    eng_bin = tmp_path / "dec-engine"
    subprocess.run(
        [str(dec_bin), "build", "-I", str(ROOT), "dec/engine/cli.dec", "-o", str(eng_bin)],
        cwd=ROOT,
        check=True,
        timeout=180,
    )

    ws = tmp_path / "ws_rebound"
    ws.mkdir()
    cb_rel = "contracts/scientific/CANONICAL_BINDINGS.json"
    cb_data = json.loads((ROOT / cb_rel).read_text(encoding="utf-8"))
    for touched_rel in ("scripts/build_release_bundle.py", "tests/test_ci_release_builder.py"):
        cb_data["frozen_sha256"][touched_rel] = hashlib.sha256(
            (ROOT / touched_rel).read_bytes()
        ).hexdigest()
    cb_bytes = (json.dumps(cb_data, indent=2) + "\n").encode("utf-8")

    for entry in ROOT.iterdir():
        if entry.name in (".git", "_build"):
            continue
        if entry.name == "contracts":
            (ws / "contracts" / "scientific").mkdir(parents=True)
            for csub in (ROOT / "contracts").iterdir():
                if csub.name != "scientific":
                    (ws / "contracts" / csub.name).symlink_to(csub)
            for sfile in (ROOT / "contracts" / "scientific").iterdir():
                rel = f"contracts/scientific/{sfile.name}"
                if rel == cb_rel:
                    (ws / rel).write_bytes(cb_bytes)
                else:
                    (ws / rel).symlink_to(sfile)
        else:
            (ws / entry.name).symlink_to(entry)

    rep_path = tmp_path / "engine_report.json"
    subprocess.run(
        [
            str(eng_bin),
            "--verify-all",
            "--verify-vectors",
            "--check-zero-float",
            "--report",
            str(rep_path),
        ],
        cwd=ws,
        check=True,
        timeout=180,
    )
    report = json.loads(rep_path.read_text(encoding="utf-8"))
    _require(report["sector_count"] == 18)
    _require(report["outcomes_summary"] == {"FAIL": 0, "PASS": 18, "total_executed": 18})
    _require(report["vectors_verification"]["passed_vectors"] == 60)
    _require(report["vectors_verification"]["failed_vectors"] == 0)


def test_q4_64_state_dp_window_42_and_single_run_reread_hardening(
    tmp_path: Path, rust_markov_bin: Path
) -> None:
    """Verify exact 64-state Q4 DP completes window [0, 42] in < 2000 ms with sum == 1 and single-run reread negative controls."""
    from fractions import Fraction
    import time

    base_setup = json.loads(CANONICAL_SHARED_SETUP_BYTES.decode("utf-8"))
    setup_42 = deepcopy(base_setup)
    setup_42["r05_q4"]["window_steps"] = [0, 42]
    setup_42_bytes = (json.dumps(setup_42, indent=2) + "\n").encode("utf-8")

    t0 = time.perf_counter()
    py_doc = markov.exact(setup_42_bytes, contract="aod.markov.full_state.v1")
    py_ms = (time.perf_counter() - t0) * 1000.0
    _require(py_ms < 2000.0, f"Python 64-state Q4 DP [0, 42] took {py_ms:.2f} ms (>= 2000 ms)")

    setup_42_path = tmp_path / "setup_42.json"
    rs_42_out = tmp_path / "rs_42.json"
    py_42_out = tmp_path / "py_42.json"
    setup_42_path.write_bytes(setup_42_bytes)

    t1 = time.perf_counter()
    subprocess.run(
        [
            str(rust_markov_bin),
            "exact",
            "--contract",
            "aod.markov.full_state.v1",
            "--setup",
            str(setup_42_path),
            "--output",
            str(rs_42_out),
        ],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=10,
    )
    rs_ms = (time.perf_counter() - t1) * 1000.0
    _require(rs_ms < 2000.0, f"Rust 64-state Q4 DP [0, 42] took {rs_ms:.2f} ms (>= 2000 ms)")

    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "exact",
            "--contract",
            "aod.markov.full_state.v1",
            "--setup",
            str(setup_42_path),
            "--output",
            str(py_42_out),
        ],
        cwd=tmp_path,
        env=_python_env(include_repo=True),
        check=True,
        timeout=30,
    )
    _require(
        rs_42_out.read_bytes() == py_42_out.read_bytes(),
        "Rust and Python 64-state Q4 DP [0, 42] outputs must match byte-for-byte",
    )

    q4_mem = py_doc["cases"][0]
    q4_ctl = py_doc["cases"][1]
    _require(q4_mem["total_paths"] == 4 * (3**41))
    _require(q4_ctl["total_paths"] == 4**42)
    for case_rec in (q4_mem, q4_ctl):
        full_sum = sum((Fraction(st["mass"]) for st in case_rec["full_states"]), Fraction(0, 1))
        bin_sum = sum((Fraction(b["mass"]) for b in case_rec["bins"]), Fraction(0, 1))
        _require(full_sum == Fraction(1, 1), f"full_states rational sum != 1: {full_sum}")
        _require(bin_sum == Fraction(1, 1), f"bins rational sum != 1: {bin_sum}")

    # Single-run empirical reread validation hardening & BigUint sample-variance denominator.
    large_n = (1 << 33) + 7
    expected_denom = large_n * (large_n - 1)
    _require(expected_denom == 73786976406507356202 and expected_denom > (1 << 64) - 1)
    _require(sample_variance_denominator(large_n) == expected_denom)

    valid_single = {
        "contract": "aod.markov.empirical.v1",
        "evidence_kind": "trace_estimated_kernel",
        "smoothing": "none",
        "run_id": "mc_q4_single_01",
        "steps": 4,
        "trajectories": 10,
        "total_transitions": 40,
        "sample_variance_denominator": 90,
        "held_out_evaluation": False,
        "state_space": ["0", "1"],
        "state_rows": {
            "0": {
                "state": "0",
                "status": "supported",
                "exposure_count": 25,
                "transition_counts": {"0": 10, "1": 15},
                "transition_masses": {"0": "2/5", "1": "3/5"},
            },
            "1": {
                "state": "1",
                "status": "supported",
                "exposure_count": 15,
                "transition_counts": {"0": 15},
                "transition_masses": {"0": "1"},
            },
        },
    }
    validate_estimated_kernel_record(valid_single)
    valid_single_f = tmp_path / "valid_single.json"
    valid_single_f.write_text(json.dumps(valid_single), encoding="utf-8")
    subprocess.run(
        [str(rust_markov_bin), "validate-empirical", str(valid_single_f)],
        cwd=tmp_path,
        env=_isolated_env(),
        check=True,
        timeout=10,
    )

    bad_prod = deepcopy(valid_single)
    bad_prod["total_transitions"] = 39

    wrap_spoof = {
        "contract": "aod.markov.empirical.v1",
        "evidence_kind": "trace_estimated_kernel",
        "smoothing": "none",
        "run_id": "mc_wrap_spoof",
        "steps": 1 << 32,
        "trajectories": (1 << 32) + 1,
        "total_transitions": 1 << 32,
        "held_out_evaluation": False,
        "state_space": ["0"],
        "state_rows": {
            "0": {
                "state": "0",
                "status": "supported",
                "exposure_count": 1 << 32,
                "transition_counts": {"0": 1 << 32},
                "transition_masses": {"0": "1"},
            }
        },
    }

    bad_ho = deepcopy(valid_single)
    bad_ho["held_out_evaluation"] = True

    bad_rid = deepcopy(valid_single)
    bad_rid["run_id"] = "   "

    bad_var_denom = {
        "contract": "aod.markov.empirical.v1",
        "evidence_kind": "trace_estimated_kernel",
        "smoothing": "none",
        "run_id": "mc_large_var_bad",
        "steps": 1,
        "trajectories": large_n,
        "total_transitions": large_n,
        "sample_variance_denominator": expected_denom - 1,
        "held_out_evaluation": False,
        "state_space": ["0"],
        "state_rows": {
            "0": {
                "state": "0",
                "status": "supported",
                "exposure_count": large_n,
                "transition_counts": {"0": large_n},
                "transition_masses": {"0": "1"},
            }
        },
    }

    for tag, bad_doc in (
        ("bad_prod", bad_prod),
        ("wrap_spoof", wrap_spoof),
        ("bad_ho", bad_ho),
        ("bad_rid", bad_rid),
        ("bad_var_denom", bad_var_denom),
    ):
        with pytest.raises(ValueError):
            validate_estimated_kernel_record(bad_doc)
        bad_p = tmp_path / f"single_{tag}.json"
        bad_p.write_text(json.dumps(bad_doc), encoding="utf-8")
        py_res = subprocess.run(
            [sys.executable, "-B", "-m", "markov", "validate-empirical", str(bad_p)],
            cwd=tmp_path,
            env=_python_env(include_repo=True),
            capture_output=True,
            text=True,
        )
        rs_res = subprocess.run(
            [str(rust_markov_bin), "validate-empirical", str(bad_p)],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(py_res.returncode != 0 and rs_res.returncode != 0, f"failed to reject {tag}")


def test_full_state_v1_noncanonical_rust_python_parity_and_fixture_v1_rejection(
    tmp_path: Path, rust_markov_bin: Path
) -> None:
    """Verify Rust markov_ref and Python markov achieve byte-identical parity on non-canonical
    aod.markov.full_state.v1 setups while aod.markov.fixture.v1 rejects them fail-closed.
    """
    from fractions import Fraction

    base_obj = json.loads(CANONICAL_SHARED_SETUP_BYTES.decode("utf-8"))

    def make_setup(mutator) -> bytes:
        cloned = deepcopy(base_obj)
        mutator(cloned)
        return (json.dumps(cloned, indent=2) + "\n").encode("utf-8")

    non_equiprobable_bytes = make_setup(
        lambda d: d["r07_current"].__setitem__("sign_masses", {"-1": "1/3", "+1": "2/3"})
    )
    subset_axes_bytes = make_setup(
        lambda d: d["r05_q4"].__setitem__("axes", [0, 1, 2])
    )
    permuted_shells_bytes = make_setup(
        lambda d: d["r05_q4"].__setitem__("shell_order", [4, 3, 2, 1, 0])
    )

    def _mutate_subset_ring(d: dict) -> None:
        d["r07_current"]["duration_by_carrier"] = {"proton": 61, "electron": 9}
        d["r07_current"]["rings"] = {"1H": ["proton", "electron"]}

    subset_rings_bytes = make_setup(_mutate_subset_ring)

    def _mutate_combined(d: dict) -> None:
        d["r05_q4"]["axes"] = [0, 1, 2]
        d["r05_q4"]["shell_order"] = [4, 3, 2, 1, 0]
        d["r07_current"]["sign_masses"] = {"-1": "1/3", "+1": "2/3"}
        d["r07_current"]["duration_by_carrier"] = {"proton": 61, "electron": 9}
        d["r07_current"]["rings"] = {
            "ring_beta": ["proton", "electron", "proton"],
            "ring_alpha": ["proton", "electron"],
        }

    combined_bytes = make_setup(_mutate_combined)

    four_required_cases: list[tuple[str, bytes]] = [
        ("non_equiprobable_sign_masses", non_equiprobable_bytes),
        ("subset_axes_0_1_2", subset_axes_bytes),
        ("permuted_shell_order_4_3_2_1_0", permuted_shells_bytes),
        ("subset_rings_1H", subset_rings_bytes),
    ]

    parsed_docs: dict[str, dict] = {}
    for tag, setup_bytes in [*four_required_cases, ("combined_noncanonical", combined_bytes)]:
        case_dir = tmp_path / f"fs_{tag}"
        case_dir.mkdir()
        setup_path = case_dir / "setup.json"
        rs_out = case_dir / "rust.json"
        py_out = case_dir / "python.json"
        cmp_out = case_dir / "compare.json"
        setup_path.write_bytes(setup_bytes)

        rs_run = subprocess.run(
            [
                str(rust_markov_bin),
                "exact",
                "--contract",
                "aod.markov.full_state.v1",
                "--setup",
                str(setup_path),
                "--output",
                str(rs_out),
            ],
            cwd=case_dir,
            env=_isolated_env(),
            capture_output=True,
            text=True,
            timeout=30,
        )
        _require(
            rs_run.returncode == 0,
            f"Rust markov_ref failed on full_state.v1 {tag}: {rs_run.stderr!r}",
        )

        py_run = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "markov",
                "exact",
                "--contract",
                "aod.markov.full_state.v1",
                "--setup",
                str(setup_path),
                "--output",
                str(py_out),
            ],
            cwd=case_dir,
            env=_python_env(include_repo=True),
            capture_output=True,
            text=True,
            timeout=60,
        )
        _require(
            py_run.returncode == 0,
            f"Python markov CLI failed on full_state.v1 {tag}: {py_run.stderr!r}",
        )

        rs_raw = rs_out.read_bytes()
        py_raw = py_out.read_bytes()
        _require(
            rs_raw == py_raw,
            f"Rust and Python full_state.v1 outputs differed on {tag}",
        )

        doc = json.loads(rs_raw.decode("utf-8"))
        api_doc = markov.exact(setup_bytes, contract="aod.markov.full_state.v1")
        _require(api_doc == doc, f"Python API and CLI/Rust outputs differed on {tag}")
        _require(doc["contract"] == "aod.markov.full_state.v1")
        _require(doc["setup_sha256"] == hashlib.sha256(setup_bytes).hexdigest())
        parsed_docs[tag] = doc

        for case_rec in doc["cases"]:
            bin_sum = sum((Fraction(b["mass"]) for b in case_rec["bins"]), Fraction(0, 1))
            _require(bin_sum == Fraction(1, 1), f"{tag}/{case_rec['case']}: bin masses sum != 1")
            if case_rec["case"].startswith("q4/"):
                full_sum = sum(
                    (Fraction(st["mass"]) for st in case_rec["full_states"]),
                    Fraction(0, 1),
                )
                _require(
                    full_sum == Fraction(1, 1),
                    f"{tag}/{case_rec['case']}: full_states masses sum != 1",
                )

        subprocess.run(
            [
                str(rust_markov_bin),
                "compare",
                "--left",
                str(rs_out),
                "--right",
                str(py_out),
                "--require-full-states",
                "--output",
                str(cmp_out),
            ],
            cwd=case_dir,
            env=_isolated_env(),
            check=True,
            timeout=30,
        )
        cmp_doc = json.loads(cmp_out.read_text(encoding="utf-8"))
        _require(cmp_doc["status"] == "PASS" and cmp_doc["full_states_compared"] is True)
        _require(cmp_doc["first_difference"] is None)

    # Check specific exact analytical properties of the 4 mutations + combined case.
    neq_1h = {c["case"]: c for c in parsed_docs["non_equiprobable_sign_masses"]["cases"]}[
        "current/1H"
    ]
    _require(
        neq_1h
        == {
            "case": "current/1H",
            "total_paths": 4,
            "bins": [
                {"label": -9, "count": 2, "mass": "2/3"},
                {"label": 9, "count": 2, "mass": "1/3"},
            ],
            "mean": "-3",
            "variance": "72",
        }
    )

    sub_ax_mem = parsed_docs["subset_axes_0_1_2"]["cases"][0]
    sub_ax_ctl = parsed_docs["subset_axes_0_1_2"]["cases"][1]
    _require(sub_ax_mem["total_paths"] == 24 and sub_ax_ctl["total_paths"] == 81)
    for st in sub_ax_mem["full_states"] + sub_ax_ctl["full_states"]:
        if st["incoming_axis"] == 3 or ((st["vertex"] >> 3) & 1) == 1:
            _require(st["count"] == 0 and st["mass"] == "0")

    perm_mem = parsed_docs["permuted_shell_order_4_3_2_1_0"]["cases"][0]
    perm_ctl = parsed_docs["permuted_shell_order_4_3_2_1_0"]["cases"][1]
    _require([b["label"] for b in perm_mem["bins"]] == [4, 3, 2, 1, 0])
    _require([b["count"] for b in perm_mem["bins"]] == [24, 0, 72, 0, 12])
    _require([b["count"] for b in perm_ctl["bins"]] == [24, 0, 192, 0, 40])
    _require(
        parsed_docs["permuted_shell_order_4_3_2_1_0"]["q4_memory_adjacent_step_tv"]
        == [
            {"step": 4, "value": "25/432"},
            {"step": 10, "value": "871/314928"},
        ]
    )

    sub_ring_cases = [c["case"] for c in parsed_docs["subset_rings_1H"]["cases"]]
    _require(
        sub_ring_cases
        == ["q4/incoming_axis_memory", "q4/immediate_reversal_control", "current/1H"]
    )
    _require(parsed_docs["subset_rings_1H"]["cases"][2]["variance"] == "81")

    comb_cases = [c["case"] for c in parsed_docs["combined_noncanonical"]["cases"]]
    _require(
        comb_cases
        == [
            "q4/incoming_axis_memory",
            "q4/immediate_reversal_control",
            "current/ring_alpha",
            "current/ring_beta",
        ]
    )

    # Verify aod.markov.fixture.v1 STILL rejects all 4 non-canonical mutations fail-closed
    # in BOTH Rust and Python without clobbering pre-existing output.
    sentinel = b'{"fixture_v1_guard": "DO_NOT_CLOBBER"}\n'
    prot_out = tmp_path / "protected_fixture_v1.json"
    prot_out.write_bytes(sentinel)

    for tag, setup_bytes in four_required_cases:
        with pytest.raises(ValueError):
            markov.exact(setup_bytes, contract="aod.markov.fixture.v1")

        setup_p = tmp_path / f"rej_v1_{tag}.json"
        setup_p.write_bytes(setup_bytes)

        py_rej = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "markov",
                "exact",
                "--contract",
                "aod.markov.fixture.v1",
                "--setup",
                str(setup_p),
                "--output",
                str(prot_out),
            ],
            cwd=tmp_path,
            env=_python_env(include_repo=True),
            capture_output=True,
            text=True,
        )
        _require(py_rej.returncode != 0, f"Python fixture.v1 unexpectedly accepted {tag}")
        _require("markov error:" in py_rej.stderr)
        _require(prot_out.read_bytes() == sentinel)

        rs_rej = subprocess.run(
            [
                str(rust_markov_bin),
                "exact",
                "--contract",
                "aod.markov.fixture.v1",
                "--setup",
                str(setup_p),
                "--output",
                str(prot_out),
            ],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(rs_rej.returncode != 0, f"Rust fixture.v1 unexpectedly accepted {tag}")
        _require("markov_ref error:" in rs_rej.stderr)
        _require(prot_out.read_bytes() == sentinel)

    # Also verify structural full_state.v1 domain violations fail-closed in BOTH Rust and Python.
    invalid_full_state_cases: list[tuple[str, bytes]] = [
        ("axes_fewer_than_2", make_setup(lambda d: d["r05_q4"].__setitem__("axes", [0]))),
        ("axes_duplicate", make_setup(lambda d: d["r05_q4"].__setitem__("axes", [0, 1, 1]))),
        ("axes_out_of_range", make_setup(lambda d: d["r05_q4"].__setitem__("axes", [0, 4]))),
        (
            "shells_duplicate",
            make_setup(lambda d: d["r05_q4"].__setitem__("shell_order", [0, 1, 2, 3, 3])),
        ),
        (
            "shells_short",
            make_setup(lambda d: d["r05_q4"].__setitem__("shell_order", [0, 1, 2, 3])),
        ),
        (
            "durations_empty",
            make_setup(lambda d: d["r07_current"].__setitem__("duration_by_carrier", {})),
        ),
        (
            "rings_empty",
            make_setup(lambda d: d["r07_current"].__setitem__("rings", {})),
        ),
        (
            "ring_single_carrier",
            make_setup(lambda d: d["r07_current"].__setitem__("rings", {"1H": ["proton"]})),
        ),
        (
            "ring_exceeds_20_carriers",
            make_setup(lambda d: d["r07_current"].__setitem__("rings", {"big": ["proton"] * 21})),
        ),
    ]
    for tag, bad_bytes in invalid_full_state_cases:
        with pytest.raises(ValueError):
            markov.exact(bad_bytes, contract="aod.markov.full_state.v1")
        bad_p = tmp_path / f"bad_fs_{tag}.json"
        bad_p.write_bytes(bad_bytes)
        py_bad = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "markov",
                "exact",
                "--contract",
                "aod.markov.full_state.v1",
                "--setup",
                str(bad_p),
                "--output",
                str(prot_out),
            ],
            cwd=tmp_path,
            env=_python_env(include_repo=True),
            capture_output=True,
            text=True,
        )
        rs_bad = subprocess.run(
            [
                str(rust_markov_bin),
                "exact",
                "--contract",
                "aod.markov.full_state.v1",
                "--setup",
                str(bad_p),
                "--output",
                str(prot_out),
            ],
            cwd=tmp_path,
            env=_isolated_env(),
            capture_output=True,
            text=True,
        )
        _require(
            py_bad.returncode != 0 and rs_bad.returncode != 0,
            f"full_state.v1 failed to reject {tag} (py={py_bad.returncode}, rs={rs_bad.returncode})",
        )
        _require(prot_out.read_bytes() == sentinel)

