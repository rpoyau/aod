"""Focused tests for the AOD-Net Hot Marie interactive inquiry Manual fixture and
relation-destroying admission controls (`M2-INQ-001` through `M2-INQ-004`)."""
from __future__ import annotations

from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "manual/scripts"))
import aod_awareness_hot_marie_inquiry as m  # noqa: E402

ROWS = [
    json.loads(line)
    for line in (ROOT / "manual/data/awareness/awareness_hot_marie_inquiry_cases.jsonl")
    .read_text(encoding="utf-8")
    .splitlines()
    if line.strip()
]


@pytest.mark.parametrize("row", ROWS, ids=[r["fixture_id"] for r in ROWS])
def test_exact_hot_marie_inquiry_witness_and_controls(row):
    actual = m.execute_row(row)
    assert actual["expected_matched"], actual


def test_dataset_provenance_source_hash_and_positive_hostile_coverage():
    assert len(ROWS) == 4
    assert [r["fixture_id"] for r in ROWS] == [f"M2-INQ-{i:03d}" for i in range(1, 5)]
    expected_sha = hashlib.sha256(
        (ROOT / "manual/scripts/aod_awareness_hot_marie_inquiry.py").read_bytes()
    ).hexdigest()
    kinds = {r["case_kind"] for r in ROWS}
    assert kinds == {"positive", "hostile"}
    for row in ROWS:
        assert row["claim_id"] == "M2_HOT_MARIE_INQUIRY"
        assert row["source"] == "manual/scripts/aod_awareness_hot_marie_inquiry.py"
        assert row["source_sha256"] == expected_sha
        assert row["randomness"] == "none"
        assert row["record_class"] == "DECLARED_EXACT_MODEL"


def test_specimen_exact_rational_units_history_order_and_missing_premise():
    row0 = ROWS[0]
    res = m.verify_hot_marie_inquiry_record(dict(row0["inputs"]))
    assert res["producing_commit"] == m.PINNED_AOD_NET_COMMIT
    assert res["passive_3way_t3b_sha256_prefix"] == m.PINNED_T3B_PASSIVE_SHA256_PREFIX
    assert res["five_liz_cuts"] == [2782, 2808, 2816]
    assert res["five_jo_cuts"] == [2961, 2987, 2995]
    assert res["pupil_withheld_cuts"] == [3170, 3178]
    assert res["causal_fold_id"] == 900020
    assert res["causal_score_delta"] == 6
    assert res["causal_restored_exact"] is True
    assert res["exposed_inner_count"] == 2
    assert res["rho_b0"] == Fraction(895, 32768)
    assert res["rho_cell"] == Fraction(245, 12288)
    assert res["rho_q4"] == Fraction(245, 248)
    assert res["clamp_closures"] == [5, 0, 60]
    assert res["lag_tie_free_pair"] == [32, 0]
    assert res["named_family_projection_status"] == "missing_premise"


def test_relation_destroying_controls_raise_admission_error():
    with pytest.raises(m.AdmissionError, match="inner lineage and scope map"):
        m.run_hostile_control("substituted_outer_parent")
    with pytest.raises(m.AdmissionError, match="bound component traces required"):
        m.run_hostile_control("bare_pq_name")
    with pytest.raises(m.AdmissionError, match="higher scale"):
        m.run_hostile_control("aliased_inner_as_outer")


def test_tampered_specimen_provenance_cut_order_and_family_gate_fail_closed():
    base = json.loads(json.dumps(ROWS[0]["inputs"]))

    bad_sha = json.loads(json.dumps(base))
    bad_sha["provenance"]["kernel_unified_dec_sha256"] = "0" * 64
    with pytest.raises(m.AdmissionError, match="kernel_unified_dec_sha256"):
        m.verify_hot_marie_inquiry_record(bad_sha)

    bad_cuts = json.loads(json.dumps(base))
    bad_cuts["worked_decision"]["five_liz_cuts"] = [2808, 2808, 2816]
    with pytest.raises(m.AdmissionError, match="strictly increasing"):
        m.verify_hot_marie_inquiry_record(bad_cuts)

    bad_fam = json.loads(json.dumps(base))
    bad_fam["named_family_projection"]["status"] = "admitted"
    with pytest.raises(m.AdmissionError, match="missing_premise"):
        m.verify_hot_marie_inquiry_record(bad_fam)


def test_manual_hot_marie_anchor_is_active_and_main_anchors_stay_owned():
    spec = importlib.util.spec_from_file_location(
        "audit_scientific_sources_inq", ROOT / "scripts/audit_scientific_sources.py"
    )
    audit = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(audit)
    main_eqs = audit.equations(ROOT, "main")
    manual_labels = audit.label_map(ROOT, "manual")
    for label in (
        "eq:awareness-active",
        "eq:awareness-iterated-carriage",
        "eq:fold-outer-closure",
        "eq:expose-inner-lineage",
        "eq:awareness-cell-density",
        "eq:awareness-reos-response",
        "eq:cadence-ratio",
        "eq:relational-time",
    ):
        assert label in main_eqs
        assert label not in manual_labels
    assert manual_labels["sec:awareness-hot-marie-inquiry"]["path"] == "typst/manual/sections/00_awareness_fixtures.typ"
    assert manual_labels["sec:m2-octaves-reos"]["path"] == "typst/manual/sections/00_awareness_fixtures.typ"
    assert manual_labels["sec:m2-single-lineage-chain"]["path"] == "typst/manual/sections/00_awareness_fixtures.typ"
