"""Exact zero-float importer and witness checker for the AOD-Net Hot Marie interactive
inquiry worked example and native profile bound under `manual/data/awareness/`.

Reuses `aod_awareness` and `aod_native_closure_wave` directly without duplicating
closure/fold admission primitives, and keeps all ten existing `M2-OCT-001..010` cases
independent and byte-untouched.

Uses zero floats, zero `random`, zero wall-clock calls, and zero bare `assert`
statements so normal Python and `python3 -O` produce byte-identical output.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import aod_awareness as a  # noqa: E402
import aod_native_closure_wave as n  # noqa: E402
from aod_native_closure_wave import AdmissionError, require  # noqa: E402

DATA_REL: str = "manual/data/awareness/awareness_hot_marie_inquiry_cases.jsonl"

PINNED_AOD_NET_REPO: str = "rpoyau/aod-net"
PINNED_AOD_NET_BRANCH: str = "v5/interactive-inquiry-and-growth"
PINNED_AOD_NET_COMMIT: str = "2573dbd612efde02e1e7fb7d11f67667589e4f77"
PINNED_AOD_NET_TREE: str = "64e0251dff6649c04a75c2b3c7c1d43bffaf2f1a"
PINNED_UNIFIED_DEC_SHA256: str = "62eef94152505613fc5ca84ae21afebb777c1cd3702745a1868d0a8849fcd908"
PINNED_DAEMON_DEC_SHA256: str = "5be10868bec2bd1467ee4a5ffc673e0137ef730603b2b2eb1944120ac9476c6c"
PINNED_PATTERNS_SHA256: str = "4ea8dd61c61614c1ba98d8b7d72f29502d42989e82b47c4427a72349c3ad3bb8"
PINNED_DEC_COMMIT: str = "0f818cbf796fb92a8e437fd65363686464271824"
PINNED_T3B_PASSIVE_SHA256_PREFIX: str = "62f26edf03a7f6a1"


def _require_hex_sha(value: object, name: str, length: int = 64) -> str:
    require(
        isinstance(value, str)
        and len(value) == length
        and all(ch in "0123456789abcdef" for ch in value),
        f"{name} must be a {length}-char lowercase hex digest",
    )
    return value  # type: ignore[return-value]


def _require_int(value: object, name: str) -> int:
    require(type(value) is int, f"{name} must be an exact integer")
    return value  # type: ignore[return-value]


def _parse_exact_fraction(raw: object, name: str) -> Fraction:
    require(isinstance(raw, str) and raw.strip() == raw, f"{name} must be an exact integer/rational string")
    text = str(raw)
    if "/" in text:
        parts = text.split("/")
        require(len(parts) == 2, f"{name} must have single numerator/denominator separator")
        num_s, den_s = parts
        require(
            num_s.lstrip("-").isdigit() and den_s.isdigit() and int(den_s) > 0,
            f"{name} must be a canonical integer/positive-denominator rational",
        )
        return Fraction(int(num_s), int(den_s))
    require(text.lstrip("-").isdigit(), f"{name} must be an exact integer string")
    return Fraction(int(text), 1)


def _check_strictly_increasing(values: list[int], name: str) -> None:
    require(len(values) >= 2, f"{name} requires at least two ordered cuts")
    for prev, curr in zip(values, values[1:]):
        require(curr > prev, f"{name} cuts must be strictly increasing ({prev} -> {curr})")


def _build_bound_b1_probe_fold() -> tuple[n.Wave, n.Wave, n.Trace, tuple[n.Trace, n.Certificate, dict[str, n.Certificate]], dict[str, object]]:
    """Construct the native Manual B0->B1 witness matching AOD-Net fold 900020 (ports 81, 82)."""
    w_p81 = n.recurrent("aodnet:p81:c81002:liz_safe", n=2, spacing=10, scope="B0", scale=0)
    w_p82 = n.recurrent("aodnet:p82:c82000:jo_cold", n=2, spacing=10, scope="B0", scale=0)
    n.validate_wave(w_p81)
    n.validate_wave(w_p82)
    outer_t = n.outer_trace((w_p81, w_p82), lineage="aodnet:fold:900020", occurrence=0, scope="B1", scale=1, start_index=95)
    outer_rec = n.certified(outer_t, "outer", inner=(w_p81, w_p82))
    folded = n.fold((w_p81, w_p82), outer_rec)
    return w_p81, w_p82, outer_t, outer_rec, folded


def verify_hot_marie_inquiry_record(inputs: dict[str, object]) -> dict[str, object]:
    """Verify the compact, replayable AOD-Net Hot Marie decision, fresh-pupil withheld decision,
    reversible causal fold attribution, native density/cadence profile, and `missing_premise` gate."""
    prov = inputs.get("provenance")
    require(isinstance(prov, dict), "provenance object required")
    require(prov.get("producing_repo") == PINNED_AOD_NET_REPO, "producing_repo mismatch")
    require(prov.get("producing_branch") == PINNED_AOD_NET_BRANCH, "producing_branch mismatch")
    require(_require_hex_sha(prov.get("producing_commit"), "producing_commit", 40) == PINNED_AOD_NET_COMMIT, "producing_commit mismatch")
    require(_require_hex_sha(prov.get("producing_tree"), "producing_tree", 40) == PINNED_AOD_NET_TREE, "producing_tree mismatch")
    require(_require_hex_sha(prov.get("kernel_unified_dec_sha256"), "kernel_unified_dec_sha256", 64) == PINNED_UNIFIED_DEC_SHA256, "kernel_unified_dec_sha256 mismatch")
    require(_require_hex_sha(prov.get("kernel_daemon_dec_sha256"), "kernel_daemon_dec_sha256", 64) == PINNED_DAEMON_DEC_SHA256, "kernel_daemon_dec_sha256 mismatch")
    require(_require_hex_sha(prov.get("patterns_json_sha256"), "patterns_json_sha256", 64) == PINNED_PATTERNS_SHA256, "patterns_json_sha256 mismatch")
    require(_require_hex_sha(prov.get("aod_dec_commit"), "aod_dec_commit", 40) == PINNED_DEC_COMMIT, "aod_dec_commit mismatch")
    require(prov.get("passive_3way_t3b_sha256_prefix") == PINNED_T3B_PASSIVE_SHA256_PREFIX, "passive_3way_t3b_sha256_prefix mismatch")

    # 1. Author/Learner worked decision (five_liz and five_jo from the same two-candidate pre-touch state)
    decision = inputs.get("worked_decision")
    require(isinstance(decision, dict), "worked_decision object required")
    liz_cuts = [_require_int(x, "liz_cut") for x in decision["five_liz_cuts"]]  # type: ignore[index]
    jo_cuts = [_require_int(x, "jo_cut") for x in decision["five_jo_cuts"]]  # type: ignore[index]
    _check_strictly_increasing(liz_cuts, "five_liz_cuts")
    _check_strictly_increasing(jo_cuts, "five_jo_cuts")
    require(decision["pre_touch2_candidates"] == ["Liz", "Jo"], "pre_touch2_candidates must be ['Liz', 'Jo']")
    require(decision["pre_touch2_forecasts"] == {"Liz": "SAFE", "Jo": "COLD"}, "distinct pre-touch forecasts required")
    require(decision["probe_tile_rc1"] == [9, 5], "probe_tile_rc1 must be [9, 5]")
    require(_require_int(decision["probe_motor"], "probe_motor") == 1591, "probe_motor must be 1591")
    require(decision["branch_safe_survivors"] == ["Liz"] and decision["branch_safe_named"] == "Liz", "SAFE branch must isolate Liz")
    require(decision["branch_cold_survivors"] == ["Jo"] and decision["branch_cold_named"] == "Jo", "COLD branch must isolate Jo")
    require(decision["speaker"] == "learner_native_motor", "speaker role must be bound")
    require(decision["renderer"] == "pure_post_decision_template_renderer", "renderer role must be bound")
    require(decision["candidate_membership_source"] == "learner_PORT_INQUIRY_MEM_and_observed_touches", "candidate membership source must be bound")
    require(decision["external_warrant_source"] == "independent_post_hoc_scorer", "external warrant source must be bound")
    require(_require_int(decision["additional_touches"], "additional_touches") == 1, "one additional touch resolves Liz vs Jo")
    require(_require_int(decision["tutor_turns_used"], "tutor_turns_used") == 0, "zero tutor turns used in five_liz/five_jo")

    # 2. Independent fresh Pupil decision on withheld pilot-29 vs heldout-43 (Tutor disconnected)
    pupil = inputs.get("fresh_pupil_withheld")
    require(isinstance(pupil, dict), "fresh_pupil_withheld object required")
    pupil_cuts = [_require_int(x, "pupil_cut") for x in pupil["decision_cuts"]]  # type: ignore[index]
    _check_strictly_increasing(pupil_cuts, "pupil_cuts")
    require(pupil["split"] == "heldout", "pupil decision must come from heldout split")
    require(pupil["panel_pair"] == ["pilot-29", "heldout-43"], "withheld panel pair must be pilot-29 vs heldout-43")
    require(pupil["start_tile_rc1"] == [3, 8] and pupil["probe_tile_rc1"] == [3, 9], "pupil start/probe coordinates mismatch")
    require(pupil["pre_touch_forecasts"] == {"CandA_pilot-29": "COOL", "CandB_heldout-43": "COLD"}, "pupil forecasts mismatch")
    require(pupil["observed_reply"] == "COOL" and pupil["named_alias"] == "CandA_pilot-29", "pupil outcome mismatch")
    require(_require_int(pupil["physical_touches"], "pupil_touches") == 1, "pupil uses 1 touch")
    require(_require_int(pupil["exam_tutor_turns"], "exam_tutor_turns") == 0, "tutor disconnected during exam")
    require(pupil["teachback_full_complete"] == [18, 18], "full explanations arm must be 18/18")
    require(pupil["teachback_facts_only_complete"] == [0, 18], "facts-only arm must be 0/18")
    require(pupil["teachback_shuffled_complete"] == [0, 18], "shuffled arm must be 0/18")

    # 3. Reversible causal fold attribution on B1 fold 900020 + native Manual fold/expose binding
    attr = inputs.get("causal_fold_attribution")
    require(isinstance(attr, dict), "causal_fold_attribution object required")
    fid = _require_int(attr["fold_id"], "fold_id")
    before_s = _require_int(attr["score_before"], "score_before")
    removed_s = _require_int(attr["score_removed"], "score_removed")
    restored_s = _require_int(attr["score_restored"], "score_restored")
    require(fid == 900020, "causal fold_id must be 900020")
    require(before_s == 11 and removed_s == 5 and restored_s == 11, "exact causal fold removal/restoration scores required")
    require(attr["inner_ports"] == [81, 82] and attr["inner_contacts"] == [81002, 82000], "fold 900020 inner parents mismatch")
    require(_require_int(attr["commit_cut"], "commit_cut") == 95, "fold 900020 commit_cut must be 95")
    require(_require_int(attr["lineage_hash"], "lineage_hash") == 23156647700672, "fold 900020 lineage_hash mismatch")

    w_p81, w_p82, outer_t, _outer_rec, folded = _build_bound_b1_probe_fold()
    recovered_inner = n.expose(folded)
    require(recovered_inner == (w_p81, w_p82), "exposed inner waves must recover exact committed B0 parents")

    # 4. Short native profile: exact integer/rational densities, window, cadence, clamp & lag controls
    prof = inputs.get("native_profile")
    require(isinstance(prof, dict), "native_profile object required")
    b0_occ = _require_int(prof["b0_cells"], "b0_cells")
    b0_cap = _require_int(prof["route_cap"], "route_cap")
    b1_act = _require_int(prof["b1_active_folds"], "b1_active_folds")
    b1_cap = _require_int(prof["fold_cap"], "fold_cap")
    n_cell = _require_int(prof["tesseract_total_cells"], "tesseract_total_cells")
    q4_units = _require_int(prof["q4_tesseract_units"], "q4_tesseract_units")
    require(b0_occ + b1_act == n_cell, "tesseract_total_cells must equal b0_cells + b1_active_folds")
    require((n_cell + 15) // 16 == q4_units, "q4_tesseract_units must equal ceil(tesseract_total_cells / 16)")
    rho_b0 = Fraction(b0_occ, b0_cap)
    rho_cell = Fraction(n_cell, b0_cap + b1_cap)
    rho_q4 = Fraction(n_cell, 16 * q4_units)
    require(rho_b0 == _parse_exact_fraction(prof["rho_b0"], "rho_b0"), "rho_b0 mismatch")
    require(rho_cell == _parse_exact_fraction(prof["rho_cell"], "rho_cell"), "rho_cell mismatch")
    require(rho_q4 == _parse_exact_fraction(prof["rho_q4"], "rho_q4"), "rho_q4 mismatch")
    w_start = _require_int(prof["window_start"], "window_start")
    w_end = _require_int(prof["window_end"], "window_end")
    w_width = _require_int(prof["window_width"], "window_width")
    require(w_end - w_start == w_width and w_end == liz_cuts[-1], "window bounds must match terminal cut")

    cad = prof.get("cadence_and_controls")
    require(isinstance(cad, dict), "cadence_and_controls required")
    require(cad["aligned_3_4_votes"] == [0, 12, 24, 36, 48], "aligned 3/4 votes mismatch")
    require(cad["shifted_B_3_4_votes"] == [3, 15, 27, 39, 51], "shifted B 3/4 votes mismatch")
    require(cad["detuned_3_5_votes"] == [0, 15, 30, 45], "detuned 3/5 votes mismatch")
    require(_require_int(cad["clamp_continued_closures"], "clamp_continued") == 5, "clamp_continued must be 5")
    require(_require_int(cad["clamp_low_closures"], "clamp_low") == 0, "clamp_low must be 0")
    require(_require_int(cad["clamp_high_closures"], "clamp_high") == 60, "clamp_high must be 60")
    require(_require_int(cad["lag_explicit_tie_free"], "lag_explicit_tie_free") == 32, "explicit lag sensor must be 32/32 tie-free")
    require(_require_int(cad["lag_constant_tie_free"], "lag_constant_tie_free") == 0, "constant sensor control must be 0/32 tie-free")

    # 5. Named 1:2 / 3:3 / 3:4 family projection explicitly gated as missing_premise
    fam = inputs.get("named_family_projection")
    require(isinstance(fam, dict), "named_family_projection required")
    require(fam.get("families") == ["1:2", "3:3", "3:4"], "named family roster mismatch")
    require(fam.get("status") == "missing_premise", "net-origin named family admission must be gated as missing_premise")

    return {
        "producing_commit": PINNED_AOD_NET_COMMIT,
        "passive_3way_t3b_sha256_prefix": PINNED_T3B_PASSIVE_SHA256_PREFIX,
        "five_liz_cuts": liz_cuts,
        "five_jo_cuts": jo_cuts,
        "pupil_withheld_cuts": pupil_cuts,
        "causal_fold_id": fid,
        "causal_score_delta": before_s - removed_s,
        "causal_restored_exact": restored_s == before_s,
        "bound_b1_outer_trace_digest": outer_t.trace_digest,
        "exposed_inner_count": len(recovered_inner),
        "rho_b0": rho_b0,
        "rho_cell": rho_cell,
        "rho_q4": rho_q4,
        "clamp_closures": [5, 0, 60],
        "lag_tie_free_pair": [32, 0],
        "named_family_projection_status": "missing_premise",
    }


def run_hostile_control(mutation: str) -> dict[str, object]:
    """Execute one of the three relation-destroying controls required by AOD.md."""
    w_p81, w_p82, outer_t, outer_rec, _folded = _build_bound_b1_probe_fold()
    if mutation == "substituted_outer_parent":
        # Equally sized individually valid B0 parent from another lineage must be rejected by n.fold!
        w_sub = n.recurrent("aodnet:p82:c82004:substituted_other", n=2, spacing=10, scope="B0", scale=0)
        require(n.validate_wave(w_sub) is True, "substitute parent must validate individually first")
        require(len(w_sub.returns) == len(w_p82.returns), "substitute parent must have equal size")
        require(w_sub.identity != w_p82.identity, "substitute parent must belong to another lineage")
        n.fold((w_p81, w_sub), outer_rec)
        raise RuntimeError("substituted_outer_parent unexpectedly admitted")

    if mutation == "bare_pq_name":
        # Supplying only a bare p:q family name ('1:2') over an admitted trace without bound
        # ordered component/shell traces must fail specifically on missing component evidence!
        support_t = n.trace("aodnet:bare_1_2", 0, scope="B0", scale=0, start_index=100)
        support_c = n.certify(support_t)
        reg = {support_c.certificate_digest: support_c}
        n.motif_witness("1:2", support_t, (), (), reg)
        raise RuntimeError("bare_pq_name unexpectedly admitted")

    if mutation == "aliased_inner_as_outer":
        # Aliasing an inner B0 return record as the outer B1 fold return must fail!
        inner_t = w_p81.returns[-1]
        inner_c = w_p81.certificates[-1]
        inner_rec = (inner_t, inner_c, {inner_c.certificate_digest: inner_c})
        n.fold((w_p81, w_p82), inner_rec)
        raise RuntimeError("aliased_inner_as_outer unexpectedly admitted")

    raise AdmissionError(f"unknown hostile control mutation: {mutation}")


def run_case(op: str, inputs: dict[str, object]) -> dict[str, object]:
    if op == "hot_marie_inquiry_specimen":
        return verify_hot_marie_inquiry_record(inputs)
    if op == "hot_marie_hostile_control":
        return run_hostile_control(str(inputs.get("mutation", "")))
    raise AdmissionError(f"unknown Hot Marie inquiry operation: {op}")


def execute_row(row: dict[str, object]) -> dict[str, object]:
    try:
        value = a.encode(run_case(str(row["operation"]), dict(row["inputs"])))  # type: ignore[arg-type]
        verdict = "PASS"
        error = None
    except (AdmissionError, ValueError) as exc:
        value = None
        verdict = "REJECT"
        error = str(exc)
    expected_matched = verdict == row["expected_verdict"] and (
        verdict == "REJECT" or value == row["expected_exact"]
    )
    return {
        "fixture_id": row["fixture_id"],
        "verdict": verdict,
        "actual": value,
        "error": error,
        "input_digest": a.digest(row["inputs"]),
        "expected_matched": expected_matched,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-data", action="store_true")
    parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "data/awareness/awareness_hot_marie_inquiry_cases.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    results = [execute_row(row) for row in rows]
    print(
        json.dumps(
            {
                "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "results": results,
            },
            indent=2,
        )
    )
    return 0 if all(item["expected_matched"] for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
