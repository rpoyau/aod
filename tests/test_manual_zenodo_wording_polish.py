from pathlib import Path
import re
import pytest

ROOT = Path(__file__).resolve().parents[1]


def read(rel):
    p = ROOT / "typst" / rel
    if p.is_file():
        return p.read_text()
    return (ROOT / rel).read_text()


def _nw(s):
    return re.sub(r"\s+", "", s)


def test_higgs_external_data_comparison_record_wording():
    text = read('manual/sections/01_rest_energy_prediction.typ')
    assert 'Table\u00a0#bare-ref("tab:manual-higgs-lhc-comparison") records the declared Higgs mass-input rows' in text or 'Table #bare-ref("tab:manual-higgs-lhc-comparison") records the declared Higgs mass-input rows' in text


def test_solar_observable_map_affirmative_scope():
    text = read('manual/sections/05_solar_system_field_tests.typ')
    assert 'map value, target, residual/error, and citation' in text
    assert 'Input audit: target values are cited' in text


def test_sparc_scope_and_uncertainty_policy_are_data_scoped():
    text = read('manual/sections/06_field_dynamics_applications.typ')
    assert 'G0 active input fields' in text
    assert 'sigma_U=2V^(upright("obs"))sigma_V' in _nw(text)
    assert 'G1/G2/G3 packages carry angular, vertical, or time-flow fields through declared source or proxy rows' in text


def test_lensing_l3_data_package_wording():
    text = read('manual/sections/07_galactic_lensing_plan.typ') + read('manual/sections/09_prediction_test_fixture_registry.typ')
    assert 'L3 lensing input package' in text
    assert 'L3 input-manifest row' in text


def test_pdf_metadata_declared_in_main_and_manual():
    main_pre = (ROOT / 'typst/preamble.typ').read_text()
    manual_pre = (ROOT / 'typst/manual/preamble.typ').read_text()
    assert 'title: "Alpha↔Omega Dynamics (AΩD)"' in main_pre
    assert 'title: "Alpha↔Omega Dynamics (AΩD) - Manual"' in manual_pre


@pytest.mark.latex_export
def test_latex_export_pdf_metadata_declared_in_main_and_manual():
    main_tex = (ROOT / 'latex/preamble.tex').read_text()
    manual_tex = (ROOT / 'latex/manual/preamble.tex').read_text()
    assert r'\hypersetup{' in main_tex
    assert 'pdftitle={Alpha↔Omega Dynamics (AΩD)}' in main_tex
    assert 'The Hidden Temporal Dynamics of Stokes; The Art Of The Leprechaun: Fractal Calculus; AFC/AOD temporal dynamics' in main_tex
    assert 'pdftitle={Alpha↔Omega Dynamics (AΩD) - Manual}' in manual_tex
    assert 'The Hidden Temporal Dynamics of Stokes Manual; The Art Of The Leprechaun: Fractal Calculus; AFC/AOD finite simulation fixtures' in manual_tex


def test_simulation_data_card_present_r59():
    scope = read('manual/sections/00_scope.typ')
    assert 'C_(upright("support"))' in scope
    assert 'Pi_(upright("report"))' in scope
    assert 'epsilon_(upright("report"))' in scope
    assert 'upright("src")' in scope


def test_registry_completion_rules_are_affirmative_r59():
    registry = read('manual/sections/09_prediction_test_fixture_registry.typ')
    assert 'External-comparison rows record' in registry
    assert 'Observable-map fixture rows record' in registry
    assert 'Benchmark-dataset rows record' in registry
    assert 'Cross-return rows record' in registry


def test_swells_k0_target_acquisition_fields_only_r61():
    table = (ROOT / 'manual/data/lensing/swells_k0_target_tallies_table.tex').read_text()
    typ_table = (ROOT / 'typst/manual/tables/swells_k0_target_tallies_table.typ').read_text()
    csv = (ROOT / 'manual/data/lensing/swells_k0_target_tallies_delta3_acquisition.csv').read_text()
    for tbl in (table, typ_table):
        assert 'SWELLS K0 target-side acquisition fields' in tbl
        for forbidden in ['prediction not joined', 'not scored', 'T^\\times tally', '\\delta_3 status', 'T_cross_predicted_tally', 'delta_3_status']:
            assert forbidden not in tbl
    assert 'Target family & Class $k$ & $O$ tally' in table
    assert '[Target family], [Class $k$], [$O$ tally]' in typ_table
    for forbidden in ['prediction not joined', 'not scored', 'T^\\times tally', '\\delta_3 status', 'T_cross_predicted_tally', 'delta_3_status']:
        assert forbidden not in csv


@pytest.mark.latex_export
def test_latex_export_swells_k0_target_acquisition_fields_only_r61():
    gen_table = (ROOT / 'latex/manual/data/lensing/swells_k0_target_tallies_table.tex').read_text()
    assert 'SWELLS K0 target-side acquisition fields' in gen_table
    for forbidden in ['prediction not joined', 'not scored', 'T^\\times tally', '\\delta_3 status', 'T_cross_predicted_tally', 'delta_3_status']:
        assert forbidden not in gen_table
    assert 'Target family & Class $k$ & $O$ tally' in gen_table


def test_main_walk_support_audit_affirmative_r61():
    app = read('appendices/H_combinatorics_rd_tests.typ')
    assert 'A walk-support reduction records declared first-branch support' in app


def test_r71_final_af_lexical_table_pass():
    scope = read('manual/sections/00_scope.typ')
    rest = read('manual/sections/01_rest_energy_prediction.typ')
    assert 'Projection and marginalization maps carry their own comparison coordinates and uncertainty records' in scope
    assert '#tabref("tab:ao-field-fractal-properties")' in rest
    assert '#maintable("main:tab:ao-field-fractal-properties")' not in rest
