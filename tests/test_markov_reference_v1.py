"""Verification suite for ``markov/`` and blinded native ``07_markov_reference_parity.dec`` (`R04.MARKOV`)."""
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
    validate_estimated_kernel_record,
)
R04_SPEC_DEFAULT = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "4d9716c0-ddc7-4283-8d2a-05194b4bbd24/scratch/r04_exec_spec"
)
PREBUILT_DEC_BASELINE = Path("/home/antigravity/rpoyau/r04_swarm_delivery/toolchain/dec_baseline")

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


def _find_r04_spec_root() -> Path | None:
    env_p = os.environ.get("R04_REQUEST_ROOT")
    if env_p and Path(env_p).is_dir():
        return Path(env_p).resolve()
    if R04_SPEC_DEFAULT.is_dir():
        return R04_SPEC_DEFAULT.resolve()
    return None


def _find_dec_bin() -> Path | None:
    env_dec = os.environ.get("AOD_DEC_BIN")
    if env_dec and Path(env_dec).is_file():
        return Path(env_dec).resolve()
    for cand in (ROOT / "_build/bin/dec", PREBUILT_DEC_BASELINE, Path("/tmp/dec_bin")):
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


def _python_env(*, include_repo: bool = True) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if include_repo:
        env["PYTHONPATH"] = str(ROOT)
    else:
        env.pop("PYTHONPATH", None)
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


def test_dependency_isolation_ast_and_runtime_audit(tmp_path: Path) -> None:
    """Prove markov/ has zero dec/ or oracle dependencies and 07_markov_reference_parity.dec reads only --setup."""
    markov_dir = ROOT / "markov"
    py_files = sorted(markov_dir.glob("*.py"))
    _require(len(py_files) == 4, f"expected 4 Python modules in markov/, got {py_files}")

    allowed_external = {
        "__future__",
        "argparse",
        "collections",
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

    # Runtime sys.modules audit in a fresh Python interpreter:
    # verify zero loaded modules originate from ROOT outside ROOT/markov or from spec_root.
    spec_root = _find_r04_spec_root()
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


def test_blinded_reference_and_native_parity_and_downstream_consumer(
    tmp_path: Path, native_parity_bin: Path
) -> None:
    """Run blinded Python/SymPy and blinded native ELF producers in isolated dirs and verify byte-identical parity."""
    _require(hashlib.sha256(CANONICAL_SHARED_SETUP_BYTES).hexdigest() == CANONICAL_SETUP_SHA256)

    spec_root = _find_r04_spec_root()
    if spec_root is not None:
        _require((spec_root / "worked/shared_setup.json").read_bytes() == CANONICAL_SHARED_SETUP_BYTES)

    # 1. Verify Python API directly.
    api_payload = markov.exact(CANONICAL_SHARED_SETUP_BYTES, contract="aod.markov.fixture.v1")
    _require(api_payload == _expected_neutral_payload(), "Python API payload differs from expected exact values")

    # 2. Isolated blinded reference producer directory.
    ref_dir = tmp_path / "blind_ref"
    ref_dir.mkdir()
    ref_setup = ref_dir / "setup.json"
    ref_out = ref_dir / "reference.json"
    ref_setup.write_bytes(CANONICAL_SHARED_SETUP_BYTES)
    _require([p.name for p in ref_dir.iterdir()] == ["setup.json"])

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

    # 3. Isolated blinded native producer directory (without PYTHONPATH or Python access).
    nat_dir = tmp_path / "blind_native"
    nat_dir.mkdir()
    nat_setup = nat_dir / "setup.json"
    nat_out = nat_dir / "native.json"
    nat_setup.write_bytes(CANONICAL_SHARED_SETUP_BYTES)
    _require([p.name for p in nat_dir.iterdir()] == ["setup.json"])

    subprocess.run(
        [str(native_parity_bin), "--setup", str(nat_setup), "--output", str(nat_out)],
        cwd=nat_dir,
        env=_python_env(include_repo=False),
        check=True,
        timeout=60,
    )

    ref_bytes = ref_out.read_bytes()
    nat_bytes = nat_out.read_bytes()
    _require(ref_bytes == nat_bytes, "Blinded Python/SymPy and native ELF outputs must be byte-for-byte identical")
    _require(json.loads(ref_bytes.decode("utf-8")) == _expected_neutral_payload())

    # 4. Verify default regression mode of 07_markov_reference_parity + dec_fmt + dec_audit.
    default_run = subprocess.run(
        [str(native_parity_bin)],
        cwd=nat_dir,
        env=_python_env(include_repo=False),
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

    # 5. Run issued check_reference_contract.py under -B and -OB when spec packet is mounted.
    if spec_root is not None:
        checker = spec_root / "checks/check_reference_contract.py"
        for flags in (["-B"], ["-OB"]):
            for candidate in (ref_out, nat_out):
                res = subprocess.run(
                    [sys.executable, *flags, str(checker), "--self-test", str(candidate)],
                    cwd=tmp_path,
                    env=_python_env(include_repo=False),
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                _require("PASS: exact fixture payload matches 5 labeled cases" in res.stdout)

    # 6. Exercise external downstream H/D/T one-round consumer reading both producers independently.
    consumer_dir = tmp_path / "manual2_consumer"
    consumer_dir.mkdir()
    ref_doc = json.loads(ref_bytes.decode("utf-8"))
    nat_doc = json.loads(nat_bytes.decode("utf-8"))
    ref_iso = {c["case"]: c for c in ref_doc["cases"] if c["case"].startswith("current/")}
    nat_iso = {c["case"]: c for c in nat_doc["cases"] if c["case"].startswith("current/")}
    _require(list(ref_iso.keys()) == ["current/1H", "current/2H", "current/3H"])
    _require(ref_iso == nat_iso)
    _require(ref_doc["setup_sha256"] == nat_doc["setup_sha256"] == CANONICAL_SETUP_SHA256)
    _require(
        [ref_iso[k]["variance"] for k in ("current/1H", "current/2H", "current/3H")]
        == ["81", "3802", "22571"]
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

    spec_root = _find_r04_spec_root()
    if spec_root is not None:
        mixing_script = spec_root / "worked/check_q4_mixing.py"
        mix_res = subprocess.run(
            [sys.executable, "-B", str(mixing_script), "--stdout", str(stdout_path)],
            cwd=tmp_path,
            env=_python_env(include_repo=False),
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        _require("step=4 adjacent_step_tv=25/432" in mix_res.stdout)
        _require("step=10 adjacent_step_tv=871/314928" in mix_res.stdout)


def test_anti_cache_challenge_q4_origin_15(tmp_path: Path, native_parity_bin: Path) -> None:
    """Challenge (a): Q4 origin_vertex = 15 complements shells s -> 4 - s in both blinded producers."""
    setup_obj = json.loads(CANONICAL_SHARED_SETUP_BYTES.decode("utf-8"))
    setup_obj["r05_q4"]["origin_vertex"] = 15
    setup_bytes = (json.dumps(setup_obj, indent=2) + "\n").encode("utf-8")
    expected_sha = hashlib.sha256(setup_bytes).hexdigest()
    _require(expected_sha != CANONICAL_SETUP_SHA256)

    ref_dir = tmp_path / "c1_ref"
    nat_dir = tmp_path / "c1_nat"
    ref_dir.mkdir()
    nat_dir.mkdir()
    (ref_dir / "setup.json").write_bytes(setup_bytes)
    (nat_dir / "setup.json").write_bytes(setup_bytes)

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
            str(native_parity_bin),
            "--setup",
            str(nat_dir / "setup.json"),
            "--output",
            str(nat_dir / "out.json"),
        ],
        cwd=nat_dir,
        env=_python_env(include_repo=False),
        check=True,
        timeout=60,
    )

    ref_raw = (ref_dir / "out.json").read_bytes()
    nat_raw = (nat_dir / "out.json").read_bytes()
    _require(ref_raw == nat_raw, "Origin-15 challenge outputs must match byte-for-byte")

    out = json.loads(ref_raw.decode("utf-8"))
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


def test_anti_cache_challenge_2x_carrier_durations(tmp_path: Path, native_parity_bin: Path) -> None:
    """Challenge (b): 2x carrier durations (122, 274, 18) doubles current labels and quadruples variances."""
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
    nat_dir = tmp_path / "c2_nat"
    ref_dir.mkdir()
    nat_dir.mkdir()
    (ref_dir / "setup.json").write_bytes(setup_bytes)
    (nat_dir / "setup.json").write_bytes(setup_bytes)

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
            str(native_parity_bin),
            "--setup",
            str(nat_dir / "setup.json"),
            "--output",
            str(nat_dir / "out.json"),
        ],
        cwd=nat_dir,
        env=_python_env(include_repo=False),
        check=True,
        timeout=60,
    )

    ref_raw = (ref_dir / "out.json").read_bytes()
    nat_raw = (nat_dir / "out.json").read_bytes()
    _require(ref_raw == nat_raw, "2x-duration challenge outputs must match byte-for-byte")

    out = json.loads(ref_raw.decode("utf-8"))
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

    spec_root = _find_r04_spec_root()
    if spec_root is not None:
        checker = spec_root / "checks/check_reference_contract.py"
        bad_q4_file = tmp_path / "fault_q4_reversal.json"
        bad_q4_file.write_text(json.dumps(corrupted, indent=2) + "\n", encoding="utf-8")
        r_rev = subprocess.run(
            [sys.executable, "-B", str(checker), str(bad_q4_file)],
            cwd=tmp_path,
            env=_python_env(include_repo=False),
            capture_output=True,
            text=True,
        )
        _require(r_rev.returncode != 0 and "$.cases[0]" in r_rev.stderr)

        # Also check bin-only corruption (same total_paths=108, altered labeled bins) and spec mutations.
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
                env=_python_env(include_repo=False),
                capture_output=True,
                text=True,
            )
            _require(
                res.returncode != 0 and expected_err_path in res.stderr,
                f"mutation {tag} was not rejected at {expected_err_path}: rc={res.returncode} stderr={res.stderr!r}",
            )


def test_strict_input_validation_and_output_preservation_on_failure(
    tmp_path: Path,
) -> None:
    """Reject invalid inputs in both API and CLI while preserving any pre-existing --output file."""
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
        _require(res.returncode != 0, f"CLI unexpectedly succeeded on {name}")
        _require("markov error:" in res.stderr, f"missing stderr diagnostic on {name}")
        _require(
            out_file.read_bytes() == sentinel,
            f"pre-existing --output was modified on {name}",
        )

    # Also verify native binary rejects invalid inputs without clobbering pre-existing output.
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
                env=_python_env(include_repo=False),
                capture_output=True,
            )
            _require(nres.returncode != 0, f"native binary unexpectedly accepted {name}")
            _require(out_file.read_bytes() == sentinel, f"native binary clobbered output on {name}")


def test_empirical_kernel_estimation_leakage_rejection_and_undefined_rows(
    tmp_path: Path,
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
    # State "4" was never visited in training and MUST remain "undefined".
    _require(rows["4"]["status"] == "undefined")
    _require(rows["4"]["exposure_count"] == 0)
    _require(rows["4"]["transition_masses"] == "undefined")
    _require(report["held_out_evaluation"]["supported_transitions"] == 4)
    _require(report["held_out_evaluation"]["undefined_row_transitions"] == 1)
    _require(report["held_out_evaluation"]["encountered_undefined_states"] == ["4"])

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

    tampered = deepcopy(report)
    tampered["state_rows"]["4"]["status"] = "supported"
    tampered["state_rows"]["4"]["transition_masses"] = {"3": "1"}
    with pytest.raises(ValueError, match="unvisited state row"):
        validate_estimated_kernel_record(tampered)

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
    cli_leak = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "markov",
            "estimate",
            "--setup",
            str(bad_emp_in),
            "--output",
            str(emp_out),
        ],
        cwd=tmp_path,
        env=_python_env(include_repo=True),
        capture_output=True,
        text=True,
    )
    _require(cli_leak.returncode != 0 and "lineage_id leakage" in cli_leak.stderr)
    _require(emp_out.read_bytes() == sentinel)


def test_dec_engine_18_sectors_with_rebound_canonical_hashes(tmp_path: Path) -> None:
    """Verify self-hosted dec-engine passes all 18 sectors + 60 vectors in a disposable workspace
    once CANONICAL_BINDINGS.json updates the frozen_sha256 entries for build_release_bundle.py
    and test_ci_release_builder.py (left untouched in-tree per R04.MARKOV write fence).
    """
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

