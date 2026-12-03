"""Adversarial Phase 7 (P7-pr56-review-remediation) QA & Handoff Verification Suite.

Independently verifies every Phase P7 remediation across BND-P7-01 and BND-P7-02
(PR #56 blockers B1-B6, B8 + Moderates #1-#4 + Minors), without assuming `.uow/`
exists on disk, with zero bare `assert` statements, zero float literals/references,
and zero `/` division operators (identical execution under normal and `-O` Python):

1. B1 (`E2^0` structural `0_H` preservation):
   - Verifies `manual/engine/sectors/boundary_sadar.py` and `crates/aod-core/src/sadar_sim.rs`
     encode `open_duon_pair` as `(TRIT_DWELL, TRIT_HINGE)` and `seated_duad_pair` as
     `(TRIT_ALPHA, TRIT_HINGE)` so BOTH have `has_hinge == True` (contrasted against the
     rejected hinge-free `(TRIT_DWELL, TRIT_DWELL)` pair).
   - Verifies `typst/manual/sections/01_rest_energy_prediction.typ` (and synced `.tex`)
     never claims `"structural 0_H absent"`, preserves structural `0_H` in both `B^{+-}`
     and `B^0`, and clarifies seven non-null recurring periods plus the open/null `0` lineage.
   - Executes `eval_sadar_hadron_debris_and_higgs_saddle` and `eval_sadar_rest_energy_atlas`
     live with positive and adversarial negative inputs.
2. B2, B3, B5 (Main §6 PR #55 AF/firewall/notation & byte 0..8961 prefix):
   - Verifies bytes `0..8961` of `typst/sections/08_awareness_learning_mindfulness.typ`
     match exact `SHA-256 = 5e9ea82291bf2c60e4aef0e7078bad010d4eb51334ff7bedeca283697f9c51e9`.
   - Verifies the appended suffix (and generated `.tex`) cites `eq:higher-scope-fusion`
     (never `eq:link-closure-ladder`), declares base case `R^(arrow.t (0))`, guards
     `cal(V)_k eq.not emptyset`, uses `kappa` & `u_t^(upright("ch"))` (never `tau_t`),
     proves `bb(Q)`-field closure (zero `"lie in $bb(Z)$ and $bb(Z)_(> 0)$"` false claim),
     and has zero `"retained bytes"`, `"external world state"`, `"closed-loop sensory"`,
     or `"recorded playback"` firewall leaks in Main.
3. B4 (`RC-034` Cut 33 matched boundary, `RC-025` optional dwell/cuts, 17-sector atlas):
   - Verifies `manual/data/boundary_sadar/awareness_operativity_dec_walk.csv` Cut 33 row
     has `current_J == "0/1 vs 0/1"` (never `"1/1 vs 0/1"`), and
     `awareness_matched_operativity_feynman.typ` cites `S_(33)` and `k' = 34 > k = 24`.
   - Verifies `manual/data/boundary_sadar/dec_chiral_flip_continuous_walk.csv` Cut 1 row
     has `dwell,0_D_optional,optional_dwell_before_block` (never `0_H_seated`), and
     `dec_hinge_slide_chiral_vertex.typ` aligns the chiral flip to Cut 2 (`B_flip|2`).
   - Verifies `00_dec_ledger.typ` declares cut-frame index `t` and uses `Multi-cut`.
   - Verifies `registry_engine_coverage_atlas.typ` states `17` verified sectors and
     `18` `manual/data/` subdirs.
4. Moderates #1d-#1f (`00_native_closure`, `00_awareness_fixtures`, `00_scope`):
   - Verifies unnormalized DFT sum note in `00_native_closure_wave_temporal_fixtures.typ`.
   - Verifies `AOD-Net` carried external-repo caveat & `kappa` subscripts (zero `lambda_bip`)
     in `00_awareness_fixtures.typ` (and synced `.tex`).
   - Verifies App. A (`B_split`) & App. C (`B_lattice`) five-boundary stacks in `00_scope.typ`.
5. B6 & B8 (`scripts/verify_typst_parity.py` Gate B & Gate C hardening):
   - Verifies `GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS` has exact length `3`, wildcard
     `yg_toks[j1] in b_tex_math_set` is eliminated, and
     `POST_BASELINE_COMPACTED_MAIN_MATH_SEQ_SHA256` & `POST_BASELINE_COMPACTED_MAIN_QUALIFIER_COUNTS`
     pin all 3 compacted Main units (verified live + adversarial swap/qualifier mutations).
   - Verifies all extracted Gate C `has_baselines=True` helpers exist and pass positive
     cases while rejecting adversarial mutations directly.
6. Moderate #4a (`aod_awareness_octaves_reos.py`, `tier1_adapters.py`, `registry.py`):
   - Verifies unknown mutation / unexpected args raise `AdmissionError`,
     `_cached_octave_pyramid()` is frozen/immutable, JSON float/NaN/Infinity rejection works,
     3-way `source_sha256` parity across runner, all 10 JSONL rows, and
     `tier1_adapters._AWARENESS_OCTAVES_REOS_SCRIPT_SHA256`,
     `awareness.bound_source_operation` includes `aod_awareness_octaves_reos.py`, and
     `tier1_adapters.py` uses `time.monotonic_ns()` with zero floats/bare asserts.
7. Moderate #4b & Minor (Rust S4, `RC-031`, READMEs, counts/policy):
   - Verifies `RC035_MAX_TESSERACT_N` and `allow_exponent = false` in Rust source
     (`manual_dec_ops.rs`, `sadar_sim.rs`), fixed `RC-031` `overflow_note` (`189/125`,
     `8/5`, `9/5`), updated `manual/engine/README.md` (`137`) and
     `crates/aod-core/README.md` (`53`), and exact `460` Main / `283` Manual / `188` MainRef
     counts with zero Gate A2 content policy violations.
8. Self-hygiene AST check:
   - Enforces zero bare `assert`, zero float literals/references, zero `/` operators, and
     zero `.uow/` filesystem assumptions inside this QA module itself.
"""
from __future__ import annotations

import ast
import concurrent.futures
import csv
import dataclasses
from functools import lru_cache
import hashlib
import importlib.util
import json
import multiprocessing
from pathlib import Path
import re
import shutil
import sys
from types import ModuleType
from typing import Any

REPO_ROOT: Path = Path(__file__).resolve().parent.parent

# =============================================================================
# Canonical Phase 7 Constants
# =============================================================================

MAIN_S6_TYP_REL: str = "typst/sections/08_awareness_learning_mindfulness.typ"
MAIN_S6_TEX_REL: str = "latex/sections/08_awareness_learning_mindfulness.tex"
MAIN_S6_PREFIX_BYTES: int = 8961
MAIN_S6_PREFIX_SHA256: str = (
    "5e9ea82291bf2c60e4aef0e7078bad010d4eb51334ff7bedeca283697f9c51e9"
)

RUNNER_REL: str = "manual/scripts/aod_awareness_octaves_reos.py"
DATASET_REL: str = "manual/data/awareness/awareness_octave_reos_cases.jsonl"

COMPACTED_MAIN_UNITS: frozenset[str] = frozenset({
    "typst/sections/05_curl_closure_duon_current.typ",
    "typst/sections/06_wave_state_relational_time.typ",
    "typst/sections/06_field.typ",
    "typst/appendices/B_curling_curls.typ",
    "typst/appendices/D_cycle_shedding_demonstration.typ",
    "typst/appendices/F_wave.typ",
})


# =============================================================================
# Non-Strippable Assertion & Utility Helpers (Zero bare assert, Zero float, Zero /)
# =============================================================================


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _check_eq(actual: object, expected: object, label: str) -> None:
    if actual != expected or type(actual) is not type(expected):
        raise AssertionError(
            f"{label}: mismatch\n"
            f"  actual   ({type(actual).__name__}): {actual!r}\n"
            f"  expected ({type(expected).__name__}): {expected!r}"
        )


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def _ensure_repo_on_sys_path() -> None:
    repo_str = str(REPO_ROOT)
    if repo_str not in sys.path:
        sys.path.insert(0, repo_str)


@lru_cache(maxsize=8)
def _load_script_module(module_name: str, rel_path: str) -> ModuleType:
    script_path = REPO_ROOT.joinpath(*rel_path.split("/"))
    _check(script_path.is_file(), f"missing script module: {rel_path}")
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    _check(spec is not None and spec.loader is not None, f"failed to load module spec for {rel_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _load_json(rel_path: str) -> dict[str, Any]:
    path = REPO_ROOT.joinpath(*rel_path.split("/"))
    _check(path.is_file(), f"missing required JSON artifact: {rel_path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    _check(isinstance(data, dict), f"expected JSON object in {rel_path}")
    return data


def _read_text(rel_path: str) -> str:
    path = REPO_ROOT.joinpath(*rel_path.split("/"))
    _check(path.is_file(), f"missing required file: {rel_path}")
    return path.read_text(encoding="utf-8")


def _assert_no_float_values(obj: Any, path_label: str) -> None:
    """Recursively enforce zero IEEE-754 float objects inside parsed data structures."""
    _check(type(obj).__name__ != "float", f"forbidden float value at {path_label}: {obj!r}")
    if isinstance(obj, dict):
        for key, val in obj.items():
            _assert_no_float_values(val, f"{path_label}.{key}")
    elif isinstance(obj, (list, tuple)):
        for idx, val in enumerate(obj):
            _assert_no_float_values(val, f"{path_label}[{idx}]")


def _expect_raises(
    exc_type: type[BaseException],
    fn: Any,
    label: str,
    match: str | None = None,
) -> None:
    try:
        fn()
    except exc_type as exc:
        if match is not None:
            _check(
                match in str(exc),
                f"{label}: expected {match!r} in error message, got {str(exc)!r}",
            )
        return
    raise AssertionError(f"{label}: expected {exc_type.__name__} to be raised, but call succeeded")


def _copy_gate_b_sandbox(dest: Path, *, include_latex: bool) -> Path:
    """Create a symlink-free isolated sandbox tree for live Gate B negative-control checks."""
    for top_dir in ("typst", "scripts", "figures_jpg"):
        shutil.copytree(
            REPO_ROOT.joinpath(top_dir),
            dest.joinpath(top_dir),
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    shutil.copy2(REPO_ROOT.joinpath("refs.bib"), dest.joinpath("refs.bib"))
    manual_dest = dest.joinpath("manual")
    manual_dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO_ROOT.joinpath("manual", "refs.bib"), manual_dest.joinpath("refs.bib"))
    shutil.copytree(REPO_ROOT.joinpath("manual", "figures"), manual_dest.joinpath("figures"))
    shutil.copytree(REPO_ROOT.joinpath("manual", "data"), manual_dest.joinpath("data"))
    if include_latex:
        shutil.copytree(REPO_ROOT.joinpath("latex"), dest.joinpath("latex"))
    return dest


def _invoke_gate_b_expect_value_error(
    args: tuple[Path, Path, dict[str, Any], bool],
) -> tuple[bool, str]:
    """Invoke verify_typst_parity.verify_source_and_content_parity live and capture ValueError."""
    sb_root, b_root, manifest, check_generated_latex = args
    vtp = _load_script_module("qa_p7_verify_typst_parity", "scripts/verify_typst_parity.py")
    try:
        vtp.verify_source_and_content_parity(
            sb_root,
            manifest,
            baseline_root=b_root,
            check_generated_latex=check_generated_latex,
        )
    except ValueError as exc:
        return (True, str(exc))
    return (False, "")


# =============================================================================
# 1. B1: E2^0 Structural 0_H Preservation (§9, S2 Python, S4 Rust)
# =============================================================================


def test_qa_p7_b1_e2_zero_structural_hinge_preservation() -> None:
    """Verify E2^0 preserves structural 0_H in S2 Python, S4 Rust, and §9 prose, and passes live."""
    _ensure_repo_on_sys_path()
    from manual.engine.sectors import boundary_sadar
    from manual.engine.ternary import ChiralPair4, TRIT_ALPHA, TRIT_DWELL, TRIT_HINGE

    # 1a. Live ChiralPair4 runtime verification: both seated duad and open duon carry 0_H (TRIT_HINGE)
    seated = ChiralPair4.from_lanes(TRIT_ALPHA, TRIT_HINGE)
    open_duon = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_HINGE)
    hinge_free_wrong = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_DWELL)

    _check_eq(seated.has_hinge, True, "seated_duad_pair.has_hinge")
    _check_eq(seated.lo_lane, TRIT_ALPHA, "seated_duad_pair.lo_lane")
    _check_eq(seated.hi_lane, TRIT_HINGE, "seated_duad_pair.hi_lane")
    _check_eq(seated.net_charge, 1, "seated_duad_pair.net_charge")

    _check_eq(open_duon.has_hinge, True, "open_duon_pair.has_hinge")
    _check_eq(open_duon.lo_lane, TRIT_DWELL, "open_duon_pair.lo_lane")
    _check_eq(open_duon.hi_lane, TRIT_HINGE, "open_duon_pair.hi_lane")
    _check_eq(open_duon.net_charge, 0, "open_duon_pair.net_charge")
    _check_eq(hinge_free_wrong.has_hinge, False, "control (TRIT_DWELL, TRIT_DWELL) has_hinge")

    # 1b. Source verification in manual/engine/sectors/boundary_sadar.py
    bs_src = _read_text("manual/engine/sectors/boundary_sadar.py")
    _check(
        "seated_duad_pair = ChiralPair4.from_lanes(TRIT_ALPHA, TRIT_HINGE)" in bs_src,
        "boundary_sadar.py missing seated_duad_pair = ChiralPair4.from_lanes(TRIT_ALPHA, TRIT_HINGE)",
    )
    _check(
        "open_duon_pair = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_HINGE)" in bs_src,
        "boundary_sadar.py missing open_duon_pair = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_HINGE)",
    )
    _check(
        "open_duon_pair = ChiralPair4.from_lanes(TRIT_DWELL, TRIT_DWELL)" not in bs_src,
        "boundary_sadar.py still encodes hinge-free open_duon_pair(TRIT_DWELL, TRIT_DWELL)",
    )
    _check(
        "seated_duad_pair.has_hinge" in bs_src and "and open_duon_pair.has_hinge" in bs_src,
        "boundary_sadar.py must require has_hinge on both seated_duad_pair and open_duon_pair",
    )

    # 1c. Source verification in crates/aod-core/src/sadar_sim.rs
    rs_src = _read_text("crates/aod-core/src/sadar_sim.rs")
    _check(
        "let seated_duad_pair = ChiralPair4::from_lanes(TRIT_ALPHA, TRIT_HINGE)?;" in rs_src,
        "sadar_sim.rs missing seated_duad_pair = ChiralPair4::from_lanes(TRIT_ALPHA, TRIT_HINGE)?",
    )
    _check(
        "let open_duon_pair = ChiralPair4::from_lanes(TRIT_DWELL, TRIT_HINGE)?;" in rs_src,
        "sadar_sim.rs missing open_duon_pair = ChiralPair4::from_lanes(TRIT_DWELL, TRIT_HINGE)?",
    )
    _check(
        "ChiralPair4::from_lanes(TRIT_DWELL, TRIT_DWELL)" not in rs_src,
        "sadar_sim.rs still encodes hinge-free ChiralPair4::from_lanes(TRIT_DWELL, TRIT_DWELL)",
    )
    _check(
        "!seated_duad_pair.has_hinge()" in rs_src and "|| !open_duon_pair.has_hinge()" in rs_src,
        "sadar_sim.rs must guard has_hinge() on both seated_duad_pair and open_duon_pair",
    )

    # 1d. Manuscript verification in 01_rest_energy_prediction.typ (and optional build-time .tex when present)
    rest_typ = _read_text("typst/manual/sections/01_rest_energy_prediction.typ")
    rest_surfaces = [("01_rest_energy_prediction.typ", rest_typ)]
    if REPO_ROOT.joinpath("latex", "manual", "sections", "01_rest_energy_prediction.tex").is_file():
        rest_surfaces.append(("01_rest_energy_prediction.tex", _read_text("latex/manual/sections/01_rest_energy_prediction.tex")))
    for label, txt in rest_surfaces:
        _check(
            re.search(r"structural\s+\$?0_H\$?\s+absent", txt, re.IGNORECASE) is None,
            f"{label} still contains forbidden 'structural 0_H absent' claim",
        )
        _check(
            "seven non-null recurring support" in txt,
            f"{label} missing clarification of 'seven non-null recurring support' periods",
        )
        _check(
            "open/null lineage" in txt,
            f"{label} missing clarification of 'open/null lineage' 0 in eight-lineage tally",
        )
    _check(
        "preserves the mandatory structural hinge $0_H$ in both states" in rest_typ,
        "01_rest_energy_prediction.typ missing explicit preservation of structural hinge 0_H in both states",
    )
    _check(
        "unseated dwell lane $0_D$ with $0_H$" in rest_typ,
        "01_rest_energy_prediction.typ missing E2^0 open-seat duon description (0_D with 0_H)",
    )

    # 1e. Live execution of eval_sadar_hadron_debris_and_higgs_saddle & eval_sadar_rest_energy_atlas
    res = boundary_sadar.eval_sadar_hadron_debris_and_higgs_saddle(
        {"parent_p": 3, "parent_q": 3, "C3_channel": 3}
    )
    _assert_no_float_values(res, "eval_sadar_hadron_debris_and_higgs_saddle")
    _check_eq(res["debris_core_support"], "3:2", "debris_core_support")
    _check_eq(res["debris_Pi"], 10, "debris_Pi")
    _check_eq(res["debris_RD"], 21, "debris_RD")
    _check_eq(res["selected_higgs_candidate"], "3:3:7_yro", "selected_higgs_candidate")
    _check_eq(res["c6_c8_midpoint_survivors"], ["3:2:7", "3:3:7", "3:4:7"], "c6_c8_midpoint_survivors")
    _check_eq(res["frozen_map_MeV"], 124928, "frozen_map_MeV")

    ladder = res["debris_ladder"]
    _check(isinstance(ladder, list) and len(ladder) == 4, "debris_ladder must contain 4 species")
    by_sp = {row["species"]: row for row in ladder}
    _check_eq(by_sp["B_pm"]["shell_state"], "E2_pm_seated_duad", "B_pm shell_state")
    _check_eq(by_sp["B_pm"]["chi_shell"], 1, "B_pm chi_shell")
    _check_eq(by_sp["B_0"]["shell_state"], "E2_0_open_duon", "B_0 shell_state")
    _check_eq(by_sp["B_0"]["chi_shell"], 0, "B_0 chi_shell")
    _check_eq(by_sp["B_s0"]["chi_shell"], 0, "B_s0 chi_shell")
    _check_eq(by_sp["B_c_pm"]["chi_shell"], 1, "B_c_pm chi_shell")

    # Adversarial negative input rejection
    _expect_raises(
        ValueError,
        lambda: boundary_sadar.eval_sadar_hadron_debris_and_higgs_saddle(
            {"parent_p": 2, "parent_q": 3, "C3_channel": 3}
        ),
        "eval_sadar_hadron_debris_and_higgs_saddle invalid parent_p",
        match="expected 3:3 parent",
    )

    atlas = boundary_sadar.eval_sadar_rest_energy_atlas({})
    _assert_no_float_values(atlas, "eval_sadar_rest_energy_atlas")
    _check_eq(atlas["common_bit_window_span"], 8160, "atlas common_bit_window_span")
    _check_eq(atlas["summed_lineage_closures"], 9104, "atlas summed_lineage_closures")
    _check_eq(
        atlas["eight_lineage_closure_counts"],
        [0, 60, 136, 408, 1020, 1360, 2040, 4080],
        "atlas eight_lineage_closure_counts (open/null 0 + 7 non-null)",
    )


# =============================================================================
# 2. B2, B3, B5: Main §6 PR #55 AF / Firewall / Notation & 8,961-Byte Prefix
# =============================================================================


def test_qa_p7_b2_b3_b5_main_s6_prefix_af_firewall_and_notation() -> None:
    """Verify Main §6 exact byte 0..8961 prefix SHA-256 and PR #55 AF/firewall/notation fixes."""
    typ_path = REPO_ROOT.joinpath(*MAIN_S6_TYP_REL.split("/"))
    raw = typ_path.read_bytes()
    _check(len(raw) > MAIN_S6_PREFIX_BYTES, f"{MAIN_S6_TYP_REL} shorter than 8,961-byte prefix")

    prefix_bytes = raw[:MAIN_S6_PREFIX_BYTES]
    suffix_text = raw[MAIN_S6_PREFIX_BYTES:].decode("utf-8")
    full_typ = raw.decode("utf-8")
    tex_path = REPO_ROOT.joinpath(*MAIN_S6_TEX_REL.split("/"))
    full_tex = _read_text(MAIN_S6_TEX_REL) if tex_path.is_file() else None

    # Exact byte 0..8961 prefix preservation
    _check_eq(len(prefix_bytes), MAIN_S6_PREFIX_BYTES, "Main §6 prefix byte length")
    _check_eq(_sha256_bytes(prefix_bytes), MAIN_S6_PREFIX_SHA256, "Main §6 prefix SHA-256")

    # B2/B5: eq:higher-scope-fusion (never eq:link-closure-ladder)
    _check(
        suffix_text.count('#eqref("eq:higher-scope-fusion")') >= 3,
        "Main §6 suffix must cite eq:higher-scope-fusion in Setup, Derivation, and Provenance",
    )
    _check("eq:link-closure-ladder" not in full_typ, "Main §6 Typst still cites wrong eq:link-closure-ladder")
    if full_tex is not None:
        _check("eq:link-closure-ladder" not in full_tex, "Main §6 LaTeX still cites wrong eq:link-closure-ladder")

    # B2: Base case R^(arrow.t (0)) := R^(upright("inner")) and nonempty V_k guard
    _check(
        suffix_text.count('R^(arrow.t (0)) := R^(upright("inner"))') >= 3,
        "Main §6 suffix must declare base case R^(arrow.t (0)) := R^(upright('inner'))",
    )
    _check(
        suffix_text.count("cal(V)_k eq.not emptyset") >= 4,
        "Main §6 suffix must guard cal(V)_k eq.not emptyset across Setup/Equation/Derivation",
    )
    _check(
        "cal(V)_k = emptyset" in suffix_text,
        "Main §6 suffix must explicitly address the empty cal(V)_k = emptyset boundary case",
    )

    # B3/B5: kappa boundary controls and u_t^(upright("ch")) (never tau_t)
    for req_tok in (
        "kappa^lr((1))",
        "kappa^lr((2))",
        "kappa^lr((a))_1",
        "kappa^lr((a))_2",
        'u_t^(upright("ch"))',
    ):
        _check(req_tok in suffix_text, f"Main §6 suffix missing required notation token: {req_tok!r}")
    _check("tau_t" not in suffix_text, "Main §6 suffix still contains forbidden tau_t notation")
    if full_tex is not None:
        _check(r"\tau_t" not in full_tex, "Main §6 LaTeX still contains forbidden \\tau_t notation")

    # B3: Q-field closure proof (never false "lie in Z and Z_{>0}" claim)
    _check(
        "Because $bb(Q)$ is\nclosed under finite addition, subtraction, absolute value, negation, and\ndivision by nonzero elements"
        in suffix_text
        or "Because $bb(Q)$ is closed under finite addition, subtraction, absolute value, negation, and division by nonzero elements"
        in re.sub(r"\s+", " ", suffix_text),
        "Main §6 suffix missing explicit Q-field closure proof",
    )
    norm_typ = re.sub(r"\s+", " ", full_typ)
    norm_tex = re.sub(r"\s+", " ", full_tex) if full_tex is not None else None
    _check(
        "lie in $bb(Z)$ and $bb(Z)_(> 0)$" not in norm_typ,
        "Main §6 Typst still contains false 'lie in $bb(Z)$ and $bb(Z)_(> 0)$' claim",
    )
    if norm_tex is not None:
        _check(
            r"lie in $\mathbb{Z}$ and $\mathbb{Z}_{>0}$" not in norm_tex,
            "Main §6 LaTeX still contains false 'lie in Z and Z_{>0}' claim",
        )

    # B2/B5: Strict Main/Manual firewall — zero forbidden implementation/external phrases
    forbidden_main_phrases = (
        "retained bytes",
        "external world state",
        "closed-loop sensory",
        "recorded playback",
    )
    for phrase in forbidden_main_phrases:
        _check(
            phrase not in norm_typ.lower(),
            f"Main §6 Typst leaked forbidden Manual/implementation phrase: {phrase!r}",
        )
        if norm_tex is not None:
            _check(
                phrase not in norm_tex.lower(),
                f"Main §6 LaTeX leaked forbidden Manual/implementation phrase: {phrase!r}",
            )


# =============================================================================
# 3. B4: RC-034 Cut 33 Matched Boundary, RC-025 Dwell/Cuts & 17-Sector Atlas
# =============================================================================


def test_qa_p7_b4_rc034_cut33_rc025_dwell_cuts_and_17_sector_atlas() -> None:
    """Verify RC-034 Cut 33 (0/1 vs 0/1), RC-025 cut-1 dwell & cut-2 flip, 00_dec_ledger, and 17-sector atlas."""
    # 3a. RC-034 CSV Cut 33 matched boundary
    aw_csv_path = REPO_ROOT.joinpath(
        "manual", "data", "boundary_sadar", "awareness_operativity_dec_walk.csv"
    )
    aw_csv_text = aw_csv_path.read_text(encoding="utf-8")
    _check("1/1 vs 0/1" not in aw_csv_text, "awareness_operativity_dec_walk.csv still contains stale '1/1 vs 0/1'")
    with aw_csv_path.open("r", encoding="utf-8", newline="") as fh:
        aw_rows = list(csv.DictReader(fh))
    cut33_rows = [r for r in aw_rows if r["cut_k"] == "33"]
    _check_eq(len(cut33_rows), 1, "awareness_operativity_dec_walk.csv Cut 33 row count")
    _check_eq(cut33_rows[0]["branch_mode"], "matched_boundary_p1", "Cut 33 branch_mode")
    _check_eq(cut33_rows[0]["current_J"], "0/1 vs 0/1", "Cut 33 current_J matched pre-response boundary")

    # 3b. awareness_matched_operativity_feynman.typ: S_(33) and k' = 34 > k = 24
    aw_fig = _read_text("typst/lib/figures/manual/awareness_matched_operativity_feynman.typ")
    _check('op("Op")_e^(O, H)(S_(33)) = 1' in aw_fig, "awareness_matched_operativity_feynman.typ missing S_(33)")
    _check("k' = 34 > k = 24" in aw_fig, "awareness_matched_operativity_feynman.typ missing k' = 34 > k = 24")
    _check('op("Op")_e^(O, H)(S_(34))' not in aw_fig, "awareness_matched_operativity_feynman.typ still has stale S_(34)")

    # 3c. RC-025 CSV Cut 1 optional dwell (never 0_H_seated) and Cut 2 flip
    dec_csv_path = REPO_ROOT.joinpath(
        "manual", "data", "boundary_sadar", "dec_chiral_flip_continuous_walk.csv"
    )
    dec_csv_text = dec_csv_path.read_text(encoding="utf-8")
    _check("0_H_seated" not in dec_csv_text, "dec_chiral_flip_continuous_walk.csv still contains stale '0_H_seated'")
    _check(
        "dwell,0_D_optional,optional_dwell_before_block" in dec_csv_text,
        "dec_chiral_flip_continuous_walk.csv missing 'dwell,0_D_optional,optional_dwell_before_block'",
    )
    with dec_csv_path.open("r", encoding="utf-8", newline="") as fh:
        dec_rows = list(csv.DictReader(fh))
    c1_dwell = [r for r in dec_rows if r["cut"] == "1" and r["slot_e"] == "e2" and r["sigma"] == "0"]
    _check_eq(len(c1_dwell), 1, "RC-025 Cut 1 optional dwell row count")
    _check_eq(c1_dwell[0]["route"], "dwell", "RC-025 Cut 1 dwell route")
    _check_eq(c1_dwell[0]["chirality_state"], "0_D_optional", "RC-025 Cut 1 chirality_state")
    _check_eq(c1_dwell[0]["audit_note"], "optional_dwell_before_block", "RC-025 Cut 1 audit_note")
    c2_flip = [r for r in dec_rows if r["cut"] == "2" and r["route"] == "slide_tunnel"]
    _check_eq(len(c2_flip), 1, "RC-025 Cut 2 slide_tunnel flip row count")
    _check_eq(c2_flip[0]["scope_B"], "B_flip|2", "RC-025 Cut 2 flip scope_B")

    # 3d. dec_hinge_slide_chiral_vertex.typ aligns flip to Cut 2 (B_flip|2)
    dec_fig = _read_text("typst/lib/figures/manual/dec_hinge_slide_chiral_vertex.typ")
    _check("0_H_seated" not in dec_fig, "dec_hinge_slide_chiral_vertex.typ contains stale 0_H_seated")
    _check('B_(upright("flip")) bar.v 2' in dec_fig, "dec_hinge_slide_chiral_vertex.typ missing B_flip|2 alignment")
    _check('B_(upright("flip")) bar.v 3' not in dec_fig, "dec_hinge_slide_chiral_vertex.typ still aligns flip to cut 3")
    _check(
        'commits at cut $2$ ($B_(upright("flip")) bar.v 2$) ahead of cut-$3$ Disoma Stokes ($B_(upright("disoma")) bar.v 3$)'
        in dec_fig,
        "dec_hinge_slide_chiral_vertex.typ missing explicit cut-2 flip / cut-3 Disoma Stokes alignment",
    )

    # 3e. 00_dec_ledger.typ declares cut-frame t and uses Multi-cut
    dec_typ = _read_text("typst/manual/sections/00_dec_ledger.typ")
    idx_decl = dec_typ.find("Declare a discrete cut index $t in bb(Z)_(gt.eq 0)$.")
    idx_use = dec_typ.find("At cut $B bar.v t$")
    _check(idx_decl != -1, "00_dec_ledger.typ missing declaration of discrete cut index t")
    _check(idx_use != -1 and idx_decl < idx_use, "00_dec_ledger.typ must declare cut-frame t before first use B|t")
    _check(
        "== Multi-cut $Q_4$ chiral-flip walk and Disoma Stokes balance <manual:dec-ledger:chiral-flips>" in dec_typ,
        "00_dec_ledger.typ missing 'Multi-cut' heading for chiral-flip walk",
    )
    _check("Three-cut" not in dec_typ, "00_dec_ledger.typ still contains stale 'Three-cut' heading")

    # 3f. registry_engine_coverage_atlas.typ binds verified sectors live from engine_golden_registry_live.csv
    atlas_fig = _read_text("typst/lib/figures/manual/registry_engine_coverage_atlas.typ")
    _check(
        "/manual/data/boundary_sadar/engine_golden_registry_live.csv" in atlas_fig,
        "registry_engine_coverage_atlas.typ missing live engine_golden_registry_live.csv binding",
    )
    _check("$#n-sectors$ verified sectors" in atlas_fig, "registry_engine_coverage_atlas.typ missing live '$#n-sectors$ verified sectors'")
    _check(
        "$18$ manual/data/ subdirs" in atlas_fig,
        "registry_engine_coverage_atlas.typ missing '$18$ manual/data/ subdirs'",
    )
    _check("$16$ verified sectors" not in atlas_fig, "registry_engine_coverage_atlas.typ still states stale 16 sectors")


# =============================================================================
# 4. Moderates #1d-#1f: DFT Note, AOD-Net Caveat & kappa Subscripts, Scope Stacks
# =============================================================================


def test_qa_p7_moderates_1d_1e_1f_dft_awareness_and_scope() -> None:
    """Verify Moderates #1d (DFT unnormalized note), #1e (AOD-Net caveat & kappa), and #1f (00_scope App. A/C)."""
    # 4a. Moderate #1d: 00_native_closure_wave_temporal_fixtures.typ unnormalized DFT sum note
    ncw_typ = _read_text("typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ")
    ncw_norm = re.sub(r"\s+", " ", ncw_typ)
    _check(
        "unnormalized DFT sum $N hat(x) = (0, 2, 0, 2)$ (equivalently $1 slash N$-normalized $hat(x) = (0, 1 slash 2, 0, 1 slash 2)$)"
        in ncw_norm,
        "00_native_closure_wave_temporal_fixtures.typ missing unnormalized DFT sum clarification note",
    )

    # 4b. Moderate #1e: 00_awareness_fixtures.typ AOD-Net external-repo caveat & kappa subscripts (zero lambda_bip)
    aw_typ = _read_text("typst/manual/sections/00_awareness_fixtures.typ")
    aw_tex_p = REPO_ROOT.joinpath("latex", "manual", "sections", "00_awareness_fixtures.tex")
    aw_tex = _read_text("latex/manual/sections/00_awareness_fixtures.tex") if aw_tex_p.is_file() else None
    aw_norm = re.sub(r"\s+", " ", aw_typ)
    _check(
        'Within this repository, that #raw("AOD-Net") trace is a carried external-repo provenance record and is not replayed locally by #raw("aod_awareness_octaves_reos.py --check-data")'
        in aw_norm,
        "00_awareness_fixtures.typ missing AOD-Net carried external-repo non-local-replay caveat",
    )
    for req_tok in (
        'lambda_(kappa^lr((1)))(rho_(upright("cell")) ; 4, 8) = 1 slash 32',
        'lambda_(kappa^lr((2)))(rho_(upright("bip")) ; 10, 20) = 1 slash 200',
        'lambda_(kappa^lr((2)))(rho_(upright("shed")) ; 10, 20) = 1 slash 100',
    ):
        _check(req_tok in aw_typ, f"00_awareness_fixtures.typ missing kappa-subscript REOS notation: {req_tok!r}")
    for bad_tok in ("lambda_bip", 'lambda_(upright("bip"))', "lambda_shed", 'lambda_(upright("shed"))', "lambda_cap"):
        _check(bad_tok not in aw_typ, f"00_awareness_fixtures.typ contains forbidden legacy {bad_tok!r}")
    if aw_tex is not None:
        for bad_tex in (r"\lambda_{\mathrm{bip}}", r"\lambda_{\mathrm{shed}}", r"\lambda_{\mathrm{cap}}", r"\lambda_bip"):
            _check(bad_tex not in aw_tex, f"00_awareness_fixtures.tex contains forbidden legacy {bad_tex!r}")

    # 4c. Moderate #1f: 00_scope.typ App. A (B_split) & App. C (B_lattice) five-boundary stacks
    scope_typ = _read_text("typst/manual/sections/00_scope.typ")
    scope_lines = scope_typ.splitlines()
    app_a_rows = [ln for ln in scope_lines if "[App. A" in ln]
    app_c_rows = [ln for ln in scope_lines if "[App. C" in ln]
    _check_eq(len(app_a_rows), 1, "00_scope.typ live [App. A table row count")
    _check_eq(len(app_c_rows), 1, "00_scope.typ live [App. C table row count")
    live_app_a_row = app_a_rows[0]
    live_app_c_row = app_c_rows[0]

    app_a_math_cells = re.findall(r"\$([^$]+)\$", live_app_a_row)
    app_c_math_cells = re.findall(r"\$([^$]+)\$", live_app_c_row)
    _check_eq(len(app_a_math_cells), 1, "00_scope.typ live [App. A row math stack count")
    _check_eq(len(app_c_math_cells), 1, "00_scope.typ live [App. C row math stack count")
    live_app_a_stack = app_a_math_cells[0]
    live_app_c_stack = app_c_math_cells[0]

    _check("[App. A Shedding]" in live_app_a_row, "00_scope.typ live App. A row label mismatch")
    _check("[App. C 3D phase]" in live_app_c_row, "00_scope.typ live App. C row label mismatch")
    for tok in (
        'B_(upright("span"))',
        'B_(upright("clip"))',
        'B_(upright("shed"))',
        'B_(upright("split"))',
        'B_(upright("ext"))',
    ):
        _check(tok in live_app_a_stack, f"00_scope.typ live App. A five-boundary stack missing {tok!r}")
    for tok in (
        'B_(upright("lattice"))',
        "B_(Delta x)",
        "B_(Q mod 5)",
        "B_(delta_3)",
        'B_(upright("ext"))',
    ):
        _check(tok in live_app_c_stack, f"00_scope.typ live App. C five-boundary stack missing {tok!r}")
    _check_eq(live_app_a_row.count("arrow.r"), 4, "00_scope.typ live App. A row arrow.r count (5 boundaries)")
    _check_eq(live_app_c_row.count("arrow.r"), 4, "00_scope.typ live App. C row arrow.r count (5 boundaries)")
    _check_eq(live_app_a_stack.count("arrow.r"), 4, "00_scope.typ live App. A stack arrow.r count (5 boundaries)")
    _check_eq(live_app_c_stack.count("arrow.r"), 4, "00_scope.typ live App. C stack arrow.r count (5 boundaries)")


# =============================================================================
# 5. B6 & B8: verify_typst_parity.py Gate B & Gate C Hardening
# =============================================================================


def test_qa_p7_b6_b8_verify_typst_parity_gate_b_and_gate_c_hardening(tmp_path: Path) -> None:
    """Verify B8 Gate B hardening (live negative controls on 00_scope.tex & compacted Main) & B6 Gate C helpers."""
    vtp = _load_script_module("qa_p7_verify_typst_parity", "scripts/verify_typst_parity.py")
    mat = _load_script_module("qa_p7_materialize_latex_baseline", "scripts/materialize_latex_baseline.py")
    vtp_src = _read_text("scripts/verify_typst_parity.py")
    manifest = _load_json("typst/manifest.json")

    # 5a. B8: GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS == 3 and wildcard completely removed
    _check_eq(
        len(vtp.GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS),
        3,
        "len(GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS)",
    )
    _check_eq(
        {row[0] for row in vtp.GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS},
        {
            "manual/sections/00_scope.tex",
            "manual/sections/01_rest_energy_prediction.tex",
            "manual/sections/06_field_dynamics_applications.tex",
        },
        "GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS target file set",
    )
    _check(
        "yg_toks[j1] in b_tex_math_set" not in vtp_src and "b_tex_math_set" not in vtp_src,
        "verify_typst_parity.py still contains removed Gate B wildcard 'yg_toks[j1] in b_tex_math_set'",
    )

    # 5b. B8: Compacted Main units math sequence SHA-256 & qualifier count pins (live parity + live Gate B negative controls)
    _check_eq(vtp.POST_BASELINE_COMPACTED_MAIN_UNITS, COMPACTED_MAIN_UNITS, "POST_BASELINE_COMPACTED_MAIN_UNITS")
    _check_eq(
        frozenset(vtp.POST_BASELINE_COMPACTED_MAIN_MATH_SEQ_SHA256.keys()),
        COMPACTED_MAIN_UNITS,
        "POST_BASELINE_COMPACTED_MAIN_MATH_SEQ_SHA256 keys",
    )
    _check_eq(
        frozenset(vtp.POST_BASELINE_COMPACTED_MAIN_QUALIFIER_COUNTS.keys()),
        COMPACTED_MAIN_UNITS,
        "POST_BASELINE_COMPACTED_MAIN_QUALIFIER_COUNTS keys",
    )

    for typ_rel in sorted(COMPACTED_MAIN_UNITS):
        raw_txt = _read_text(typ_rel)
        y_toks, y_unsup = vtp.extract_typst_ordered(raw_txt, typ_rel, root=REPO_ROOT)
        _check_eq(y_unsup, [], f"unsupported Typst math in compacted Main unit {typ_rel}")
        y_math_seq = [vtp._math_ast_sha256(tk) for tk in y_toks if tk[0] == "MATH"]
        _check(len(y_math_seq) >= 2, f"unexpectedly few math tokens in {typ_rel}")
        live_seq_sha = _sha256_bytes("\n".join(y_math_seq).encode("utf-8"))
        pinned_sha = vtp.POST_BASELINE_COMPACTED_MAIN_MATH_SEQ_SHA256[typ_rel]
        _check_eq(live_seq_sha, pinned_sha, f"live math seq SHA-256 for {typ_rel}")

        live_quals = {q: 0 for q in vtp.SCIENTIFIC_QUALIFIERS}
        for tk in y_toks:
            if tk[0] == "W":
                lw = tk[1].lower()
                if lw in live_quals:
                    live_quals[lw] += 1
        pinned_quals = vtp.POST_BASELINE_COMPACTED_MAIN_QUALIFIER_COUNTS[typ_rel]
        _check_eq(live_quals, pinned_quals, f"live scientific qualifier counts for {typ_rel}")

    # Materialize immutable 98ddfa0 baseline once and build 3 symlink-free isolated sandboxes for live Gate B invocations
    b_root = tmp_path.joinpath("baseline_98ddfa0")
    mat.materialize_baseline(REPO_ROOT, b_root)

    # Confirm the target math token in 00_scope.tex has its canonical Typst counterpart inside 98ddfa0 b_tex_math_set
    # (the exact corruption class that the removed wildcard `yg_toks[j1] in b_tex_math_set` previously bypassed).
    base_scope_tex = b_root.joinpath("manual", "sections", "00_scope.tex").read_text(encoding="utf-8")
    base_scope_toks, base_scope_unsup = vtp.extract_tex_ordered(base_scope_tex, "manual/sections/00_scope.tex")
    _check_eq(base_scope_unsup, [], "unsupported math in 98ddfa0 baseline manual/sections/00_scope.tex")
    base_scope_math_set = {tk for tk in base_scope_toks if tk[0] == "MATH"}
    canon_sigma_tok = ("MATH", ("sym", "sigma"))
    _check(
        canon_sigma_tok in base_scope_math_set,
        "expected canonical ('MATH', ('sym', 'sigma')) in 98ddfa0 baseline 00_scope.tex math set",
    )
    _check(
        ("manual/sections/00_scope.tex", ("MATH", ("num", "999")), canon_sigma_tok)
        not in vtp.GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS,
        "corrupted 00_scope.tex math pair must not appear in GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS",
    )

    has_latex_tree = REPO_ROOT.joinpath("latex", "GENERATION_MANIFEST.json").is_file()

    # Negative Control 1 (B8 wildcard removal): 1-token math corruption in latex/manual/sections/00_scope.tex (when generated latex/ exists)
    gate_b_jobs: list[tuple[Path, Path, dict[str, Any], bool]] = []
    if has_latex_tree:
        sb_tex = _copy_gate_b_sandbox(tmp_path.joinpath("gb_corrupt_scope_tex"), include_latex=True)
        scope_tex_path = sb_tex.joinpath("latex", "manual", "sections", "00_scope.tex")
        orig_scope_tex = scope_tex_path.read_text(encoding="utf-8")
        _check(orig_scope_tex.count(r"$\sigma$") >= 1, "latex/manual/sections/00_scope.tex missing $\\sigma$")
        scope_tex_path.write_text(orig_scope_tex.replace(r"$\sigma$", r"$999$", 1), encoding="utf-8")
        gate_b_jobs.append((sb_tex, b_root, manifest, True))

    # Negative Control 2 (B8 compacted Main math-seq SHA-256): swap $gamma$ and $B$ in 05_curl_closure_duon_current.typ
    sb_seq = _copy_gate_b_sandbox(tmp_path.joinpath("gb_compacted_main_seq"), include_latex=False)
    curl_seq_path = sb_seq.joinpath("typst", "sections", "05_curl_closure_duon_current.typ")
    orig_curl_typ = curl_seq_path.read_text(encoding="utf-8")
    _check_eq(orig_curl_typ.count("$gamma$"), 1, "05_curl_closure_duon_current.typ $gamma$ count")
    _check_eq(orig_curl_typ.count("$B$"), 1, "05_curl_closure_duon_current.typ $B$ count")
    swapped_curl = (
        orig_curl_typ.replace("$gamma$", "@@QA_SWAP_TMP@@", 1)
        .replace("$B$", "$gamma$", 1)
        .replace("@@QA_SWAP_TMP@@", "$B$", 1)
    )
    curl_seq_path.write_text(swapped_curl, encoding="utf-8")

    # Negative Control 3 (B8 compacted Main qualifier counts): remove/change 'not' in 05_curl_closure_duon_current.typ
    sb_qual = _copy_gate_b_sandbox(tmp_path.joinpath("gb_compacted_main_qual"), include_latex=False)
    curl_qual_path = sb_qual.joinpath("typst", "sections", "05_curl_closure_duon_current.typ")
    qual_target = "not an extra primitive distinction"
    _check_eq(orig_curl_typ.count(qual_target), 1, "05_curl_closure_duon_current.typ qualifier target phrase count")
    curl_qual_path.write_text(
        orig_curl_typ.replace(qual_target, "merely an extra primitive distinction", 1),
        encoding="utf-8",
    )

    gate_b_jobs.extend([
        (sb_seq, b_root, manifest, False),
        (sb_qual, b_root, manifest, False),
    ])
    if "fork" in multiprocessing.get_all_start_methods():
        mp_ctx = multiprocessing.get_context("fork")
        with concurrent.futures.ProcessPoolExecutor(max_workers=2, mp_context=mp_ctx) as pool:
            gate_b_results = list(pool.map(_invoke_gate_b_expect_value_error, gate_b_jobs))
    else:
        gate_b_results = [_invoke_gate_b_expect_value_error(job) for job in gate_b_jobs]

    res_idx = 0
    if has_latex_tree:
        tex_raised, tex_msg = gate_b_results[res_idx]
        res_idx += 1
        _check(tex_raised, "Gate B unexpectedly accepted 1-token math corruption in latex/manual/sections/00_scope.tex")
        _check(
            "Generated LaTeX vs Typst ordered content/math parity mismatch" in tex_msg
            and "manual/sections/00_scope.tex" in tex_msg,
            f"Gate B wildcard negative control raised unexpected ValueError: {tex_msg!r}",
        )

    seq_raised, seq_msg = gate_b_results[res_idx]
    _check(seq_raised, "Gate B unexpectedly accepted math-sequence swap in typst/sections/05_curl_closure_duon_current.typ")
    _check(
        "Ordered content/math parity mismatch" in seq_msg
        and "math AST sequence digest changed in compacted Main unit" in seq_msg
        and "05_curl_closure_duon_current.typ" in seq_msg,
        f"Gate B compacted Main math-seq negative control raised unexpected ValueError: {seq_msg!r}",
    )

    qual_raised, qual_msg = gate_b_results[res_idx + 1]
    _check(qual_raised, "Gate B unexpectedly accepted qualifier mutation in typst/sections/05_curl_closure_duon_current.typ")
    _check(
        "Ordered content/math parity mismatch" in qual_msg
        and "scientific qualifier count mismatch" in qual_msg
        and "05_curl_closure_duon_current.typ" in qual_msg,
        f"Gate B compacted Main qualifier negative control raised unexpected ValueError: {qual_msg!r}",
    )

    # 5c. B6: Verify all extracted Gate C has_baselines=True helpers exist and enforce positive + negative checks
    required_gate_c_helpers = (
        "_expected_post_baseline_float_delta",
        "_verify_baseline_float_number_sets",
        "_extract_tex_baseline_anchor_numbers",
        "_verify_resolved_anchor_presence",
        "_verify_rendered_glyph_parity",
        "_verify_rendered_citation_sequence",
        "_verify_manual_mainref_displays",
        "_verify_outline_hierarchy_against_baseline",
        "_verify_gotor_peer_destinations",
        "_check_rendered_prose_clauses",
    )
    for fn_name in required_gate_c_helpers:
        _check(
            callable(getattr(vtp, fn_name, None)),
            f"verify_typst_parity.py missing extracted Gate C helper: {fn_name}",
        )

    # Helper 1 & 2: _expected_post_baseline_float_delta & _verify_baseline_float_number_sets
    _check_eq(vtp._expected_post_baseline_float_delta("main", "Table"), 4, "Main Table float delta")
    _check_eq(vtp._expected_post_baseline_float_delta("main", "Figure"), 2, "Main Figure float delta")
    man_tbl_delta = vtp._expected_post_baseline_float_delta("manual", "Table")
    man_fig_delta = vtp._expected_post_baseline_float_delta("manual", "Figure")
    _check_eq(man_tbl_delta, 27, "Manual Table float delta")
    _check_eq(man_fig_delta, 22, "Manual Figure float delta")

    base_man_tbls = [i for i in range(1, 44) if i not in (2, 3)]
    cand_man_tbls = [i for i in range(1, 71) if i not in (3, 5)]
    vtp._verify_baseline_float_number_sets(
        "manual",
        "Table",
        base_man_tbls,
        cand_man_tbls,
        peer_cand_nums=cand_man_tbls,
        base_uncaptioned_slots=(2, 3),
        cand_uncaptioned_slots=(3, 5),
    )
    _expect_raises(
        ValueError,
        lambda: vtp._verify_baseline_float_number_sets(
            "manual", "Figure", list(range(1, 35)), list(range(1, 55))
        ),
        "float_number_sets wrong figure delta",
        match="count delta mismatch",
    )
    _expect_raises(
        ValueError,
        lambda: vtp._verify_baseline_float_number_sets(
            "main", "Table", [1, 2, 3], [1, 2, 3, 4, 5, 6, 7], peer_cand_nums=[1, 2]
        ),
        "float_number_sets peer mismatch",
        match="mismatch between Typst and generated LaTeX",
    )

    # Helper 3 & 4: _extract_tex_baseline_anchor_numbers & _verify_resolved_anchor_presence
    main_reg = _load_json("typst/lib/main_registry.json")
    main_reg_entries = main_reg["entries"]
    _check_eq(len(main_reg_entries), 478, "main_registry.json entries count")
    if has_latex_tree:
        gen_main_anchors = vtp._extract_tex_baseline_anchor_numbers(REPO_ROOT.joinpath("latex"), "main")
        _check_eq(len(gen_main_anchors), 478, "extracted latex/main anchor count")
        _check_eq(
            set(gen_main_anchors.keys()),
            set(main_reg_entries.keys()),
            "extracted latex/main anchor key set vs main_registry.json",
        )
        for lbl, ent in main_reg_entries.items():
            _check_eq(
                gen_main_anchors[lbl],
                (ent["kind"], str(ent["number"])),
                f"latex/main anchor parity vs main_registry.json for {lbl}",
            )

    sample_entries = {
        "eq:awareness-iterated-carriage": {"kind": "equation", "number": "168"},
        "eq:m3-cubical-boundary": {"kind": "equation", "number": "172"},
        "subsec:awareness-octaves": {"kind": "subsection", "number": "6.6"},
    }
    anc_ok = vtp._verify_resolved_anchor_presence(
        "main",
        sample_entries,
        cand_flat="6.6 Octaves (168) and (172)",
        base_flat="pre-baseline has (169)",
    )
    _check_eq(anc_ok, {"candidate_anchors_verified": 3, "baseline_anchors_verified": 1}, "resolved anchor check")
    _expect_raises(
        ValueError,
        lambda: vtp._verify_resolved_anchor_presence(
            "main", sample_entries, cand_flat="6.6 (168) (172)", base_flat="missing eq169"
        ),
        "resolved_anchor_presence missing pre-baseline shifted eq",
        match="absent from historical baseline PDF",
    )

    # Helper 5: _verify_rendered_glyph_parity
    def _synth(counts: dict[str, int]) -> str:
        return " ".join(ch * cnt for ch, cnt in counts.items())

    main_g = dict(vtp.POST_BASELINE_CANDIDATE_GLYPH_COUNTS["main"])
    main_g_base = dict(main_g)
    main_g_base["\u2194"] = main_g_base["\u2194"] + 5  # exact allowed slack = 5
    g_ok = vtp._verify_rendered_glyph_parity("main", _synth(main_g_base), _synth(main_g), g_body_s=_synth(main_g))
    _check_eq(g_ok, main_g, "_verify_rendered_glyph_parity positive")
    main_g_over = dict(main_g_base)
    main_g_over["\u2194"] = main_g_over["\u2194"] + 1
    _expect_raises(
        ValueError,
        lambda: vtp._verify_rendered_glyph_parity("main", _synth(main_g_over), _synth(main_g)),
        "_verify_rendered_glyph_parity slack overflow",
        match="exceeds typst",
    )
    _expect_raises(
        ValueError,
        lambda: vtp._verify_rendered_glyph_parity("main", _synth(main_g_base), _synth(main_g) + "+"),
        "_verify_rendered_glyph_parity candidate drift",
        match="Rendered glyph '+'",
    )

    # Helper 6: _verify_rendered_citation_sequence
    cites_ok = vtp._verify_rendered_citation_sequence(
        "main",
        "A [1] B [7,8] C [3]",
        "A [1] B [7, 8] new [7, 8] C [3]",
        peer_body_s="A [1] B [7,8] new [7,8] C [3]",
    )
    _check_eq(cites_ok, ["[1]", "[7, 8]", "[7, 8]", "[3]"], "_verify_rendered_citation_sequence positive")
    _expect_raises(
        ValueError,
        lambda: vtp._verify_rendered_citation_sequence("main", "A [1]", "A [1] [99]"),
        "_verify_rendered_citation_sequence undeclared addition",
        match="post-baseline delta mismatch",
    )

    # Helper 7: _verify_manual_mainref_displays
    fake_refs = [
        {
            "value": {
                "ref_id": "main:eq:m3-cubical-boundary",
                "raw_id": "eq:m3-cubical-boundary",
                "resolved_kind": "equation",
                "resolved_number": "172",
                "resolved_display": "Main (172)",
            }
        },
        {
            "value": {
                "ref_id": "main:eq:awareness-iterated-carriage",
                "raw_id": "eq:awareness-iterated-carriage",
                "resolved_kind": "equation",
                "resolved_number": "168",
                "resolved_display": "Main (168)",
            }
        },
    ]
    mr_ok = vtp._verify_manual_mainref_displays(
        fake_refs,
        cand_manual_flat="Manual cites Main (172) and Main (168)",
        base_manual_flat="Baseline Manual cites Main (169)",
        gen_manual_flat="Gen LaTeX cites Main (172) and Main (168)",
    )
    _check_eq(
        mr_ok,
        {"candidate_displays_matched": 2, "generated_latex_displays_matched": 2, "baseline_displays_matched": 1},
        "_verify_manual_mainref_displays positive",
    )
    _expect_raises(
        ValueError,
        lambda: vtp._verify_manual_mainref_displays(
            fake_refs,
            cand_manual_flat="Main (172) Main (168)",
            base_manual_flat="missing pre-baseline display",
        ),
        "_verify_manual_mainref_displays missing baseline",
        match="not found in baseline Manual PDF",
    )

    # Helper 8: _verify_outline_hierarchy_against_baseline
    base_out = [(1, "Specific distinction"), (2, "Field section"), (3, "E4 tetron")]
    gen_out = [
        (1, "Specific distinction"),
        (2, "Field section"),
        (2, "Iterated octave carriage and top-down exposure"),
    ]
    typ_out = [
        (0, "1 Specific distinction"),
        (1, "5.1 Field section"),
        (1, "6.6 Iterated octave carriage and top-down exposure"),
        (0, "References"),
    ]
    out_ok = vtp._verify_outline_hierarchy_against_baseline("main", base_out, gen_out, typ_seq=typ_out)
    _check_eq(out_ok["typst_peer_entries_matched"], 3, "_verify_outline_hierarchy_against_baseline positive")
    _expect_raises(
        ValueError,
        lambda: vtp._verify_outline_hierarchy_against_baseline("main", base_out, gen_out + [(2, "Rogue Heading")]),
        "_verify_outline_hierarchy_against_baseline rogue heading",
        match="outline heading set mismatch",
    )

    # Helper 9: _verify_gotor_peer_destinations
    b_main_l = {"named_destinations": {"AMS.63": 1, "equation.0.33": 1, "equation.0.169": 2}}
    b_man_l = {"gotor_peer_links": [(1, "main.pdf", "AMS.63"), (1, "main.pdf", "equation.0.33"), (1, "main.pdf", "equation.0.169")]}
    g_main_l = {
        "named_destinations": {
            "AMS.61": 1,
            "AMS.64": 1,
            "equation.0.33": 1,
            "equation.5.126": 1,
            "equation.5.134": 1,
            "equation.6.168": 2,
            "equation.6.169": 2,
            "equation.6.170": 2,
            "equation.0.172": 2,
        }
    }
    g_man_l = {
        "gotor_peer_links": [
            (1, "main.pdf", d)
            for d in (
                "AMS.61",
                "AMS.64",
                "equation.0.33",
                "equation.5.126",
                "equation.5.134",
                "equation.6.168",
                "equation.6.169",
                "equation.6.170",
                "equation.0.172",
            )
        ]
    }
    gt_ok = vtp._verify_gotor_peer_destinations(
        g_man_l,
        g_main_l,
        ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
        baseline_manual_links=b_man_l,
        baseline_main_links=b_main_l,
        baseline_main_pages_txt=["(RG4) (33)", "(169)"],
    )
    _check_eq(gt_ok["missing_peer_destinations"], 0, "_verify_gotor_peer_destinations missing_peer_destinations")
    bad_g_main = {"named_destinations": {**g_main_l["named_destinations"], "equation.0.99": 1}}
    bad_g_man = {"gotor_peer_links": [*g_man_l["gotor_peer_links"], (1, "main.pdf", "equation.0.99")]}
    _expect_raises(
        ValueError,
        lambda: vtp._verify_gotor_peer_destinations(
            bad_g_man,
            bad_g_main,
            ["(RG4) (RG9) (33) (99) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=b_man_l,
            baseline_main_links=b_main_l,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
        ),
        "_verify_gotor_peer_destinations undeclared non-AMS target",
        match="non-AMS destination set mismatch",
    )
    redir_g_man = {
        "gotor_peer_links": [(1, "main.pdf", d) for d in ("AMS.61", "equation.0.33", "equation.0.172") * 3]
    }
    _expect_raises(
        ValueError,
        lambda: vtp._verify_gotor_peer_destinations(
            redir_g_man,
            g_main_l,
            ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=b_man_l,
            baseline_main_links=b_main_l,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
        ),
        "_verify_gotor_peer_destinations count-preserving redirection of added targets",
        match="non-AMS destination set mismatch",
    )
    expected_refs_9 = [
        {"value": {"resolved_kind": "rg-equation", "resolved_number": "RG4"}},
        {"value": {"resolved_kind": "rg-equation", "resolved_number": "RG9"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "33"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "126"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "134"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "168"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "169"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "170"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "172"}},
    ]
    swapped_ams_g = list(g_man_l["gotor_peer_links"])
    swapped_ams_g[0], swapped_ams_g[1] = swapped_ams_g[1], swapped_ams_g[0]
    _expect_raises(
        ValueError,
        lambda: vtp._verify_gotor_peer_destinations(
            {"gotor_peer_links": swapped_ams_g},
            g_main_l,
            ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=b_man_l,
            baseline_main_links=b_main_l,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
            expected_mainrefs=expected_refs_9,
        ),
        "_verify_gotor_peer_destinations same-page AMS permutation",
        match="ordered reference mismatch",
    )

    # Helper 10: _check_rendered_prose_clauses
    clauses = [
        ("manual/sections/00_awareness_fixtures.tex", "fixtures supply no physical uncertainty model."),
        ("manual/sections/00_scope.tex", "exact rational ledger closes cleanly."),
    ]
    post_rels = frozenset({"manual/sections/00_awareness_fixtures.tex", "manual/sections/00_scope.tex"})
    prose_ok = vtp._check_rendered_prose_clauses(
        clauses,
        cand_norm=" fixtures supply no physical uncertainty model. exact rational ledger closes cleanly. ",
        cand_label="manual.pdf",
        b_norm=" fixtures supply no physical uncertainty model. fixtures supply no physical uncertainty model. ",
        cap_repeated_headers=True,
        post_baseline_tex_rels=post_rels,
    )
    _check_eq(prose_ok["baseline_anchored"], 1, "_check_rendered_prose_clauses baseline_anchored")
    _check_eq(prose_ok["post_baseline_verified"], 1, "_check_rendered_prose_clauses post_baseline_verified")
    _expect_raises(
        ValueError,
        lambda: vtp._check_rendered_prose_clauses(
            clauses,
            cand_norm=" fixtures supply a physical uncertainty model. exact rational ledger closes cleanly. ",
            cand_label="manual.pdf",
            b_norm=" fixtures supply no physical uncertainty model. ",
            cap_repeated_headers=True,
            post_baseline_tex_rels=post_rels,
        ),
        "_check_rendered_prose_clauses negated qualifier rejection",
        match="Rendered prose mismatch",
    )


# =============================================================================
# 6. Moderate #4a: aod_awareness_octaves_reos.py, tier1_adapters.py & registry.py
# =============================================================================


def test_qa_p7_moderate_4a_awareness_octaves_reos_tier1_and_registry(tmp_path: Path) -> None:
    """Verify runner fail-closed mutations/args/immutability/float rejection, 3-way SHA-256, registry, and tier1_adapters."""
    _ensure_repo_on_sys_path()
    runner = _load_script_module("qa_p7_aod_awareness_octaves_reos", RUNNER_REL)
    from manual.engine import registry
    from manual.engine.sectors import tier1_adapters

    # 6a. Unknown mutations & unexpected args strictly raise AdmissionError
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.octave_ladder("unknown_mutation_xyz"),
        "octave_ladder unknown mutation",
        match="unknown octave_ladder mutation",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.octave_ladder(123),
        "octave_ladder non-str mutation",
        match="unknown octave_ladder mutation",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.density_reos("unknown_density_mutation"),
        "density_reos unknown mutation",
        match="unknown density_reos mutation",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.run_case("octave_ladder", {"mutation": None, "rogue": 1}),
        "run_case octave_ladder extra arg",
        match="unexpected arguments for octave_ladder",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.run_case("density_reos", {"extra": 2}),
        "run_case density_reos extra arg",
        match="unexpected arguments for density_reos",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.run_case("live_vs_playback", {"unexpected": True}),
        "run_case live_vs_playback extra arg",
        match="unexpected arguments for live_vs_playback",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.run_case("lineage_slot_reuse_guard", {"unexpected": 0}),
        "run_case lineage_slot_reuse_guard extra arg",
        match="unexpected arguments for lineage_slot_reuse_guard",
    )
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.run_case("octave_ladder", ["not", "a", "dict"]),
        "run_case non-dict args",
        match="inputs must be a JSON object",
    )

    # 6b. _cached_octave_pyramid() is a frozen dataclass exposing immutable tuple fields
    pyr = runner._cached_octave_pyramid()
    _check(dataclasses.is_dataclass(pyr), "_cached_octave_pyramid() must return a dataclass")
    _check(pyr.__dataclass_params__.frozen is True, "_cached_octave_pyramid() dataclass must be frozen=True")
    _expect_raises(
        dataclasses.FrozenInstanceError,
        lambda: setattr(pyr, "b2_start", 999999),
        "_cached_octave_pyramid() attribute mutation must raise FrozenInstanceError",
    )
    for field_name in ("b0", "b1", "b2", "exposed_b2", "derived_descendants", "expected_descendants", "active_cells"):
        val = getattr(pyr, field_name)
        _check(isinstance(val, tuple), f"_cached_octave_pyramid().{field_name} must be an immutable tuple")

    # 6c. JSON float / NaN / Infinity rejection & type-strict JSON equality
    for bad_json in ('{"x": 1.5}', '{"x": 1e3}', '{"x": NaN}', '{"x": Infinity}', '{"x": -Infinity}'):
        _expect_raises(
            runner.AdmissionError,
            lambda s=bad_json: runner._loads_zero_float(s),
            f"_loads_zero_float rejects {bad_json}",
            match="JSON float or non-finite literal forbidden",
        )
    _check_eq(runner._loads_zero_float('{"x": 42}'), {"x": 42}, "_loads_zero_float integer acceptance")
    _check_eq(runner._strict_json_equal(True, 1), False, "_strict_json_equal rejects True == 1")
    _check_eq(runner._strict_json_equal({"k": False}, {"k": 0}), False, "_strict_json_equal rejects False == 0")
    _check_eq(runner._strict_json_equal({"k": [1, 2]}, {"k": [1, 2]}), True, "_strict_json_equal positive")

    # load_case_rows rejects float row and mismatched source_sha256
    bad_float_file = tmp_path.joinpath("bad_float.jsonl")
    bad_float_file.write_text('{"fixture_id": "X1", "val": 0.25}\n', encoding="utf-8")
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.load_case_rows(bad_float_file),
        "load_case_rows float JSONL rejection",
        match="JSON float or non-finite literal forbidden",
    )
    bad_sha_file = tmp_path.joinpath("bad_sha.jsonl")
    bad_sha_file.write_text('{"fixture_id": "X2", "source_sha256": "0"}\n', encoding="utf-8")
    _expect_raises(
        runner.AdmissionError,
        lambda: runner.load_case_rows(bad_sha_file, expected_source_sha="f" * 64),
        "load_case_rows source_sha256 mismatch rejection",
        match="source_sha256 mismatch",
    )

    # 6d. 3-way source_sha256 parity across runner, all 10 JSONL rows, and tier1_adapters pin
    live_runner_sha = _sha256_file(REPO_ROOT.joinpath(*RUNNER_REL.split("/")))
    _check_eq(len(live_runner_sha), 64, "live runner SHA-256 length")
    _check_eq(
        tier1_adapters._AWARENESS_OCTAVES_REOS_SCRIPT_SHA256,
        live_runner_sha,
        "tier1_adapters._AWARENESS_OCTAVES_REOS_SCRIPT_SHA256 vs live runner SHA-256",
    )
    dataset_path = REPO_ROOT.joinpath(*DATASET_REL.split("/"))
    rows = runner.load_case_rows(dataset_path, expected_source_sha=live_runner_sha)
    _check_eq(len(rows), 10, "awareness_octave_reos_cases.jsonl loaded row count")
    for row in rows:
        _check_eq(row["source_sha256"], live_runner_sha, f"{row['fixture_id']} source_sha256")

    # 6e. registry.py awareness.bound_source_operation includes aod_awareness_octaves_reos.py
    aw_spec = registry.SECTOR_MAP["awareness"]
    _check(
        "aod_awareness_octaves_reos.py" in aw_spec.bound_source_operation,
        f"awareness.bound_source_operation missing aod_awareness_octaves_reos.py: {aw_spec.bound_source_operation!r}",
    )
    _check(
        "aod_awareness.py" in aw_spec.bound_source_operation,
        f"awareness.bound_source_operation missing aod_awareness.py: {aw_spec.bound_source_operation!r}",
    )

    # 6f. tier1_adapters.py AST audit: uses time.monotonic_ns(), zero float clock calls, zero floats/bare asserts
    t1_path = REPO_ROOT.joinpath("manual", "engine", "sectors", "tier1_adapters.py")
    t1_tree = ast.parse(t1_path.read_text(encoding="utf-8"), filename=str(t1_path))
    t1_asserts = [n.lineno for n in ast.walk(t1_tree) if isinstance(n, ast.Assert)]
    _check(not t1_asserts, f"tier1_adapters.py contains bare assert at lines: {t1_asserts}")
    t1_float_consts = [
        n.lineno
        for n in ast.walk(t1_tree)
        if isinstance(n, ast.Constant) and type(n.value).__name__ == "float"
    ]
    _check(not t1_float_consts, f"tier1_adapters.py contains float literals at lines: {t1_float_consts}")
    t1_float_names = [n.lineno for n in ast.walk(t1_tree) if isinstance(n, ast.Name) and n.id == "float"]
    _check(not t1_float_names, f"tier1_adapters.py contains `float` refs at lines: {t1_float_names}")
    t1_float_attrs = [n.lineno for n in ast.walk(t1_tree) if isinstance(n, ast.Attribute) and n.attr == "float"]
    _check(not t1_float_attrs, f"tier1_adapters.py contains `.float` attrs at lines: {t1_float_attrs}")

    time_attrs = [
        (n.lineno, n.attr)
        for n in ast.walk(t1_tree)
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "time"
    ]
    _check(
        any(attr == "monotonic_ns" for _, attr in time_attrs),
        "tier1_adapters.py must use time.monotonic_ns() for exact integer deadline accounting",
    )
    bad_time_calls = [(ln, attr) for ln, attr in time_attrs if attr in ("monotonic", "time", "perf_counter")]
    _check(not bad_time_calls, f"tier1_adapters.py uses forbidden float-returning time calls: {bad_time_calls}")


# =============================================================================
# 7. Moderate #4b & Minor: Rust S4 Bounds, RC-031, READMEs & 460/283/188 Counts
# =============================================================================


def test_qa_p7_moderate_4b_rust_s4_rc031_readmes_and_counts() -> None:
    """Verify Rust S4 RC035_MAX_TESSERACT_N & allow_exponent=false, RC-031 note, READMEs, and 460/283/188 counts."""
    # 7a. Rust S4 source hardening: RC035_MAX_TESSERACT_N and allow_exponent = false
    mdo_src = _read_text("crates/aod-core/src/manual_dec_ops.rs")
    sadar_src = _read_text("crates/aod-core/src/sadar_sim.rs")
    num_src = _read_text("crates/aod-core/src/numeric.rs")

    _check(
        "pub const RC035_MAX_TESSERACT_N: i64 = 64;" in mdo_src,
        "manual_dec_ops.rs missing pub const RC035_MAX_TESSERACT_N: i64 = 64;",
    )
    _check(
        mdo_src.count("(1..=RC035_MAX_TESSERACT_N).contains(&n)") >= 3,
        "manual_dec_ops.rs must enforce RC035_MAX_TESSERACT_N in route A, route B, and RC-035 evaluator",
    )
    for helper in ("fn checked_add_i64(", "fn checked_sub_i64(", "fn checked_mul_i64("):
        _check(helper in mdo_src, f"manual_dec_ops.rs missing checked arithmetic helper {helper!r}")

    def _extract_balanced_calls(src_text: str, fn_name: str) -> list[str]:
        calls_out: list[str] = []
        needle = f"{fn_name}("
        pos = 0
        while True:
            idx = src_text.find(needle, pos)
            if idx == -1:
                break
            depth = 0
            in_str = False
            escaped = False
            end_idx = -1
            for cur in range(idx + len(fn_name), len(src_text)):
                ch = src_text[cur]
                if in_str:
                    if escaped:
                        escaped = False
                    elif ch == "\\":
                        escaped = True
                    elif ch == '"':
                        in_str = False
                    continue
                if ch == '"':
                    in_str = True
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        end_idx = cur + 1
                        break
            _check(end_idx != -1, f"unterminated {fn_name}(...) call at offset {idx}")
            calls_out.append(src_text[idx:end_idx])
            pos = end_idx
        return calls_out

    _check("allow_exponent: bool" in num_src and "if !allow_exponent" in num_src, "numeric.rs missing allow_exponent gate")
    for rs_label, rs_text, min_calls in (
        ("crates/aod-core/src/manual_dec_ops.rs", mdo_src, 2),
        ("crates/aod-core/src/sadar_sim.rs", sadar_src, 7),
    ):
        calls = _extract_balanced_calls(rs_text, "parse_printed_rational")
        _check(
            len(calls) >= min_calls,
            f"{rs_label}: expected at least {min_calls} parse_printed_rational calls, found {len(calls)}",
        )
        for call in calls:
            _check(
                re.search(r",\s*false\s*\)\s*$", call) is not None,
                f"{rs_label}: parse_printed_rational call must pass allow_exponent=false, got: {call!r}",
            )

    # 7b. RC-031 overflow_note & exact 52 + 8 = 60 vector counts
    rc_lines = [ln for ln in _read_text("manual/engine/vectors/rational_core.jsonl").splitlines() if ln.strip()]
    sd_lines = [ln for ln in _read_text("manual/engine/vectors/symbolic_and_display.jsonl").splitlines() if ln.strip()]
    _check_eq(len(rc_lines), 52, "rational_core.jsonl vector count")
    _check_eq(len(sd_lines), 8, "symbolic_and_display.jsonl vector count")
    _check_eq(len(rc_lines) + len(sd_lines), 60, "total S4 golden vectors")

    rc_by_id = {}
    for ln in rc_lines:
        row = json.loads(ln)
        _assert_no_float_values(row, f"rational_core[{row.get('case_id')}]")
        rc_by_id[row["case_id"]] = row
    _check("RC-031" in rc_by_id, "RC-031 missing from rational_core.jsonl")
    rc31 = rc_by_id["RC-031"]
    note31 = rc31["integer_encoding"]["overflow_note"]
    for tok in ("1/1", "27/20", "189/125", "8/5", "9/5"):
        _check(tok in note31, f"RC-031 overflow_note missing exact Balmer ratio {tok!r}: {note31!r}")
    _check_eq(rc31["expected_outcome"]["exact_value"]["series_limit_ratio"], ["9", "5"], "RC-031 series_limit_ratio")

    # 7c. READMEs updated: manual/engine/README.md (161) and crates/aod-core/README.md (60)
    eng_readme = _read_text("manual/engine/README.md")
    core_readme = _read_text("crates/aod-core/README.md")
    _check("`161` regular files" in eng_readme, "manual/engine/README.md missing '`161` regular files'")
    _check("136 regular files" not in eng_readme and "`136`" not in eng_readme, "manual/engine/README.md has stale 136 count")
    _check("Verify all 60 S4 golden vectors" in core_readme, "crates/aod-core/README.md missing 'Verify all 60 S4 golden vectors'")
    _check("40 S4 golden vectors" not in core_readme, "crates/aod-core/README.md has stale 40 golden vectors count")

    # 7d. Exact 478 Main / 302 Manual / 253 MainRef counts & Gate A2 evaluation policy clean
    aud = _load_script_module("qa_p7_audit_scientific_sources", "scripts/audit_scientific_sources.py")
    main_labs = aud.label_map(REPO_ROOT, "main")
    manual_labs = aud.label_map(REPO_ROOT, "manual")
    _check_eq(len(main_labs), 478, "canonical Typst main_labels")
    _check_eq(len(manual_labs), 302, "canonical Typst manual_labels")
    if REPO_ROOT.joinpath("latex", "main.tex").is_file():
        latex_main_labs = aud.latex_label_map(REPO_ROOT, "main")
        latex_manual_labs = aud.latex_label_map(REPO_ROOT, "manual")
        _check_eq(len(latex_main_labs), 478, "generated LaTeX main_labels")
        _check_eq(len(latex_manual_labs), 302, "generated LaTeX manual_labels")
        _check_eq(set(latex_main_labs.keys()), set(main_labs.keys()), "LaTeX vs Typst Main label set")
        _check_eq(set(latex_manual_labs.keys()), set(manual_labs.keys()), "LaTeX vs Typst Manual label set")

    _, manual_parts = aud.include_graph(REPO_ROOT, "manual")
    lit_refs: list[tuple[str, str]] = []
    lit_pat = re.compile(r"(?<![\w:])main:((?:eq|sec|subsec|app|fig|tab):[A-Za-z0-9:_-]+)")
    for rel_path, part_text in manual_parts:
        for lbl in lit_pat.findall(part_text):
            _check(lbl in main_labs, f"unresolved Manual->Main reference main:{lbl} in {rel_path}")
            lit_refs.append((rel_path, lbl))
    _check_eq(len(lit_refs), 253, "active Manual literal_provenance (MainRef count)")

    main_reg = _load_json("typst/lib/main_registry.json")
    _check_eq(main_reg["entry_count"], 478, "main_registry.json entry_count")
    _check_eq(len(main_reg["entries"]), 478, "main_registry.json len(entries)")

    # Cross-check exact 253 Manual->Main #main*(...) references directly across typst/manual/
    mainref_pat = re.compile(r'#main(?:equation|section|table|figure|appendix|ref)\("main:[^"]+"\)')
    mainref_total = 0
    for typ_file in sorted(REPO_ROOT.joinpath("typst", "manual").rglob("*.typ")):
        mainref_total += len(mainref_pat.findall(typ_file.read_text(encoding="utf-8")))
    _check_eq(mainref_total, 253, "direct regex count of Manual->Main references in typst/manual/")

    # Gate A2 evaluation policy check (0 content policy violations)
    vtp = _load_script_module("qa_p7_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = _load_json("typst/manifest.json")
    pol = vtp.verify_typst_evaluation_policy(REPO_ROOT, manifest)
    _check_eq(pol["content_policy_violations"], 0, "Gate A2 content_policy_violations")


# =============================================================================
# 8. Self-Hygiene AST Check (Zero assert, Zero float, Zero /, Zero .uow/)
# =============================================================================


def _find_div_lines(source: str) -> list[int]:
    """Return sorted unique 1-based line numbers of `/` or `/=` operators in Python source."""
    mod_tree = ast.parse(source)
    return sorted(
        {
            node.lineno
            for node in ast.walk(mod_tree)
            if isinstance(node, (ast.BinOp, ast.AugAssign)) and isinstance(node.op, ast.Div)
        }
    )


def test_qa_p7_self_ast_hygiene_zero_assert_zero_float_zero_div() -> None:
    """Verify zero bare `assert`, zero float literals/references, zero `/` operators, and zero `.uow/` dependencies."""
    self_path = Path(__file__).resolve()
    src = self_path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(self_path))

    assert_lines = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    _check(
        not assert_lines,
        f"{self_path.name} contains forbidden bare `assert` statements at lines: {assert_lines}",
    )

    float_const_lines = [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and type(node.value).__name__ == "float"
    ]
    _check(
        not float_const_lines,
        f"{self_path.name} contains forbidden float literals at lines: {float_const_lines}",
    )

    float_name_lines = [
        node.lineno for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id == "float"
    ]
    _check(
        not float_name_lines,
        f"{self_path.name} contains forbidden `float` references/calls at lines: {float_name_lines}",
    )

    float_attr_lines = [
        node.lineno for node in ast.walk(tree) if isinstance(node, ast.Attribute) and node.attr == "float"
    ]
    _check(
        not float_attr_lines,
        f"{self_path.name} contains forbidden `.float` attributes at lines: {float_attr_lines}",
    )

    div_lines = _find_div_lines(src)
    _check(
        not div_lines,
        f"{self_path.name} contains forbidden `/` division operators at lines: {div_lines}",
    )
    # Negative control proving _find_div_lines catches `/` (BinOp) and `/=` (AugAssign) without AttributeError
    div_probe_src = "x = 1 " + chr(47) + " 2\ny " + chr(47) + "= 3\n"
    _check_eq(
        _find_div_lines(div_probe_src),
        [1, 2],
        "AST detector must flag `/` (BinOp) and `/=` (AugAssign) probe",
    )

    # Zero `.uow/` filesystem or module dependencies anywhere in executable code (excluding docstrings)
    uow_pkg = "u" + "ow"
    uow_marker = chr(46) + uow_pkg

    def _find_uow_dependency_lines(mod_tree: ast.AST) -> list[int]:
        docstring_const_ids: set[int] = set()
        for container in ast.walk(mod_tree):
            if isinstance(container, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if (
                    container.body
                    and isinstance(container.body[0], ast.Expr)
                    and isinstance(container.body[0].value, ast.Constant)
                    and isinstance(container.body[0].value.value, str)
                ):
                    docstring_const_ids.add(id(container.body[0].value))

        hits: list[int] = []
        for node in ast.walk(mod_tree):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and id(node) not in docstring_const_ids
            ):
                low = node.value.lower()
                if uow_marker in low or low == uow_pkg:
                    hits.append(node.lineno)
            elif isinstance(node, ast.Import):
                if any(alias.name.split(".")[0].lower() == uow_pkg for alias in node.names):
                    hits.append(node.lineno)
            elif isinstance(node, ast.ImportFrom):
                if (node.module or "").split(".")[0].lower() == uow_pkg:
                    hits.append(node.lineno)
            elif isinstance(node, ast.Name) and node.id.lower() == uow_pkg:
                hits.append(node.lineno)
            elif isinstance(node, ast.Attribute) and node.attr.lower() == uow_pkg:
                hits.append(node.lineno)
        return sorted(set(hits))

    uow_lines = _find_uow_dependency_lines(tree)
    _check(
        not uow_lines,
        f"{self_path.name} contains forbidden {uow_marker} path/exists/import dependency at lines: {uow_lines}",
    )
    # Negative control proving the AST detector catches a `.uow` filesystem exists check
    probe_tree = ast.parse(f'Path("{uow_marker}").exists()\n', filename="<uow_probe>")
    _check_eq(
        _find_uow_dependency_lines(probe_tree),
        [1],
        f"AST detector must flag {uow_marker} path/exists probe",
    )
