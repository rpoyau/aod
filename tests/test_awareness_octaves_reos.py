"""Tests for iterated octave carriage, exact rational field densities and REOS fixtures."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "manual/scripts"))
import aod_awareness_octaves_reos as m  # noqa: E402

ROWS = [
    json.loads(line)
    for line in (ROOT / "manual/data/awareness/awareness_octave_reos_cases.jsonl").read_text(encoding="utf-8").splitlines()
    if line.strip()
]


@pytest.mark.parametrize("row", ROWS, ids=[r["fixture_id"] for r in ROWS])
def test_exact_octave_and_reos_witness(row):
    actual = m.execute_row(row)
    assert actual["expected_matched"], actual


def test_dataset_provenance_source_hash_and_positive_hostile_coverage():
    assert len(ROWS) == 10
    assert len({r["fixture_id"] for r in ROWS}) == 10
    expected_sha = hashlib.sha256((ROOT / "manual/scripts/aod_awareness_octaves_reos.py").read_bytes()).hexdigest()
    claims = {r["claim_id"] for r in ROWS}
    assert claims == {"M2_ITERATED_OCTAVES", "M2_DENSITY_REOS"}
    for claim in claims:
        assert {"positive", "hostile"} <= {r["case_kind"] for r in ROWS if r["claim_id"] == claim}
    for row in ROWS:
        assert row["source"] == "manual/scripts/aod_awareness_octaves_reos.py"
        assert row["source_sha256"] == expected_sha
        assert row["randomness"] == "none"
        assert row["record_class"] == "DECLARED_EXACT_MODEL"


def test_main_and_manual_octave_reos_anchors_are_active_and_owned():
    spec = importlib.util.spec_from_file_location(
        "audit_scientific_sources_oct", ROOT / "scripts/audit_scientific_sources.py"
    )
    audit = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(audit)
    main_eqs = audit.equations(ROOT, "main")
    manual_labels = audit.label_map(ROOT, "manual")
    for label in (
        "eq:awareness-iterated-carriage",
        "eq:awareness-cell-density",
        "eq:awareness-reos-response",
    ):
        assert label in main_eqs
        assert label not in manual_labels
    assert manual_labels["sec:m2-octaves-reos"]["path"] == "typst/manual/sections/00_awareness_fixtures.typ"
    assert manual_labels["sec:m2-single-lineage-chain"]["path"] == "typst/manual/sections/00_awareness_fixtures.typ"


def test_reos_and_density_results_are_event_derived_exact_rationals():
    res = m.density_reos()
    assert res["trace_equal"] is True
    assert res["derived_bips_total"] == 5
    assert res["derived_shed_records"] == 2
    assert res["n_cell_cap4"] == 4
    assert res["n_cell_cap8"] == 7
    for key in (
        "rho_cell_4",
        "rho_cell_8",
        "rho_q4_8",
        "rho_flux_20",
        "rho_trans_net_20",
        "rho_trans_channel_20",
        "sim_opposing_rho_trans_net",
        "sim_opposing_rho_trans_channel",
        "rho_bip_10",
        "rho_bip_20",
        "rho_shed_10",
        "rho_shed_20",
        "lambda_cap_4_8",
        "lambda_win_bip_10_20",
        "lambda_win_shed_10_20",
    ):
        assert isinstance(res[key], Fraction), (key, type(res[key]))
    assert res["rho_cell_4"] == Fraction(1)
    assert res["rho_cell_8"] == Fraction(7, 8)
    assert res["rho_flux_20"] == Fraction(0)
    assert res["rho_trans_net_20"] == Fraction(1)
    assert res["rho_trans_channel_20"] == Fraction(1)
    assert res["sim_opposing_rho_trans_net"] == Fraction(0)
    assert res["sim_opposing_rho_trans_channel"] == Fraction(2)
    assert res["lambda_cap_4_8"] == Fraction(1, 32)
    assert res["lambda_win_bip_10_20"] == Fraction(1, 200)
    assert res["lambda_win_shed_10_20"] == Fraction(1, 100)


def test_common_prefix_faithful_replay_and_live_divergence():
    res = m.live_vs_playback()
    assert res["common_prefix_cut"] == 34
    assert res["faithful_replay_equal"] is True
    assert res["playback_diverges"] is True
    assert res["live_edge"] == [2, 3]
    assert res["playback_edge"] == [2, 0]
    assert res["live_current"] == Fraction(2)
    assert res["playback_current"] == Fraction(0)


def test_m2_oct_009_substitute_waves_validate_individually_and_reject_on_parent_ancestry():
    sub = m.substituted_b1_descendant_control()
    assert sub["b1_sub_valid"] is True
    assert sub["b2_sub_a_valid"] is True
    assert sub["b2_sub_b_valid"] is True
    assert m.n.validate_wave(sub["b2_sub_a"]) is True
    assert m.n.validate_wave(sub["b2_sub_b"]) is True
    assert sub["b2_sub_a"].identity != sub["b2_sub_b"].identity
    assert sub["b0_ancestry_matches_committed"] is True
    assert sub["b1_parents_actual_a"] == sub["b1_parents_actual_b"]
    assert sub["b1_parents_actual_a"] != sub["b1_parents_committed"]
    with pytest.raises(
        m.AdmissionError,
        match="individually valid exposed waves rejected: parent identities at scale B1 differ from committed ancestry",
    ):
        m.audit_exposed_hierarchy(sub["substitute_b2_waves"], sub["expected_descendants"])


def test_lineage_slot_reuse_guard_separates_slot_tag_and_unobserved_surplus():
    res = m.lineage_slot_reuse_guard()
    assert res["shared_slot_tag"] == "slot:900029"
    assert res["committed_top_parent_lineages"] == ["b2-chain-main", "b2-chain-peer"]
    assert res["reuse_ordered_parent_pairs"] == [
        [50200, 30099],
        [50201, 30099],
        [50202, 30099],
        [50203, 30099],
        [50204, 30099],
        [50205, 30099],
        [50206, 30099],
        [50207, 30099],
    ]
    assert res["reuse_run_count"] == 8
    assert res["distinct_reuse_digests"] == 8
    assert res["distinct_reuse_parent_pairs"] == 8
    assert res["all_reuse_differ_from_top"] is True
    assert res["slot_tag_alone_identifies_lineage"] is False
    assert res["emitted_shedding_surplus"] == Fraction(1)
    assert res["observed_upward_recipient_count"] == 0
    assert res["recipient_admission_status"] == "unobserved"


def test_hostile_same_scale_duplicate_substituted_descendant_and_reos_controls_are_rejected():
    with pytest.raises(m.AdmissionError, match="higher scale"):
        m.octave_ladder(mutation="same_scale_b2")
    with pytest.raises(m.AdmissionError, match="duplicate"):
        m.octave_ladder(mutation="duplicate_b1_descendant")
    with pytest.raises(m.AdmissionError, match="parent identities at scale B1 differ from committed ancestry"):
        m.octave_ladder(mutation="substituted_b1_descendant")
    with pytest.raises(m.AdmissionError, match="distinct boundary control"):
        m.density_reos(mutation="zero_control_variation")
    with pytest.raises(m.AdmissionError, match="non-retained coordinates differ"):
        m.density_reos(mutation="unmatched_control")
