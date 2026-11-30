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


def test_p7_unknown_mutations_and_unexpected_args_rejected():
    with pytest.raises(m.AdmissionError, match="unknown octave_ladder mutation"):
        m.octave_ladder(mutation="nonexistent_mutation")
    with pytest.raises(m.AdmissionError, match="unknown octave_ladder mutation"):
        m.octave_ladder(mutation=123)  # type: ignore[arg-type]
    with pytest.raises(m.AdmissionError, match="unknown density_reos mutation"):
        m.density_reos(mutation="nonexistent_mutation")
    with pytest.raises(m.AdmissionError, match="unknown density_reos mutation"):
        m.density_reos(mutation=True)  # type: ignore[arg-type]

    with pytest.raises(m.AdmissionError, match="unexpected arguments for live_vs_playback"):
        m.run_case("live_vs_playback", {"mutation": "ignored"})
    with pytest.raises(m.AdmissionError, match="unexpected arguments for lineage_slot_reuse_guard"):
        m.run_case("lineage_slot_reuse_guard", {"extra": 1})
    with pytest.raises(m.AdmissionError, match="unexpected arguments for octave_ladder"):
        m.run_case("octave_ladder", {"extra": 1})
    with pytest.raises(m.AdmissionError, match="unexpected arguments for density_reos"):
        m.run_case("density_reos", {"extra": 1})


def test_p7_audit_exposed_hierarchy_rejects_extra_or_missing_scales():
    pyr = m._cached_octave_pyramid()
    expected = dict(pyr.expected_descendants)
    assert m.audit_exposed_hierarchy(pyr.exposed_b2, expected) == expected

    # Missing scale from expected_by_scale (derived has an extra scale B0)
    missing_b0 = {2: expected[2], 1: expected[1]}
    with pytest.raises(m.AdmissionError, match="exposed hierarchy scales differ from expected scales"):
        m.audit_exposed_hierarchy(pyr.exposed_b2, missing_b0)

    # Extra scale in expected_by_scale not present in derived
    extra_b3 = {**expected, 3: ("fake-b3",)}
    with pytest.raises(m.AdmissionError, match="exposed hierarchy scales differ from expected scales"):
        m.audit_exposed_hierarchy(pyr.exposed_b2, extra_b3)


def test_p7_json_float_nan_inf_and_bad_row_hash_rejected(tmp_path: Path):
    live_sha = hashlib.sha256((ROOT / "manual/scripts/aod_awareness_octaves_reos.py").read_bytes()).hexdigest()

    for bad_token in ("1.5", "NaN", "Infinity", "-Infinity"):
        bad_file = tmp_path / f"bad_{bad_token}.jsonl"
        bad_file.write_text(f'{{"fixture_id":"X","source_sha256":"{live_sha}","val":{bad_token}}}\n', encoding="utf-8")
        with pytest.raises(m.AdmissionError, match="JSON float or non-finite literal forbidden"):
            m.load_case_rows(bad_file, expected_source_sha=live_sha)

    bad_hash_file = tmp_path / "bad_hash.jsonl"
    row_copy = dict(ROWS[0])
    row_copy["source_sha256"] = "0" * 64
    bad_hash_file.write_text(json.dumps(row_copy) + "\n", encoding="utf-8")
    with pytest.raises(m.AdmissionError, match="source_sha256 mismatch"):
        m.load_case_rows(bad_hash_file, expected_source_sha=live_sha)
    with pytest.raises(m.AdmissionError, match="source_sha256 mismatch"):
        m.main(["--check-data", "--data", str(bad_hash_file)])


def test_p7_strict_type_safe_equality_rejects_bool_int_and_float_coercion():
    assert m._strict_json_equal(1, 1) is True
    assert m._strict_json_equal(True, True) is True
    assert m._strict_json_equal(1, True) is False
    assert m._strict_json_equal(0, False) is False
    assert m._strict_json_equal(1, float("1.0")) is False
    assert m._strict_json_equal({"a": [1, 0]}, {"a": [True, 0]}) is False

    # Mutate expected_exact integer 1 -> True in M2-OCT-001 (q4_units: 1)
    row_bool_for_int = json.loads(json.dumps(ROWS[0]))
    assert row_bool_for_int["expected_exact"]["q4_units"] == 1
    row_bool_for_int["expected_exact"]["q4_units"] = True
    res_bool = m.execute_row(row_bool_for_int)
    assert res_bool["verdict"] == "PASS"
    assert res_bool["expected_matched"] is False

    # Mutate expected_exact integer 1 -> 1.0 in M2-OCT-001 (q4_units: 1)
    row_float_for_int = json.loads(json.dumps(ROWS[0]))
    row_float_for_int["expected_exact"]["q4_units"] = float("1.0")
    res_float = m.execute_row(row_float_for_int)
    assert res_float["verdict"] == "PASS"
    assert res_float["expected_matched"] is False

    # Mutate expected_exact bool True -> 1 in M2-OCT-001 (b1_match_effect: True)
    row_int_for_bool = json.loads(json.dumps(ROWS[0]))
    assert row_int_for_bool["expected_exact"]["b1_match_effect"] is True
    row_int_for_bool["expected_exact"]["b1_match_effect"] = 1
    res_int = m.execute_row(row_int_for_bool)
    assert res_int["verdict"] == "PASS"
    assert res_int["expected_matched"] is False


def test_p7_frozen_pyramid_cache_is_strictly_immutable_and_reused():
    import dataclasses

    c1 = m._cached_octave_pyramid()
    c2 = m._cached_octave_pyramid()
    assert c1 is c2
    assert isinstance(c1, m._OctavePyramidCache)

    with pytest.raises(dataclasses.FrozenInstanceError):
        c1.b2_start = 999  # type: ignore[misc]

    def _assert_deep_immutable(obj: object, path: str = "$") -> None:
        if obj is None or type(obj) in (bool, int, str, bytes, Fraction):
            return
        if type(obj) is tuple:
            for idx, item in enumerate(obj):
                _assert_deep_immutable(item, f"{path}[{idx}]")
            return
        if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
            assert obj.__dataclass_params__.frozen, f"unfrozen dataclass at {path}"
            for field in dataclasses.fields(obj):
                _assert_deep_immutable(getattr(obj, field.name), f"{path}.{field.name}")
            return
        raise AssertionError(f"mutable or non-allowlisted node at {path}: {type(obj).__name__}")

    _assert_deep_immutable(c1)


def test_f09_distinct_certified_equal_readout_returns_noninjective_control():
    """F09 negative control: distinct certified returns that are each removal-operative can yield identical continuations."""
    from dataclasses import replace

    a = m.a
    n = m.n

    s0, w0, model, _ = a.context()
    source = w0.waves[1]
    prefix_input = (a.Input(s0.present.committed, available=()),)
    pre = a.execute(s0, w0, model, prefix_input)["final"]
    assert pre.present.committed == 34

    action = a.Action(
        a.digest((w0.target, 13, Fraction(1), source.identity)),
        w0.target,
        13,
        Fraction(1),
        source.identity,
    )
    old = s0.retained[0].prior
    assert old.input_commit == 23 and old.retained_at == 24

    paths = ((0, 1, 0), (0, 2, 0))
    traces = tuple(
        replace(
            n.trace("action:" + action.identity, occurrence=i, vertices=path, dwell=0, turn=1, start_index=14 + 4 * i),
            ancestor=action.identity,
        )
        for i, path in enumerate(paths)
    )
    certs = tuple(n.certify(trace) for trace in traces)

    # Joint immutable-ledger consistency: disjoint event IDs, non-overlapping intervals, valid joint wave.
    registry = {c.certificate_digest: c for c in certs}
    joint_records = tuple((trace, cert, registry) for trace, cert in zip(traces, certs))
    joint_wave = n.wave(joint_records)
    assert n.phase_count(joint_records) == 2
    assert n.validate_wave(joint_wave) is True
    assert set(traces[0].event_ids).isdisjoint(traces[1].event_ids)
    assert traces[0].indices[-1] < traces[1].indices[0]
    assert traces[0].trace_digest != traces[1].trace_digest
    assert certs[0].certificate_digest != certs[1].certificate_digest

    priors = tuple(
        replace(
            old,
            action=action,
            action_return=trace,
            observed=Fraction(2),
            cross=(Fraction(1),),
            origin="action",
        )
        for trace in traces
    )
    world = replace(w0, actions=(action,), prior_commitments=tuple(a.digest(p) for p in priors))
    states = tuple(replace(pre, retained=(a.retain(p),)) for p in priors)
    for state in states:
        a.validate_state(state, world)
    assert states[0].retained != states[1].retained
    assert [state.retained[0].value for state in states] == [Fraction(1), Fraction(1)]

    inputs = tuple(a.Input(pre.present.committed + i, available=(source.identity,)) for i in range(4))
    removed = replace(pre, retained=())
    removal_effects = tuple(
        a.matched(state, removed, world, world, model, model, inputs, inputs)["effect"]
        for state in states
    )
    assert removal_effects == (True, True)

    pair = a.matched(states[0], states[1], world, world, model, model, inputs, inputs)
    outcomes = tuple(a.outcome(a.execute(state, world, model, inputs)["events"]) for state in states)
    assert pair["effect"] is False
    assert outcomes[0] == outcomes[1]
    assert [step[0] for step in outcomes[0]] == [35, 36, 37, 38]
    assert [step[1] for step in outcomes[0]] == [Fraction(1), Fraction(2), Fraction(3), Fraction(4)]
    assert [step[2] for step in outcomes[0]] == [(2, 3), (3, 2), (2, 3), (3, 2)]

    # Positive response-sensitive witness M2-OCT-005 executes a.matched() in a common World and diverges.
    pos = m.live_vs_playback()
    assert pos["matched_world_verified"] is True
    assert pos["faithful_replay_equal"] is True
    assert pos["playback_diverges"] is True
    assert pos["live_current"] == Fraction(2) and pos["live_edge"] == [2, 3]
    assert pos["playback_current"] == Fraction(0) and pos["playback_edge"] == [2, 0]


