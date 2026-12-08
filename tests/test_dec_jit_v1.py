"""Self-hosted pure-`num` Linux x86-64 native JIT (`dec jit` v1) verification suite.

Covers all 24 acceptance cases (`schema: aod.dec.jit.cases.v1`, `acceptance_id: JIT`):
  - Cold-start two-directory reproducibility (`stage2 == stage3`, `build_a == build_b`)
  - Single-process session compilation, unit descriptor hashing, & `PROT_READ | PROT_EXEC` materialization
  - Multi-call handle reuse (`reused-function`) & body substitution (`body-substitution`)
  - Negative dispatch/control falsifiers (`materialize-without-call`, `static-is-not-dispatch`,
    `different-body-wrong-answer`, `evidence-order`, `closed-handle`, `foreign-handle`,
    `wrong-arity`, `incompatible-target`, `bad-relocation`, `bad-source`, `bad-option`,
    `unwritable-evidence`)
  - Exact pure-`num` semantics (`noncanonical-input-reduced`, `deep-exact-spill`,
    `structural-identity`, 31-lane `structural-word`, `unit`, `hinge-arithmetic-trap`,
    `division-by-zero`, `assertion`, `runtime_trap`)
  - CLI argument forwarding (`argument-boundary`), `q4-full` end-to-end parity & 5-bin vs
    immediate-reversal witness (`q4-permuted-bins`), and static/JIT parity on `01`, `02`, `06`.
"""
from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import subprocess
from typing import Any
import pytest

ROOT = Path(__file__).resolve().parents[1]

ABI_V1 = "dec-num-jit-linux-x86_64-v1"
EXPECTED_SEED_SHA256 = "24521063f6fb419df52ae6f80c5cd07de86b9658361ef5c4ae344a1849e2a9c4"
EXPECTED_Q4_STDOUT_GIT_BLOB = "c9042f09d33bd8b5d7415e7490d3e6aeaaa7f080"
HEX64_RE = re.compile(r"[0-9a-f]{64}")

PROGRAMS: dict[str, str] = {
    "add_half": "dec f(x: num) -> num:\n    x + 1 / 2\n",
    "sub_half": "dec f(x: num) -> num:\n    x - 1 / 2\n",
    "divide": "dec f(x: num, y: num) -> num:\n    x / y\n",
    "add": "dec f(x: num, y: num) -> num:\n    x + y\n",
    "hinge_equal": "dec f(x: num, y: num) -> num:\n    structural_eq(x, y)\n",
    "add_one": "dec f(x: num) -> num:\n    x + 1\n",
    "invalid": "dec f(x: num) -> num:\n    unknown_function(x)\n",
}

EXPECTED_24_CASE_IDS: tuple[str, ...] = (
    "cold-start",
    "reused-function",
    "body-substitution",
    "materialize-without-call",
    "static-is-not-dispatch",
    "different-body-wrong-answer",
    "noncanonical-input-reduced",
    "deep-exact-spill",
    "structural-identity",
    "hinge-arithmetic-trap",
    "division-by-zero",
    "bad-source",
    "wrong-arity",
    "incompatible-target",
    "bad-relocation",
    "argument-boundary",
    "q4-full",
    "q4-permuted-bins",
    "static-regressions",
    "evidence-order",
    "closed-handle",
    "foreign-handle",
    "bad-option",
    "unwritable-evidence",
)

FAILURES: dict[str, tuple[int | None, set[str]]] = {
    "usage": (64, {"invalid_arguments"}),
    "compile": (65, {"invalid_source"}),
    "admit": (66, {"unsupported_target", "unsupported_feature"}),
    "dispatch": (None, {"signature_mismatch", "invalid_handle", "dispatch_unavailable"}),
    "materialize": (70, {"unresolved_binding", "materialization_failed"}),
    "evidence": (73, {"evidence_io"}),
    "execute": (74, {"division_by_zero", "num_domain", "assertion", "runtime_trap"}),
}


def _require(condition: bool, message: str = "requirement failed") -> None:
    """Optimization-proof check (never stripped under `python3 -O`)."""
    if not condition:
        raise AssertionError(message)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def _unique_json_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def load_witness_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            rows.append(json.loads(line, object_pairs_hook=_unique_json_pairs))
    return rows


def _is_nonempty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def _is_int_ge(val: Any, minimum: int = 0) -> bool:
    return type(val) is int and val >= minimum


def _is_sha256(val: Any) -> bool:
    return isinstance(val, str) and HEX64_RE.fullmatch(val) is not None


def _check_return_payload(value: Any, result_type: str) -> None:
    if not isinstance(value, dict):
        raise ValueError("missing typed return")
    kind = value.get("kind")
    if kind == "unit":
        if result_type not in {"()", "unit"} or len(value) != 1:
            raise ValueError("unit return mismatch")
        return
    if result_type != "num":
        raise ValueError("return does not match declared result type")
    if kind == "num":
        lit = value.get("value")
        if not (_is_nonempty_str(lit) and re.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", lit)):
            raise ValueError("invalid exact num return")
        if str(Fraction(lit)) != lit:
            raise ValueError("noncanonical exact num return")
    elif kind == "structural":
        if value.get("value") != "0_H":
            raise ValueError("invalid structural hinge")
    elif kind == "structural-word":
        lanes = value.get("lanes")
        if not (
            isinstance(lanes, list)
            and _is_int_ge(value.get("width"), 1)
            and len(lanes) == value["width"]
            and all(x in {"0_D", "+1", "-1", "0_H"} for x in lanes)
        ):
            raise ValueError("invalid structural word")
    else:
        raise ValueError(f"unknown return kind {kind!r}")


def verify_jit_witness(
    events: list[dict[str, Any]],
    expected_status: str = "ok",
    required_entry: str | None = None,
) -> tuple[int, int]:
    """Verify internal schema/order/causality invariants of an `aod.dec.jit.events.v1` stream."""
    if len(events) < 2 or not all(isinstance(e, dict) for e in events):
        raise ValueError("incomplete event stream")
    start = events[0]
    if start.get("event") != "start" or not _is_nonempty_str(start.get("run_id")):
        raise ValueError("missing start or run_id")
    if not (
        start.get("requested_backend") == "jit"
        and _is_nonempty_str(start.get("target_abi"))
        and _is_int_ge(start.get("process_id"), 1)
        and _is_sha256(start.get("compiler_sha256"))
        and _is_sha256(start.get("runtime_sha256"))
    ):
        raise ValueError("invalid start fields")
    if events[-1].get("event") != "end":
        raise ValueError("stream lacks terminal end event")

    units: dict[str, dict[str, Any]] = {}
    ready: set[str] = set()
    pending: dict[int, str] = {}
    entered_symbols: set[str] = set()
    entries = 0
    returns = 0
    last_call = 0
    failure_exit: int | None = None

    for idx, row in enumerate(events):
        if not (
            row.get("schema") == "aod.dec.jit.events.v1"
            and row.get("acceptance_id") == "JIT"
            and row.get("run_id") == start["run_id"]
            and _is_int_ge(row.get("seq"), 0)
            and row["seq"] == idx
        ):
            raise ValueError(f"event {idx}: broken schema, run_id, or seq")
        ev = row.get("event")
        unit = row.get("unit_id")
        call = row.get("call_id")
        if idx == 0:
            continue
        if failure_exit is not None and ev != "end":
            raise ValueError("event after terminal failure")
        if ev in ("compiled", "ready", "entered", "returned") and not _is_sha256(unit):
            raise ValueError("invalid unit_id")
        if ev == "compiled":
            sig = row.get("signature")
            srcs = row.get("sources")
            if not (_is_nonempty_str(row.get("entry")) and _is_sha256(row.get("code_sha256"))):
                raise ValueError("bad entry or code_sha256")
            if not (
                isinstance(sig, dict)
                and isinstance(sig.get("parameters"), list)
                and all(_is_nonempty_str(p) for p in sig["parameters"])
                and _is_nonempty_str(sig.get("result"))
            ):
                raise ValueError("bad typed signature")
            if not (
                isinstance(srcs, list)
                and len(srcs) >= 1
                and all(isinstance(s, dict) and _is_nonempty_str(s.get("path")) and _is_sha256(s.get("sha256")) for s in srcs)
            ):
                raise ValueError("bad source closure")
            if unit in units:
                for key in ("entry", "signature", "sources", "code_sha256"):
                    if units[unit][key] != row[key]:
                        raise ValueError("recompiled unit identity changed")
            units[unit] = row
        elif ev in ("ready", "entered"):
            if unit not in units or row.get("code_sha256") != units[unit]["code_sha256"]:
                raise ValueError("unit or code_sha256 differs from compiled event")
            if not (_is_int_ge(row.get("process_id"), 1) and row["process_id"] == start["process_id"]):
                raise ValueError("materialization/entry process mismatch")
            if ev == "ready":
                if not (start["target_abi"] == row.get("target_abi") == ABI_V1):
                    raise ValueError("incompatible target_abi")
                ready.add(unit)
            else:
                if unit not in ready or row.get("actual_backend") != "jit":
                    raise ValueError("missing JIT dispatch")
                if not (_is_int_ge(call, 1) and call > last_call):
                    raise ValueError("call_id reused or out of order")
                entries += 1
                if not (_is_int_ge(row.get("entry_count"), 1) and row["entry_count"] == entries):
                    raise ValueError("entry_count mismatch")
                last_call = call
                pending[call] = unit
                entered_symbols.add(units[unit]["entry"])
        elif ev == "returned":
            if not (_is_int_ge(call, 1) and pending.get(call) == unit):
                raise ValueError("returned lacks matching entered event")
            _check_return_payload(row.get("value"), units[unit]["signature"]["result"])
            del pending[call]
            returns += 1
        elif ev == "failure":
            phase = row.get("phase")
            code = row.get("code")
            if not (_is_nonempty_str(phase) and phase in FAILURES and _is_nonempty_str(code) and code in FAILURES[phase][1]):
                raise ValueError("unknown failure phase or code")
            if unit is not None and not _is_sha256(unit):
                raise ValueError("invalid failed unit_id")
            if call is not None and not _is_int_ge(call, 1):
                raise ValueError("invalid failed call_id")
            if phase == "execute":
                if unit is None or call is None or pending.get(call) != unit:
                    raise ValueError("runtime trap lacks matching entered event")
            elif phase != "evidence" and call is not None:
                if call <= last_call:
                    raise ValueError("pre-entry failure reuses entered call_id")
            failure_exit = FAILURES[phase][0]
            if phase == "dispatch":
                failure_exit = 70 if code == "dispatch_unavailable" else 66
        elif ev == "end":
            if idx != len(events) - 1:
                raise ValueError("early end event")
            if not (
                _is_int_ge(row.get("entry_count"), 0)
                and row["entry_count"] == entries
                and _is_int_ge(row.get("return_count"), 0)
                and row["return_count"] == returns
            ):
                raise ValueError("terminal counts disagree with events")
            status = "ok" if failure_exit is None else "error"
            if not (row.get("status") == status and _is_int_ge(row.get("exit"), 0) and row["exit"] == (failure_exit or 0)):
                raise ValueError("terminal status or exit mismatch")
            if status == "ok" and (entries <= 0 or pending):
                raise ValueError("ok stream lacks completed JIT call")
            if expected_status != status:
                raise ValueError(f"expected {expected_status}, got {status}")
            if required_entry is not None and required_entry not in entered_symbols:
                raise ValueError(f"missing required entry {required_entry!r}")
        else:
            raise ValueError(f"unexpected event {ev!r}")
    return entries, returns


def verify_unit_descriptor_bytes(desc_bytes: bytes, compiled_event: dict[str, Any], start_event: dict[str, Any]) -> dict[str, Any]:
    """Verify `unit_id == sha256(desc_bytes)` and `code_sha256 == sha256(pre_reloc_code)`."""
    desc_sha = _sha256_bytes(desc_bytes)
    _require(desc_sha == compiled_event["unit_id"], f"descriptor sha256 {desc_sha} != unit_id {compiled_event['unit_id']}")
    desc = json.loads(desc_bytes.decode("utf-8"), object_pairs_hook=_unique_json_pairs)
    _require(desc.get("schema") == "aod.dec.jit.unit_descriptor.v1", "bad unit descriptor schema")
    _require(desc.get("target") == "linux-x86_64", "bad unit descriptor target")
    _require(desc.get("target_abi") == ABI_V1, "bad unit descriptor target_abi")
    _require(desc.get("compiler_sha256") == start_event["compiler_sha256"], "compiler_sha256 mismatch")
    _require(desc.get("runtime_sha256") == start_event["runtime_sha256"], "runtime_sha256 mismatch")
    _require(desc.get("entry") == compiled_event["entry"], "entry mismatch")
    _require(desc.get("signature") == compiled_event["signature"], "signature mismatch")
    _require(desc.get("sources") == compiled_event["sources"], "sources mismatch")
    code_bytes = bytes.fromhex(desc["code_hex"])
    code_sha = _sha256_bytes(code_bytes)
    _require(code_sha == desc["code_sha256"] == compiled_event["code_sha256"], "pre-relocation code_sha256 mismatch")
    _require(len(code_bytes) >= 25, "missing generated entry stub")
    return desc


def verify_expected_call_results(events: list[dict[str, Any]], expected_results: list[str]) -> None:
    returned = [e["value"] for e in events if e.get("event") == "returned"]
    if len(returned) != len(expected_results):
        raise ValueError(f"expected {len(expected_results)} returns, got {len(returned)}")
    for idx, (got_obj, exp_str) in enumerate(zip(returned, expected_results)):
        if got_obj.get("kind") != "num":
            raise ValueError(f"call {idx + 1}: expected kind='num', got {got_obj!r}")
        if Fraction(got_obj["value"]) != Fraction(exp_str) or got_obj["value"] != str(Fraction(exp_str)):
            raise ValueError(f"call {idx + 1}: expected {exp_str!r}, got {got_obj['value']!r}")


def verify_q4_5bin_witness(q4_doc: dict[str, Any]) -> None:
    if q4_doc.get("schema") != "aod.dec.jit.q4_witness.v1":
        raise ValueError("bad q4 witness schema")
    counts = q4_doc.get("step4_counts")
    paths = q4_doc.get("step4_paths")
    tv_two = q4_doc.get("tv_first_two")
    rev_counts = q4_doc.get("reversal_control_counts")
    rev_paths = q4_doc.get("reversal_control_paths")
    if not (isinstance(counts, list) and len(counts) == 5 and sum(counts) == paths == 108):
        raise ValueError("invalid step4 path total")
    if counts != [12, 0, 72, 0, 24]:
        raise ValueError(f"step4 5-bin mismatch: got {counts}")
    if tv_two != ["25/432", "871/314928"]:
        raise ValueError(f"tv_first_two mismatch: got {tv_two}")
    if not (isinstance(rev_counts, list) and len(rev_counts) == 5 and sum(rev_counts) == rev_paths == 256):
        raise ValueError("invalid reversal control path total")
    if rev_counts != [40, 0, 192, 0, 24] or rev_counts == counts:
        raise ValueError(f"reversal control not distinguished: {rev_counts}")


def _find_seed_bin() -> Path | None:
    env_seed = os.environ.get("AOD_DEC_SEED_BIN")
    if env_seed and Path(env_seed).is_file():
        return Path(env_seed).resolve()
    cand = ROOT / "_build/bin/dec-seed"
    if cand.is_file():
        return cand.resolve()
    w = shutil.which("dec-seed")
    return Path(w).resolve() if w else None


def _find_prebuilt_dec_bin() -> Path | None:
    env_dec = os.environ.get("AOD_DEC_BIN")
    if env_dec and Path(env_dec).is_file():
        return Path(env_dec).resolve()
    for cand in (ROOT / "_build/bin/dec", Path("/tmp/dec_bin")):
        if cand.is_file():
            return cand.resolve()
    w = shutil.which("dec")
    return Path(w).resolve() if w else None


@pytest.fixture(scope="module")
def jit_toolchain(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    """Provide verified `dec` (with `dec jit`), `jit_harness`, and `static_call_driver` binaries."""
    work = tmp_path_factory.mktemp("dec_jit_toolchain")
    seed_src = _find_seed_bin()
    dec_bin = _find_prebuilt_dec_bin()
    bootstrap_info: dict[str, Any] | None = None

    # Check if prebuilt dec_bin already supports `dec jit`; if not and seed is available, bootstrap from `dec/src/dec.dec`.
    needs_bootstrap = dec_bin is None
    if dec_bin is not None:
        probe = subprocess.run([str(dec_bin), "jit"], capture_output=True, text=True)
        if probe.returncode != 64:
            needs_bootstrap = True

    if needs_bootstrap:
        if seed_src is None:
            pytest.skip("Neither JIT-enabled `AOD_DEC_BIN` nor Stage-0 `seed` binary is available")
        seed_copy = work / "seed"
        shutil.copy2(seed_src, seed_copy)
        seed_copy.chmod(0o755)
        build_a = work / "build_a"
        build_b = work / "build_b"
        subprocess.run(
            ["sh", str(ROOT / "dec/bootstrap.sh"), str(seed_copy), str(build_a / "dec"), str(build_a / "work")],
            cwd=ROOT, check=True, timeout=240,
        )
        subprocess.run(
            ["sh", str(ROOT / "dec/bootstrap.sh"), str(seed_copy), str(build_b / "dec"), str(build_b / "work")],
            cwd=ROOT, check=True, timeout=240,
        )
        dec_bin = build_a / "dec"
        bootstrap_info = {
            "seed_path": seed_copy,
            "build_a": build_a,
            "build_b": build_b,
        }

    assert dec_bin is not None
    harness_bin = work / "jit_harness"
    static_drv_bin = work / "static_call_driver"
    subprocess.run(
        [str(dec_bin), "build", "-I", str(ROOT), "dec/jit/harness.dec", "-o", str(harness_bin)],
        cwd=ROOT, check=True, timeout=180,
    )
    subprocess.run(
        [str(dec_bin), "build", "-I", str(ROOT), "dec/jit/static_call_driver.dec", "-o", str(static_drv_bin)],
        cwd=ROOT, check=True, timeout=180,
    )
    return {
        "dec": dec_bin,
        "harness": harness_bin,
        "static_driver": static_drv_bin,
        "seed": seed_src,
        "bootstrap_info": bootstrap_info,
    }


def test_case_catalog_covers_all_24_required_ids():
    _require(len(EXPECTED_24_CASE_IDS) == 24 and len(set(EXPECTED_24_CASE_IDS)) == 24, "24 unique case IDs required")
    spec_root = os.environ.get("AOD_R04_SPEC_ROOT")
    if spec_root and (Path(spec_root) / "fixtures/jit_cases.json").is_file():
        doc = json.loads((Path(spec_root) / "fixtures/jit_cases.json").read_text(encoding="utf-8"))
        spec_ids = tuple(c["case_id"] for c in doc["cases"])
        _require(spec_ids == EXPECTED_24_CASE_IDS, f"spec case_ids mismatch: {spec_ids}")


def test_cold_start_two_directory_reproducibility(jit_toolchain: dict[str, Any], tmp_path: Path):
    """Case 1 (`cold-start`): two clean directories establish `stage2 == stage3` and identical outputs."""
    seed_src = jit_toolchain["seed"]
    if seed_src is None:
        pytest.skip("Stage-0 seed binary not provided in environment")
    _require(_sha256_bytes(seed_src.read_bytes()) == EXPECTED_SEED_SHA256, "unexpected Stage-0 seed digest")

    info = jit_toolchain["bootstrap_info"]
    if info is None:
        seed_copy = tmp_path / "seed"
        shutil.copy2(seed_src, seed_copy)
        seed_copy.chmod(0o755)
        build_a = tmp_path / "build_a"
        build_b = tmp_path / "build_b"
        subprocess.run(
            ["sh", str(ROOT / "dec/bootstrap.sh"), str(seed_copy), str(build_a / "dec"), str(build_a / "work")],
            cwd=ROOT, check=True, timeout=240,
        )
        subprocess.run(
            ["sh", str(ROOT / "dec/bootstrap.sh"), str(seed_copy), str(build_b / "dec"), str(build_b / "work")],
            cwd=ROOT, check=True, timeout=240,
        )
    else:
        build_a = info["build_a"]
        build_b = info["build_b"]

    sha_a2 = _sha256_bytes((build_a / "work/dec_stage2").read_bytes())
    sha_a3 = _sha256_bytes((build_a / "work/dec_stage3").read_bytes())
    sha_b2 = _sha256_bytes((build_b / "work/dec_stage2").read_bytes())
    sha_b3 = _sha256_bytes((build_b / "work/dec_stage3").read_bytes())
    sha_out_a = _sha256_bytes((build_a / "dec").read_bytes())
    sha_out_b = _sha256_bytes((build_b / "dec").read_bytes())
    _require(sha_a2 == sha_a3, "build_a stage2 != stage3")
    _require(sha_b2 == sha_b3, "build_b stage2 != stage3")
    _require(sha_out_a == sha_out_b == sha_a2 == sha_b2, "reproducibility mismatch across build_a and build_b")


def test_entry_reuse_body_substitution_and_falsifiers(jit_toolchain: dict[str, Any], tmp_path: Path):
    """Cases 2-6 & 20: `reused-function`, `body-substitution`, `materialize-without-call`,
    `static-is-not-dispatch`, `different-body-wrong-answer`, and `evidence-order`.
    """
    harness = jit_toolchain["harness"]
    static_drv = jit_toolchain["static_driver"]
    dec_bin = jit_toolchain["dec"]

    add_half_src = tmp_path / "add_half.dec"
    sub_half_src = tmp_path / "sub_half.dec"
    add_half_src.write_text(PROGRAMS["add_half"], encoding="utf-8")
    sub_half_src.write_text(PROGRAMS["sub_half"], encoding="utf-8")

    # Case 2: reused-function (1 compiled unit, 1 materialized unit, 2 entries, 2 returns)
    rf_ev_path = tmp_path / "reused_function.jsonl"
    rf_desc_path = tmp_path / "reused_function.desc.json"
    rf_res = subprocess.run(
        [
            str(harness), "call-session",
            "--logical-path", "fixture/unit.dec",
            "--src-file", str(add_half_src),
            "--evidence", str(rf_ev_path),
            "--descriptor", str(rf_desc_path),
            "--call", "1/3",
            "--call", "-1/2",
        ],
        capture_output=True, text=True, timeout=30,
    )
    _require(rf_res.returncode == 0, f"reused-function failed: {rf_res.stderr}")
    _require(rf_res.stdout.splitlines() == ["5/6", "0"], f"unexpected stdout: {rf_res.stdout!r}")
    rf_events = load_witness_jsonl(rf_ev_path)
    rf_entries, rf_returns = verify_jit_witness(rf_events, "ok", "fixture::unit::f")
    _require(rf_entries == 2 and rf_returns == 2, "expected 2 entries and 2 returns")
    rf_compiled = [e for e in rf_events if e["event"] == "compiled"]
    rf_ready = [e for e in rf_events if e["event"] == "ready"]
    _require(len(rf_compiled) == 1 and len(rf_ready) == 1, "expected 1 compiled and 1 materialized unit")
    verify_expected_call_results(rf_events, ["5/6", "0"])
    rf_desc = verify_unit_descriptor_bytes(rf_desc_path.read_bytes(), rf_compiled[0], rf_events[0])
    _require(len(rf_desc["relocations"]) >= 2, "expected runtime/ctrl relocations in add_half unit")

    # Case 3: body-substitution (`sub_half` at identical logical path -> distinct source & unit_id)
    bs_ev_path = tmp_path / "body_substitution.jsonl"
    bs_desc_path = tmp_path / "body_substitution.desc.json"
    bs_res = subprocess.run(
        [
            str(harness), "call-session",
            "--logical-path", "fixture/unit.dec",
            "--src-file", str(sub_half_src),
            "--evidence", str(bs_ev_path),
            "--descriptor", str(bs_desc_path),
            "--call", "1/3",
            "--call", "-1/2",
        ],
        capture_output=True, text=True, timeout=30,
    )
    _require(bs_res.returncode == 0, f"body-substitution failed: {bs_res.stderr}")
    _require(bs_res.stdout.splitlines() == ["-1/6", "-1"], f"unexpected stdout: {bs_res.stdout!r}")
    bs_events = load_witness_jsonl(bs_ev_path)
    bs_entries, bs_returns = verify_jit_witness(bs_events, "ok", "fixture::unit::f")
    _require(bs_entries == 2 and bs_returns == 2, "expected 2 entries and 2 returns")
    bs_compiled = [e for e in bs_events if e["event"] == "compiled"][0]
    verify_expected_call_results(bs_events, ["-1/6", "-1"])
    verify_unit_descriptor_bytes(bs_desc_path.read_bytes(), bs_compiled, bs_events[0])
    _require(
        bs_compiled["sources"][0]["sha256"] != rf_compiled[0]["sources"][0]["sha256"],
        "body-substitution source sha256 must differ from reused-function",
    )
    _require(
        bs_compiled["unit_id"] != rf_compiled[0]["unit_id"],
        "body-substitution unit_id must differ from reused-function",
    )

    # Case 4: materialize-without-call (`suppress_dispatch_after_materialization` -> exit 70, 0 entries)
    mwc_ev_path = tmp_path / "materialize_without_call.jsonl"
    mwc_res = subprocess.run(
        [
            str(harness), "control",
            "--control", "suppress_dispatch_after_materialization",
            "--logical-path", "fixture/unit.dec",
            "--src-file", str(add_half_src),
            "--evidence", str(mwc_ev_path),
        ],
        capture_output=True, text=True, timeout=30,
    )
    _require(mwc_res.returncode == 70, f"expected exit 70, got {mwc_res.returncode}")
    mwc_events = load_witness_jsonl(mwc_ev_path)
    mwc_entries, mwc_returns = verify_jit_witness(mwc_events, "error")
    _require(mwc_entries == 0 and mwc_returns == 0, "materialize-without-call must have 0 entries/returns")
    mwc_fail = [e for e in mwc_events if e["event"] == "failure"][0]
    _require(mwc_fail["phase"] == "dispatch" and mwc_fail["code"] == "dispatch_unavailable", "wrong failure code")

    # Case 5: static-is-not-dispatch (`static-elf`, 0 JIT entries, rejected as JIT evidence)
    static_work = tmp_path / "static_work"
    static_work.mkdir()
    static_ev_path = tmp_path / "static_control.jsonl"
    st_res = subprocess.run(
        [
            str(static_drv),
            "--dec-bin", str(dec_bin),
            "--src-file", str(add_half_src),
            "--work-dir", str(static_work),
            "--evidence", str(static_ev_path),
            "--call", "1/3",
        ],
        capture_output=True, text=True, timeout=60,
    )
    _require(st_res.returncode == 0 and st_res.stdout.splitlines() == ["5/6"], "static driver failed")
    st_events = load_witness_jsonl(static_ev_path)
    _require(st_events[-1].get("actual_backend") == "static-elf" and st_events[-1].get("entry_count") == 0, "bad static record")
    accepted_static = False
    try:
        verify_jit_witness(st_events, "ok")
        accepted_static = True
    except ValueError:
        accepted_static = False
    _require(not accepted_static, "static-elf run must never be accepted as JIT dispatch evidence")

    # Case 6: different-body-wrong-answer (replace body-substitution results with reused-function results)
    tampered_bs = deepcopy(bs_events)
    ret_indices = [i for i, e in enumerate(tampered_bs) if e["event"] == "returned"]
    tampered_bs[ret_indices[0]]["value"] = {"kind": "num", "value": "5/6"}
    tampered_bs[ret_indices[1]]["value"] = {"kind": "num", "value": "0"}
    accepted_wrong_ans = False
    try:
        verify_expected_call_results(tampered_bs, ["-1/6", "-1"])
        accepted_wrong_ans = True
    except ValueError:
        accepted_wrong_ans = False
    _require(not accepted_wrong_ans, "verifier must reject reused-function answers for sub_half")

    # Case 20: evidence-order (remove first entered event while retaining its returned event)
    first_ent_idx = next(i for i, e in enumerate(rf_events) if e["event"] == "entered")
    omitted_ent = [deepcopy(e) for i, e in enumerate(rf_events) if i != first_ent_idx]
    for seq_i, ev_obj in enumerate(omitted_ent):
        ev_obj["seq"] = seq_i
    accepted_bad_order = False
    try:
        verify_jit_witness(omitted_ent, "ok")
        accepted_bad_order = True
    except ValueError:
        accepted_bad_order = False
    _require(not accepted_bad_order, "verifier must reject returned event lacking prior entered event")


@pytest.mark.parametrize(
    ("case_id", "prog_key", "calls", "expected_lines"),
    [
        ("noncanonical-input-reduced", "add", ["122/104,-61/52", "1/6,1/3"], ["0", "1/2"]),
        (
            "deep-exact-spill",
            "divide",
            [
                "1,8727963568087712425891397479476727340041449",
                "8727963568087712425891397479476727340041449,8727963568087712425891397479476727340041449",
            ],
            ["1/8727963568087712425891397479476727340041449", "1"],
        ),
        ("structural-identity", "hinge_equal", ["0_H,0_D", "0_H,0_H"], ["0", "1"]),
    ],
)
def test_semantics_positive_call_sessions(
    jit_toolchain: dict[str, Any],
    tmp_path: Path,
    case_id: str,
    prog_key: str,
    calls: list[str],
    expected_lines: list[str],
):
    """Cases 7, 8, 9: `noncanonical-input-reduced`, `deep-exact-spill`, `structural-identity`."""
    harness = jit_toolchain["harness"]
    src_file = tmp_path / f"{case_id}.dec"
    ev_file = tmp_path / f"{case_id}.jsonl"
    src_file.write_text(PROGRAMS[prog_key], encoding="utf-8")

    cmd = [
        str(harness), "call-session",
        "--logical-path", f"fixture/{prog_key}.dec",
        "--src-file", str(src_file),
        "--evidence", str(ev_file),
    ]
    for c in calls:
        cmd.extend(["--call", c])
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    _require(res.returncode == 0, f"{case_id} failed: {res.stderr}")
    _require(res.stdout.splitlines() == expected_lines, f"{case_id} stdout mismatch: {res.stdout!r}")
    events = load_witness_jsonl(ev_file)
    entries, returns = verify_jit_witness(events, "ok", f"fixture::{prog_key}::f")
    _require(entries == len(calls) and returns == len(calls), f"{case_id} entry/return count mismatch")
    verify_expected_call_results(events, expected_lines)


def test_structural_hinge_and_31lane_return_serialization(jit_toolchain: dict[str, Any], tmp_path: Path):
    """Verify `returned.value` serialization for scalar `0_H` (`structural`) and multi-lane Tag-01 (`structural-word`)."""
    harness = jit_toolchain["harness"]
    src_h = tmp_path / "ret_hinge.dec"
    src_h.write_text(
        "dec f(mode: num) -> num:\n"
        "    select(mode == 0, 0_H, barrier_add(1, trit_shift(0_H, 2)))\n",
        encoding="utf-8",
    )
    ev_file = tmp_path / "ret_hinge.jsonl"
    res = subprocess.run(
        [
            str(harness), "call-session",
            "--logical-path", "fixture/ret_hinge.dec",
            "--src-file", str(src_h),
            "--evidence", str(ev_file),
            "--call", "0",
            "--call", "1",
        ],
        capture_output=True, text=True, timeout=30,
    )
    _require(res.returncode == 0, f"ret_hinge failed: {res.stderr}")
    events = load_witness_jsonl(ev_file)
    entries, returns = verify_jit_witness(events, "ok", "fixture::ret_hinge::f")
    _require(entries == 2 and returns == 2, "expected 2 hinge returns")
    rets = [e["value"] for e in events if e["event"] == "returned"]
    _require(rets[0] == {"kind": "structural", "value": "0_H"}, f"unexpected scalar hinge return: {rets[0]}")
    _require(
        rets[1]["kind"] == "structural-word"
        and rets[1]["width"] == 31
        and rets[1]["lanes"][0] == "+1"
        and rets[1]["lanes"][1] == "0_D"
        and rets[1]["lanes"][2] == "0_H",
        f"unexpected structural-word return: {rets[1]}",
    )


@pytest.mark.parametrize(
    ("case_id", "prog_key", "call_arg", "exp_code"),
    [
        ("hinge-arithmetic-trap", "add_one", "0_H", "num_domain"),
        ("division-by-zero", "divide", "1,0_D", "division_by_zero"),
    ],
)
def test_admitted_runtime_traps_preserve_prior_entry(
    jit_toolchain: dict[str, Any],
    tmp_path: Path,
    case_id: str,
    prog_key: str,
    call_arg: str,
    exp_code: str,
):
    """Cases 10 & 11 (`hinge-arithmetic-trap`, `division-by-zero`), plus `assertion` and `runtime_trap`."""
    harness = jit_toolchain["harness"]
    src_file = tmp_path / f"{case_id}.dec"
    ev_file = tmp_path / f"{case_id}.jsonl"
    src_file.write_text(PROGRAMS[prog_key], encoding="utf-8")

    res = subprocess.run(
        [
            str(harness), "call-session",
            "--logical-path", f"fixture/{prog_key}.dec",
            "--src-file", str(src_file),
            "--evidence", str(ev_file),
            "--call", call_arg,
        ],
        capture_output=True, text=True, timeout=30,
    )
    _require(res.returncode == 74, f"{case_id} expected exit 74, got {res.returncode}")
    events = load_witness_jsonl(ev_file)
    entries, returns = verify_jit_witness(events, "error", f"fixture::{prog_key}::f")
    _require(entries == 1 and returns == 0, f"{case_id} must record 1 entry and 0 returns")
    fail_ev = [e for e in events if e["event"] == "failure"][0]
    _require(fail_ev["phase"] == "execute" and fail_ev["code"] == exp_code and fail_ev["call_id"] == 1, "bad trap failure event")

    # Also verify `assertion` and `runtime_trap` codes via `dec jit`
    dec_bin = jit_toolchain["dec"]
    for extra_name, extra_src, extra_code in (
        ("assert_trap", "dec main() -> num:\n    assert 1 == 2\n    0\n", "assertion"),
        ("oob_trap", "dec main() -> num:\n    let xs = [10, 20]\n    xs[5]\n", "runtime_trap"),
    ):
        p_src = tmp_path / f"{extra_name}.dec"
        p_ev = tmp_path / f"{extra_name}.jsonl"
        p_src.write_text(extra_src, encoding="utf-8")
        r = subprocess.run([str(dec_bin), "jit", "--evidence", str(p_ev), str(p_src)], capture_output=True, text=True, timeout=30)
        _require(r.returncode == 74, f"{extra_name} expected exit 74, got {r.returncode}")
        evs = load_witness_jsonl(p_ev)
        ent, ret = verify_jit_witness(evs, "error")
        _require(ent == 1 and ret == 0, f"{extra_name} entry/return mismatch")
        fe = [e for e in evs if e["event"] == "failure"][0]
        _require(fe["phase"] == "execute" and fe["code"] == extra_code, f"{extra_name} wrong trap code {fe}")


@pytest.mark.parametrize(
    ("case_id", "prog_key", "control", "exp_phase", "exp_code", "exp_exit"),
    [
        ("bad-source", "invalid", "compile_module", "compile", "invalid_source", 65),
        ("wrong-arity", "add_half", "invoke_with_no_args", "dispatch", "signature_mismatch", 66),
        ("incompatible-target", "add_half", "request_aarch64_target_on_v1_host", "admit", "unsupported_target", 66),
        ("bad-relocation", "add_half", "unresolved_symbol_in_test_unit_before_publication", "materialize", "unresolved_binding", 70),
        ("closed-handle", "add_half", "close_session_twice_then_call_old_handle", "dispatch", "invalid_handle", 66),
        ("foreign-handle", "add_half", "use_live_handle_from_different_session", "dispatch", "invalid_handle", 66),
    ],
)
def test_pre_entry_compile_admit_materialize_and_handle_controls(
    jit_toolchain: dict[str, Any],
    tmp_path: Path,
    case_id: str,
    prog_key: str,
    control: str,
    exp_phase: str,
    exp_code: str,
    exp_exit: int,
):
    """Cases 12-15, 21, 22: `bad-source`, `wrong-arity`, `incompatible-target`,
    `bad-relocation`, `closed-handle`, and `foreign-handle`.
    """
    harness = jit_toolchain["harness"]
    src_file = tmp_path / f"{case_id}.dec"
    ev_file = tmp_path / f"{case_id}.jsonl"
    src_file.write_text(PROGRAMS[prog_key], encoding="utf-8")

    res = subprocess.run(
        [
            str(harness), "control",
            "--control", control,
            "--logical-path", f"fixture/{prog_key}.dec",
            "--src-file", str(src_file),
            "--evidence", str(ev_file),
        ],
        capture_output=True, text=True, timeout=30,
    )
    _require(res.returncode == exp_exit, f"{case_id}: expected exit {exp_exit}, got {res.returncode} ({res.stderr})")
    events = load_witness_jsonl(ev_file)
    entries, returns = verify_jit_witness(events, "error")
    _require(entries == 0 and returns == 0, f"{case_id}: pre-entry failure must have 0 entries/returns")
    fail_ev = [e for e in events if e["event"] == "failure"][0]
    _require(fail_ev["phase"] == exp_phase and fail_ev["code"] == exp_code, f"{case_id}: unexpected failure {fail_ev}")


def test_cli_controls_bad_option_unwritable_evidence_and_arg_boundary(jit_toolchain: dict[str, Any], tmp_path: Path):
    """Cases 16, 23, 24: `argument-boundary`, `bad-option`, and `unwritable-evidence`."""
    dec_bin = jit_toolchain["dec"]

    # Case 23: bad-option (exit 64, phase="usage", code="invalid_arguments")
    valid_main = tmp_path / "valid_main.dec"
    valid_main.write_text("dec main() -> ():\n    assert 1 == 1\n", encoding="utf-8")
    for bad_argv in (
        ["jit", "--unknown"],
        ["jit"],
        ["jit", "-I", str(ROOT), "-I", str(ROOT), str(valid_main)],
        ["jit", "--evidence", str(tmp_path / "a.jsonl"), "--evidence", str(tmp_path / "b.jsonl"), str(valid_main)],
        ["jit", str(valid_main), "extra_without_double_dash"],
    ):
        r64 = subprocess.run([str(dec_bin), *bad_argv], capture_output=True, text=True, timeout=30)
        _require(r64.returncode == 64, f"argv {bad_argv} expected exit 64, got {r64.returncode}")
        _require("[usage / invalid_arguments]" in r64.stderr, f"bad usage diag: {r64.stderr!r}")

    # Case 24: unwritable-evidence (directory as evidence path & pre-existing file -> exit 73)
    ev_dir = tmp_path / "ev_is_a_directory"
    ev_dir.mkdir()
    r73_dir = subprocess.run(
        [str(dec_bin), "jit", "--evidence", str(ev_dir), str(valid_main)],
        capture_output=True, text=True, timeout=30,
    )
    _require(r73_dir.returncode == 73, f"expected exit 73 on directory evidence path, got {r73_dir.returncode}")
    _require("[evidence / evidence_io]" in r73_dir.stderr, f"bad evidence diag: {r73_dir.stderr!r}")

    existing_ev = tmp_path / "already_exists.jsonl"
    existing_ev.write_text("existing\n", encoding="utf-8")
    r73_excl = subprocess.run(
        [str(dec_bin), "jit", "--evidence", str(existing_ev), str(valid_main)],
        capture_output=True, text=True, timeout=30,
    )
    _require(r73_excl.returncode == 73, f"expected exit 73 on pre-existing evidence file, got {r73_excl.returncode}")
    _require(existing_ev.read_text(encoding="utf-8") == "existing\n", "pre-existing evidence file must not be clobbered")

    # Case 16: argument-boundary (`-- --probe hi` forwarded verbatim, unit return `{"kind":"unit"}`)
    arg_src = tmp_path / "arg_boundary.dec"
    arg_src.write_text(
        "use aod::sys:\n"
        "    cli_args, write_stdout\n\n"
        "dec main() -> ():\n"
        "    let args = cli_args()\n"
        "    assert len(args) == 3\n"
        "    let a = write_stdout(args[1])\n"
        "    let b = write_stdout(\"\\n\")\n"
        "    let c = write_stdout(args[2])\n"
        "    let d = write_stdout(\"\\n\")\n"
        "    assert a + b + c + d > 0\n",
        encoding="utf-8",
    )
    arg_ev = tmp_path / "arg_boundary.jsonl"
    r_jit = subprocess.run(
        [str(dec_bin), "jit", "--evidence", str(arg_ev), "-I", str(ROOT), str(arg_src), "--", "--probe", "hi"],
        capture_output=True, text=True, timeout=30,
    )
    r_run = subprocess.run(
        [str(dec_bin), "run", "-I", str(ROOT), str(arg_src), "--", "--probe", "hi"],
        capture_output=True, text=True, timeout=30,
    )
    _require(r_jit.returncode == 0 and r_run.returncode == 0, "argument-boundary run failed")
    _require(r_jit.stdout == "--probe\nhi\n" == r_run.stdout, f"stdout mismatch: {r_jit.stdout!r}")
    arg_events = load_witness_jsonl(arg_ev)
    ent, ret = verify_jit_witness(arg_events, "ok", "arg_boundary::main")
    _require(ent == 1 and ret == 1, "expected 1 main entry/return")
    ret_ev = [e for e in arg_events if e["event"] == "returned"][0]
    _require(ret_ev["value"] == {"kind": "unit"}, f"expected unit return, got {ret_ev['value']}")


def _read_mem_total_kib() -> int:
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="utf-8").splitlines():
            if line.startswith("MemTotal:"):
                parts = line.split()
                if len(parts) >= 2 and parts[1].isdigit():
                    return int(parts[1])
    return 0


def _run_with_rusage(cmd: list[str], cwd: Path, work_dir: Path, tag: str) -> tuple[int, bytes, bytes, int]:
    """Execute `cmd` and measure exact per-process `ru_maxrss` (KiB on Linux) via `os.wait4`."""
    out_p = work_dir / f"{tag}.stdout"
    err_p = work_dir / f"{tag}.stderr"
    with out_p.open("wb") as out_fh, err_p.open("wb") as err_fh:
        proc = subprocess.Popen(cmd, cwd=cwd, stdout=out_fh, stderr=err_fh)
        _, wait_status, rusage = os.wait4(proc.pid, 0)
        if os.WIFEXITED(wait_status):
            rc = os.WEXITSTATUS(wait_status)
        elif os.WIFSIGNALED(wait_status):
            rc = -os.WTERMSIG(wait_status)
        else:
            rc = 1
        # Prevent Popen.__del__ from calling waitpid on an already-reaped PID.
        proc.returncode = rc
    return rc, out_p.read_bytes(), err_p.read_bytes(), int(rusage.ru_maxrss)


def test_q4_full_end_to_end_parity_and_5bin_witness(jit_toolchain: dict[str, Any], tmp_path: Path):
    """Cases 17 & 18: `q4-full` and resource-qualified standalone `dec/jit/q4_5bin_witness.dec` (`< 256 MiB` RSS) + `q4-permuted-bins`."""
    dec_bin = jit_toolchain["dec"]

    # Case 17: q4-full (`05_markov_stochastic_convergence.dec`)
    q4_src_rel = "dec/examples/selfhost/05_markov_stochastic_convergence.dec"
    q4_out_path = ROOT / "dec/examples/selfhost/05_markov_stochastic_convergence.stdout"
    pinned_q4_bytes = q4_out_path.read_bytes()
    _require(_git_blob_sha1(pinned_q4_bytes) == EXPECTED_Q4_STDOUT_GIT_BLOB, "unexpected Q4 fixture stdout git blob")

    q4_ev = tmp_path / "q4_full.jsonl"
    r_q4_jit = subprocess.run(
        [str(dec_bin), "jit", "-I", str(ROOT), "--evidence", str(q4_ev), q4_src_rel],
        cwd=ROOT, capture_output=True, timeout=60,
    )
    r_q4_run = subprocess.run(
        [str(dec_bin), "run", "-I", str(ROOT), q4_src_rel],
        cwd=ROOT, capture_output=True, timeout=60,
    )
    _require(r_q4_jit.returncode == 0 and r_q4_run.returncode == 0, "q4-full execution failed")
    _require(r_q4_jit.stdout == pinned_q4_bytes == r_q4_run.stdout, "q4-full stdout diverged from pinned/static bytes")
    q4_lines = r_q4_jit.stdout.decode("utf-8").splitlines()
    _require(q4_lines[:2] == ["25/432", "871/314928"], f"unexpected Q4 TV lines: {q4_lines[:2]}")
    q4_events = load_witness_jsonl(q4_ev)
    ent, ret = verify_jit_witness(q4_events, "ok", "dec::examples::selfhost::05_markov_stochastic_convergence::main")
    _require(ent == 1 and ret == 1, "q4-full must enter main exactly once via JIT")

    # Execute standalone `dec/jit/q4_5bin_witness.dec` natively under `dec jit` (< 256 MiB peak RSS)
    q4w_rel = "dec/jit/q4_5bin_witness.dec"
    q4w_src_text = (ROOT / q4w_rel).read_text(encoding="utf-8")
    _require("dec::src::dec" not in q4w_src_text, "q4_5bin_witness.dec must not import dec::src::dec")
    q4w_ev = tmp_path / "q4_5bin_witness.jsonl"
    rc_jit, out_jit, err_jit, peak_rss_kib = _run_with_rusage(
        [str(dec_bin), "jit", "-I", str(ROOT), "--evidence", str(q4w_ev), q4w_rel],
        cwd=ROOT,
        work_dir=tmp_path,
        tag="q4_5bin_jit",
    )
    _require(rc_jit == 0, f"q4_5bin_witness under dec jit failed (rc={rc_jit}): {err_jit.decode('utf-8', errors='replace')}")
    r_q4w_static = subprocess.run(
        [str(dec_bin), "run", "-I", str(ROOT), q4w_rel],
        cwd=ROOT, capture_output=True, timeout=60,
    )
    _require(r_q4w_static.returncode == 0 and out_jit == r_q4w_static.stdout, "q4_5bin_witness static/JIT stdout mismatch")

    rss_budget_kib = 256 * 1024
    _require(0 < peak_rss_kib < rss_budget_kib, f"q4_5bin_witness peak RSS {peak_rss_kib} KiB exceeded 256 MiB ({rss_budget_kib} KiB)")

    q4w_events = load_witness_jsonl(q4w_ev)
    w_ent, w_ret = verify_jit_witness(q4w_events, "ok", "dec::jit::q4_5bin_witness::main")
    _require(w_ent == 1 and w_ret == 1, "q4_5bin_witness must enter main once via JIT")
    q4w_doc = json.loads(out_jit.decode("utf-8").strip())
    verify_q4_5bin_witness(q4w_doc)

    mem_total_kib = _read_mem_total_kib()
    rlim_as_soft, rlim_as_hard = resource.getrlimit(resource.RLIMIT_AS)
    rlim_rss_soft, rlim_rss_hard = resource.getrlimit(resource.RLIMIT_RSS)
    resource_report = {
        "schema": "aod.dec.jit.q4_resource_report.v1",
        "target_source": q4w_rel,
        "target_source_sha256": _sha256_bytes((ROOT / q4w_rel).read_bytes()),
        "compiler_sha256": _sha256_bytes(dec_bin.read_bytes()),
        "entry": "dec::jit::q4_5bin_witness::main",
        "exit": rc_jit,
        "peak_rss_kib": peak_rss_kib,
        "peak_rss_mib": round(peak_rss_kib / 1024.0, 3),
        "rss_budget_kib": rss_budget_kib,
        "within_256_mib_budget": peak_rss_kib < rss_budget_kib,
        "machine_mem_total_kib": mem_total_kib,
        "rlimit_as": [rlim_as_soft, rlim_as_hard],
        "rlimit_rss": [rlim_rss_soft, rlim_rss_hard],
        "witness": q4w_doc,
    }
    report_bytes = (json.dumps(resource_report, indent=2) + "\n").encode("utf-8")
    (tmp_path / "jit_q4_resource_report.json").write_bytes(report_bytes)
    env_rep = os.environ.get("AOD_JIT_RESOURCE_REPORT")
    if env_rep:
        Path(env_rep).parent.mkdir(parents=True, exist_ok=True)
        Path(env_rep).write_bytes(report_bytes)

    # Case 18: q4-permuted-bins (exchange shell bins 0 and 4 keeping total mass 108 -> rejected)
    permuted = deepcopy(q4w_doc)
    permuted["step4_counts"][0], permuted["step4_counts"][4] = (
        permuted["step4_counts"][4],
        permuted["step4_counts"][0],
    )
    _require(sum(permuted["step4_counts"]) == 108, "permuted control must preserve total mass 108")
    accepted_permuted = False
    try:
        verify_q4_5bin_witness(permuted)
        accepted_permuted = True
    except ValueError:
        accepted_permuted = False
    _require(not accepted_permuted, "verifier must reject exchanged shell bins 0 and 4")


@pytest.mark.parametrize(
    "rel_src",
    [
        "dec/examples/selfhost/01_num_only_markov_q4_wavelets.dec",
        "dec/examples/selfhost/02_num_bigtrit_stress_and_deep_q4.dec",
        "dec/examples/selfhost/06_phase_s4_opt_tco_and_arity.dec",
    ],
)
def test_static_and_jit_example_regressions_01_02_06(
    jit_toolchain: dict[str, Any],
    tmp_path: Path,
    rel_src: str,
):
    """Case 19 (`static-regressions`): `01`, `02`, `06` execute independently under both `dec run` and `dec jit`."""
    dec_bin = jit_toolchain["dec"]
    stem = Path(rel_src).stem
    expected_out = (ROOT / rel_src).with_suffix(".stdout").read_bytes()
    ev_reg = tmp_path / f"{stem}.jsonl"
    r_static = subprocess.run([str(dec_bin), "run", "-I", str(ROOT), rel_src], cwd=ROOT, capture_output=True, timeout=60)
    r_jit_reg = subprocess.run(
        [str(dec_bin), "jit", "-I", str(ROOT), "--evidence", str(ev_reg), rel_src],
        cwd=ROOT, capture_output=True, timeout=60,
    )
    _require(r_static.returncode == 0 and r_jit_reg.returncode == 0, f"{rel_src} non-zero exit")
    _require(r_static.stdout == expected_out == r_jit_reg.stdout, f"{rel_src} stdout mismatch")
    qual_main = rel_src[:-4].replace("/", "::") + "::main"
    e_cnt, r_cnt = verify_jit_witness(load_witness_jsonl(ev_reg), "ok", qual_main)
    _require(e_cnt == 1 and r_cnt == 1, f"{rel_src} expected 1 JIT main entry/return")


def test_dec_syntax_operators_aot_and_jit_parity(jit_toolchain: dict[str, Any], tmp_path: Path):
    """Acceptance ID `DEC_SYNTAX`: verify `num <id> = <expr>`, multi-arg `|>`, imported/local
    field-labelled struct constructors, immutable `with (...)` record updates, statement-tail
    rejection, and exploratory graph operator rejection across both AOT (`dec build`) and `dec jit`.
    """
    dec_bin = jit_toolchain["dec"]

    # Imported struct definition in a companion module to verify cross-module labelled constructors & `with`
    mod_dir = tmp_path / "pkg"
    mod_dir.mkdir()
    (mod_dir / "pair_mod.dec").write_text(
        "struct ImportedTriple:\n"
        "    left: num\n"
        "    mid: num\n"
        "    right: num\n\n"
        "dec add3(a: num, b: num, c: num) -> num:\n"
        "    a + b + c\n",
        encoding="utf-8",
    )

    pos_prog = tmp_path / "pos_dec_syntax.dec"
    pos_prog.write_text(
        "use pkg::pair_mod:\n"
        "    ImportedTriple, add3\n\n"
        "dec tap(x: num) -> num:\n"
        "    emit x\n"
        "    x\n\n"
        "dec observe_triple(t: ImportedTriple) -> ImportedTriple:\n"
        "    emit t.mid\n"
        "    t\n\n"
        "dec main() -> ():\n"
        "    num ratio_a = 1 / 2\n"
        "    emit ratio_a\n"
        "    num piped = tap(3) |> add3(tap(17), tap(5))\n"
        "    emit piped\n"
        "    let t0 = ImportedTriple(left: tap(2), mid: tap(4), right: tap(6))\n"
        "    let t1 = observe_triple(t0) with (right: tap(9), left: tap(8))\n"
        "    emit t0.left\n"
        "    emit t0.right\n"
        "    emit t1.left\n"
        "    emit t1.mid\n"
        "    emit t1.right\n",
        encoding="utf-8",
    )
    expected_stdout = "1/2\n3\n17\n5\n25\n2\n4\n6\n4\n9\n8\n2\n6\n8\n4\n9\n"

    pos_bin = tmp_path / "pos_dec_syntax_bin"
    b_res = subprocess.run(
        [str(dec_bin), "build", "-I", str(tmp_path), str(pos_prog), "-o", str(pos_bin)],
        capture_output=True, text=True, timeout=30,
    )
    _require(b_res.returncode == 0 and pos_bin.is_file(), f"pos_dec_syntax AOT build failed: {b_res.stderr}")
    aot_run = subprocess.run([str(pos_bin)], capture_output=True, text=True, timeout=30)
    _require(aot_run.returncode == 0 and aot_run.stdout == expected_stdout, f"AOT stdout mismatch: {aot_run.stdout!r}")

    pos_ev = tmp_path / "pos_dec_syntax.jsonl"
    jit_run = subprocess.run(
        [str(dec_bin), "jit", "-I", str(tmp_path), "--evidence", str(pos_ev), str(pos_prog)],
        capture_output=True, text=True, timeout=30,
    )
    _require(jit_run.returncode == 0 and jit_run.stdout == expected_stdout, f"JIT stdout mismatch: {jit_run.stdout!r}")
    ent, ret = verify_jit_witness(load_witness_jsonl(pos_ev), "ok", "pos_dec_syntax::main")
    _require(ent == 1 and ret == 1, "expected 1 JIT main entry/return on pos_dec_syntax")

    hdr = (
        "struct OpPair:\n"
        "    left: num\n"
        "    right: num\n\n"
        "dec twice(v: num) -> num:\n"
        "    v * 2\n\n"
        "dec plus(a: num, b: num) -> num:\n"
        "    a + b\n\n"
        "dec main() -> ():\n"
    )
    neg_bodies = [
        ("extra_pipe_emit", "    emit 3 |> twice(17)\n"),
        ("unconsumed_tail_emit", "    emit 3 |> twice + 111\n"),
        ("unconsumed_tail_let", "    let x = 3 |> twice + 111\n    emit x\n"),
        ("reordered_labels", "    let p = OpPair(right: 3, left: 2)\n    emit p.left\n"),
        ("repeated_label", "    let p = OpPair(left: 2, left: 3)\n    emit p.left\n"),
        ("unknown_label", "    let p = OpPair(left: 2, behind: 3)\n    emit p.left\n"),
        ("missing_label", "    let p = OpPair(left: 2)\n    emit p.left\n"),
        ("mixed_pos_then_lbl", "    let p = OpPair(2, right: 3)\n    emit p.right\n"),
        ("mixed_lbl_then_pos", "    let p = OpPair(left: 2, 3)\n    emit p.right\n"),
        ("update_duplicate", "    let p = OpPair(2, 3)\n    let q = p with (right: 7, right: 9)\n    emit q.right\n"),
        ("update_unknown", "    let p = OpPair(2, 3)\n    let q = p with (behind: 7)\n    emit q.right\n"),
        ("step_op", "    emit 3 => plus(17)\n"),
        ("veto_op", "    emit 3 !| twice\n"),
        ("coupling_op", "    emit 3 <~> 17\n"),
        ("sieve_op", "    emit 3 ?> twice\n"),
        ("annihilator_op", "    emit 3 ⊙\n"),
    ]
    for name, body in neg_bodies:
        neg_src = tmp_path / f"neg_{name}.dec"
        neg_bin = tmp_path / f"neg_{name}_bin"
        neg_ev = tmp_path / f"neg_{name}.jsonl"
        neg_src.write_text(hdr + body, encoding="utf-8")
        c_res = subprocess.run(
            [str(dec_bin), "build", "-I", str(ROOT), str(neg_src), "-o", str(neg_bin)],
            capture_output=True, text=True, timeout=30,
        )
        _require(c_res.returncode > 0 and not neg_bin.exists(), f"{name}: expected clean AOT compile rejection, got rc={c_res.returncode}")
        j_res = subprocess.run(
            [str(dec_bin), "jit", "-I", str(ROOT), "--evidence", str(neg_ev), str(neg_src)],
            capture_output=True, text=True, timeout=30,
        )
        _require(j_res.returncode == 65, f"{name}: expected JIT compile rejection exit 65, got {j_res.returncode}")
        j_evs = load_witness_jsonl(neg_ev)
        j_ent, j_ret = verify_jit_witness(j_evs, "error")
        _require(j_ent == 0 and j_ret == 0, f"{name}: rejected source must never enter JIT")


def test_dec_engine_all_18_sectors_and_60_vectors_with_rebound_compiler_digest(jit_toolchain: dict[str, Any], tmp_path: Path):
    """Verify AOT `dec-engine` compiled by the JIT-enabled compiler passes all 60 vectors directly
    and passes all 18 sectors deterministically once `CANONICAL_BINDINGS.json` updates `dec/src/dec.dec`.
    """
    dec_bin = jit_toolchain["dec"]
    eng_env = os.environ.get("AOD_DEC_ENGINE_BIN")
    if eng_env and Path(eng_env).is_file():
        eng_bin = Path(eng_env).resolve()
    else:
        eng_bin = tmp_path / "dec-engine"
        subprocess.run(
            [str(dec_bin), "build", "-I", str(ROOT), "dec/engine/cli.dec", "-o", str(eng_bin)],
            cwd=ROOT, check=True, timeout=180,
        )

    # 1. All 60 Manual I scientific vectors pass directly in ROOT
    vec_rep_path = tmp_path / "vec_only.json"
    subprocess.run(
        [str(eng_bin), "--verify-vectors", "--check-zero-float", "--report", str(vec_rep_path)],
        cwd=ROOT, check=True, timeout=120,
    )
    vec_rep = json.loads(vec_rep_path.read_text(encoding="utf-8"))
    _require(vec_rep["vectors_verification"]["passed_vectors"] == 60, "expected 60 passed vectors")
    _require(vec_rep["vectors_verification"]["failed_vectors"] == 0, "expected 0 failed vectors")

    # 2. Disposable workspace with updated `frozen_sha256` passes all 18 sectors deterministically
    cb_doc = json.loads((ROOT / "contracts/scientific/CANONICAL_BINDINGS.json").read_text(encoding="utf-8"))
    for rel_dec in ("dec/src/dec.dec", "dec/stdlib/cluster_sadar.dec", "dec/engine/sectors.dec"):
        if rel_dec in cb_doc["frozen_sha256"]:
            cb_doc["frozen_sha256"][rel_dec] = _sha256_bytes((ROOT / rel_dec).read_bytes())
    ws = tmp_path / "ws_rebound"
    ws.mkdir()
    for entry in ROOT.iterdir():
        if entry.name in (".git", "_build"):
            continue
        if entry.name == "contracts":
            (ws / "contracts/scientific").mkdir(parents=True)
            for csub in (ROOT / "contracts").iterdir():
                if csub.name != "scientific":
                    (ws / "contracts" / csub.name).symlink_to(csub)
            for sfile in (ROOT / "contracts/scientific").iterdir():
                if sfile.name == "CANONICAL_BINDINGS.json":
                    (ws / "contracts/scientific/CANONICAL_BINDINGS.json").write_text(
                        json.dumps(cb_doc, indent=2) + "\n", encoding="utf-8"
                    )
                else:
                    (ws / "contracts/scientific" / sfile.name).symlink_to(sfile)
        else:
            (ws / entry.name).symlink_to(entry)

    rep1 = tmp_path / "eng_full_1.json"
    rep2 = tmp_path / "eng_full_2.json"
    subprocess.run(
        [str(eng_bin), "--verify-all", "--verify-vectors", "--check-zero-float", "--report", str(rep1)],
        cwd=ws, check=True, timeout=120,
    )
    subprocess.run(
        [str(eng_bin), "--verify-all", "--verify-vectors", "--check-zero-float", "--report", str(rep2)],
        cwd=ws, check=True, timeout=120,
    )
    _require(rep1.read_bytes() == rep2.read_bytes(), "dec-engine report must be byte-for-byte deterministic")
    full = json.loads(rep1.read_text(encoding="utf-8"))
    _require(full["outcomes_summary"] == {"FAIL": 0, "PASS": 18, "total_executed": 18}, f"bad outcomes: {full['outcomes_summary']}")
    _require(full["data_coverage_audit"] == {"covered_files": 166, "status": "PASS"}, f"bad data_coverage_audit: {full['data_coverage_audit']}")


def test_dec_jit_intrinsic_hijack_and_compiler_import_firewalls(jit_toolchain: dict[str, Any], tmp_path: Path):
    """P0-1 regression guard: reject external `dec __dec_jit_*` declarations and `dec::src::dec` /
    `dec::jit` imports fail-closed across `dec_audit` (`pure_math` & `strict_num`), `dec build`, and `dec jit`.
    """
    dec_bin = jit_toolchain["dec"]
    harness = jit_toolchain["harness"]
    audit_bin = tmp_path / "dec_audit"
    subprocess.run(
        [str(dec_bin), "build", "-I", str(ROOT), "dec/tools/dec_audit.dec", "-o", str(audit_bin)],
        cwd=ROOT, check=True, timeout=120,
    )

    def _audit_json(raw_out: str) -> dict[str, Any]:
        lines = [ln for ln in raw_out.splitlines() if ln.strip()]
        _require(len(lines) >= 1, f"empty dec_audit stdout: {raw_out!r}")
        return json.loads(lines[0])

    # Canonical compiler & harness pass strict_num, but fail closed under pure_math.
    for canon_rel in ("dec/src/dec.dec", "dec/jit/harness.dec"):
        ok_strict = subprocess.run(
            [str(audit_bin), canon_rel, "strict_num"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(ok_strict.returncode == 0, f"{canon_rel} strict_num failed: {ok_strict.stdout} {ok_strict.stderr}")
        _require(_audit_json(ok_strict.stdout)["status"] == "PASS", f"{canon_rel} strict_num status != PASS")
        bad_math = subprocess.run(
            [str(audit_bin), canon_rel, "pure_math"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(bad_math.returncode != 0, f"{canon_rel} pure_math must fail closed")
        _require(_audit_json(bad_math.stdout)["status"] == "FAIL", f"{canon_rel} pure_math status != FAIL")

    # 1. Zero-import external `.dec` files (including spoofed `dec/src/dec.dec` path & header) declaring `dec __dec_jit_*`
    canon_comp_hdr = "# Declared Edge Computation (`dec`) Pure `num`-Only Self-Hosting Compiler (`dec/src/dec.dec`)\n"
    canon_har_hdr = "# Internal Self-Hosted Pure-`num` JIT Session & Q_4 Witness Harness (`dec/jit/harness.dec`)\n"
    spoof_comp_dir = tmp_path / "spoof_root/dec/src"
    spoof_comp_dir.mkdir(parents=True)
    spoof_hdr_comp_dir = tmp_path / "spoof_hdr/dec/src"
    spoof_hdr_comp_dir.mkdir(parents=True)
    spoof_hdr_big_dir = tmp_path / "spoof_hdr_big/dec/src"
    spoof_hdr_big_dir.mkdir(parents=True)
    zero_import_cases: list[tuple[str, Path, str]] = [
        (
            "hijack_getpid",
            tmp_path / "hijack_getpid.dec",
            "dec __dec_jit_getpid() -> num:\n    42\n\ndec main() -> num:\n    __dec_jit_getpid()\n",
        ),
        (
            "hijack_poke_u64",
            tmp_path / "hijack_poke_u64.dec",
            "dec __dec_jit_poke_u64(a: num, b: num, c: num) -> num:\n    0\n\ndec main() -> num:\n    __dec_jit_poke_u64(0, 0, 1)\n",
        ),
        (
            "hijack_custom",
            tmp_path / "hijack_custom.dec",
            "dec __dec_jit_custom(x: num) -> num:\n    x + 1\n\ndec main() -> num:\n    __dec_jit_custom(41)\n",
        ),
        (
            "spoof_dec_path",
            spoof_comp_dir / "dec.dec",
            "dec __dec_jit_getpid() -> num:\n    42\n\ndec main() -> num:\n    __dec_jit_getpid()\n",
        ),
        (
            "spoof_dec_hdr",
            spoof_hdr_comp_dir / "dec.dec",
            canon_comp_hdr + "dec __dec_jit_getpid() -> num:\n    42\n\ndec main() -> num:\n    __dec_jit_getpid()\n",
        ),
        (
            "spoof_dec_hdr_padded",
            spoof_hdr_big_dir / "dec.dec",
            canon_comp_hdr
            + ("# " + ("x" * 98) + "\n") * 3100
            + "dec emit_jit_intrinsic_fn(x: num) -> num:\n    x\n\n"
            + "dec compile_file_to_elf(x: num) -> num:\n    x\n\n"
            + "dec __dec_jit_getpid() -> num:\n    42\n\ndec main() -> num:\n    __dec_jit_getpid()\n",
        ),
    ]

    for tag, src_path, code in zero_import_cases:
        src_path.write_text(code, encoding="utf-8")
        for mode in ("pure_math", "strict_num"):
            aud = subprocess.run(
                [str(audit_bin), str(src_path), mode],
                cwd=ROOT, capture_output=True, text=True, timeout=30,
            )
            _require(aud.returncode != 0, f"{tag}: dec_audit {mode} unexpectedly passed")
            _require(_audit_json(aud.stdout)["status"] == "FAIL", f"{tag}: dec_audit {mode} status != FAIL")

        out_bin = tmp_path / f"{tag}_bin"
        b_res = subprocess.run(
            [str(dec_bin), "build", "-I", str(ROOT), str(src_path), "-o", str(out_bin)],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(b_res.returncode != 0 and not out_bin.exists(), f"{tag}: dec build unexpectedly succeeded")

        ev_path = tmp_path / f"{tag}_jit.jsonl"
        j_res = subprocess.run(
            [str(dec_bin), "jit", "-I", str(ROOT), "--evidence", str(ev_path), str(src_path)],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(j_res.returncode == 65, f"{tag}: expected dec jit exit 65, got {j_res.returncode}")
        _require("[compile / invalid_source]" in j_res.stderr, f"{tag}: missing compile/invalid_source diagnostic: {j_res.stderr!r}")
        ent, ret = verify_jit_witness(load_witness_jsonl(ev_path), "error")
        _require(ent == 0 and ret == 0, f"{tag}: rejected module must never enter JIT")

        inl_ev = tmp_path / f"{tag}_inline.jsonl"
        inl_res = subprocess.run(
            [
                str(harness), "control",
                "--control", "compile_module",
                "--logical-path", f"fixture/{tag}.dec",
                "--src-file", str(src_path),
                "--entry", "main",
                "--evidence", str(inl_ev),
            ],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(inl_res.returncode == 65, f"{tag}: inline JIT loader expected exit 65, got {inl_res.returncode}")
        i_ent, i_ret = verify_jit_witness(load_witness_jsonl(inl_ev), "error")
        _require(i_ent == 0 and i_ret == 0, f"{tag}: inline rejected module must never enter JIT")

    # 2. JIT & audit firewall against `use dec::src::dec` / `use dec::jit::harness` (including spoofed `dec/jit/harness.dec` header)
    spoof_hdr_har_dir = tmp_path / "spoof_hdr/dec/jit"
    spoof_hdr_har_dir.mkdir(parents=True)
    import_cases: list[tuple[str, Path, str, bool]] = [
        (
            "use_dec_src_getpid",
            tmp_path / "use_dec_src_getpid.dec",
            "use dec::src::dec:\n    __dec_jit_getpid\n\ndec main() -> num:\n    __dec_jit_getpid()\n",
            True,
        ),
        (
            "use_dec_src_const",
            tmp_path / "use_dec_src_const.dec",
            "use dec::src::dec:\n    JIT_ABI_V1\n\ndec main() -> num:\n    len(JIT_ABI_V1)\n",
            False,
        ),
        (
            "use_dec_jit_harness",
            tmp_path / "use_dec_jit_harness.dec",
            "use dec::jit::harness:\n    jh_default_opts\n\ndec main() -> num:\n    jh_default_opts(\"call-session\").ok\n",
            False,
        ),
        (
            "spoof_harness_hdr",
            spoof_hdr_har_dir / "harness.dec",
            canon_har_hdr + "use dec::src::dec:\n    __dec_jit_getpid\n\ndec main() -> num:\n    __dec_jit_getpid()\n",
            True,
        ),
    ]
    for tag, imp_src, code, fails_strict in import_cases:
        imp_src.write_text(code, encoding="utf-8")

        aud_pm = subprocess.run(
            [str(audit_bin), str(imp_src), "pure_math"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(aud_pm.returncode != 0 and _audit_json(aud_pm.stdout)["status"] == "FAIL", f"{tag}: pure_math must reject")

        if fails_strict:
            aud_sn = subprocess.run(
                [str(audit_bin), str(imp_src), "strict_num"],
                cwd=ROOT, capture_output=True, text=True, timeout=30,
            )
            _require(aud_sn.returncode != 0 and _audit_json(aud_sn.stdout)["status"] == "FAIL", f"{tag}: strict_num must reject")

        imp_bin = tmp_path / f"{tag}_bin"
        b_imp = subprocess.run(
            [str(dec_bin), "build", "-I", str(ROOT), str(imp_src), "-o", str(imp_bin)],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(b_imp.returncode != 0 and not imp_bin.exists(), f"{tag}: dec build must reject external compiler/harness import")

        imp_ev = tmp_path / f"{tag}.jsonl"
        j_imp = subprocess.run(
            [str(dec_bin), "jit", "-I", str(ROOT), "--evidence", str(imp_ev), str(imp_src)],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(j_imp.returncode == 65, f"{tag}: expected dec jit exit 65, got {j_imp.returncode}")
        _require("[compile / invalid_source]" in j_imp.stderr, f"{tag}: missing compile/invalid_source diagnostic: {j_imp.stderr!r}")
        e_imp, r_imp = verify_jit_witness(load_witness_jsonl(imp_ev), "error")
        _require(e_imp == 0 and r_imp == 0, f"{tag}: forbidden import must never enter JIT")

    # 3. `pure_math` whitespace-separated / multi-line import & `qext_quarantine` smuggling controls
    for pm_tag, pm_code in (
        ("qext_math_leak", "use local::qext_quarantine:\n    qext_row\n\ndec f(x: num) -> num:\n    x\n"),
        ("ws_aod_sys", "use aod :: sys:\n    num_to_text\n\ndec f(x: num) -> num:\n    x\n"),
        ("ws_stdlib_text", "use dec :: stdlib :: text:\n    join_text\n\ndec f(x: num) -> num:\n    x\n"),
        ("bare_use_aod", "use aod:\n    read_file\n\ndec f(x: num) -> num:\n    x\n"),
        ("multiline_aod_sys", "use aod\n    :: sys:\n    read_file\n\ndec f(x: num) -> num:\n    x\n"),
    ):
        pm_src = tmp_path / f"{pm_tag}.dec"
        pm_src.write_text(pm_code, encoding="utf-8")
        aud_pm_ws = subprocess.run([str(audit_bin), str(pm_src), "pure_math"], cwd=ROOT, capture_output=True, text=True, timeout=30)
        _require(aud_pm_ws.returncode != 0 and _audit_json(aud_pm_ws.stdout)["status"] == "FAIL", f"pure_math must reject {pm_tag}")

    smuggle_src = tmp_path / "single_quote_hash_smuggle.dec"
    smuggle_src.write_text("dec f() -> num:\n    let _s = '#' + __dec_jit_getpid()\n    0\n", encoding="utf-8")
    aud_smug = subprocess.run([str(audit_bin), str(smuggle_src), "strict_num"], cwd=ROOT, capture_output=True, text=True, timeout=30)
    _require(aud_smug.returncode != 0 and _audit_json(aud_smug.stdout)["status"] == "FAIL", "strict_num must reject single-quote # smuggling")

    # 4. Path-normalization JIT firewall (`././dec/jit/...` and trailing-slash `-I "$AOD_ROOT/"`)
    root_slash = f"{ROOT}/"
    for bad_jit_tag, bad_inc, bad_entry in (
        ("dotslash_static_drv", str(ROOT), "././dec/jit/static_call_driver.dec"),
        ("slashroot_static_drv", root_slash, str(ROOT / "dec/jit/static_call_driver.dec")),
        ("dotslash_harness", str(ROOT), "././dec/jit/harness.dec"),
        ("slashroot_harness", root_slash, str(ROOT / "dec/jit/harness.dec")),
        ("slashroot_compiler", root_slash, str(ROOT / "dec/src/dec.dec")),
    ):
        bad_ev = tmp_path / f"{bad_jit_tag}.jsonl"
        bad_j = subprocess.run(
            [str(dec_bin), "jit", "-I", bad_inc, "--evidence", str(bad_ev), bad_entry],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        _require(bad_j.returncode == 65, f"{bad_jit_tag}: expected dec jit exit 65, got {bad_j.returncode}")
        _require("[compile / invalid_source]" in bad_j.stderr, f"{bad_jit_tag}: missing compile/invalid_source diagnostic: {bad_j.stderr!r}")
        be, br = verify_jit_witness(load_witness_jsonl(bad_ev), "error")
        _require(be == 0 and br == 0, f"{bad_jit_tag}: forbidden JIT module must never enter")

    ok_q4_ev = tmp_path / "slashroot_q4_5bin.jsonl"
    ok_q4_j = subprocess.run(
        [str(dec_bin), "jit", "-I", root_slash, "--evidence", str(ok_q4_ev), "dec/jit/q4_5bin_witness.dec"],
        cwd=ROOT, capture_output=True, text=True, timeout=60,
    )
    _require(ok_q4_j.returncode == 0, f"q4_5bin_witness with trailing-slash -I failed: {ok_q4_j.stderr}")
    qe, qr = verify_jit_witness(load_witness_jsonl(ok_q4_ev), "ok", "dec::jit::q4_5bin_witness::main")
    _require(qe == 1 and qr == 1, "q4_5bin_witness with trailing-slash -I expected 1 JIT entry/return")
