from pathlib import Path
import csv
import re

ROOT = Path(__file__).resolve().parents[1]


def read(rel):
    p = ROOT / "typst" / rel
    if p.is_file():
        return p.read_text()
    return (ROOT / rel).read_text()


def _nw(s):
    return re.sub(r"\s+", "", s)


def brownian_text():
    return read('manual/sections/06_field_dynamics_applications.typ') + '\n' + read('manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ')


def test_brownian_section_present_and_manual_only():
    sec = read('manual/sections/06_field_dynamics_applications.typ')
    app = read('manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ')
    assert '<manual:app:coordinate-phase-cycle-delta3>' in app
    assert '#appref("manual:app:coordinate-phase-cycle-delta3")' in sec
    assert 'G3 time-resolved tracer-current fixture' in sec
    assert 'A two-dimensional microscopy slice records its projection map or ablation cut' in sec


def test_brownian_integerized_trajectory_and_q_active():
    text = brownian_text()
    text_nw = _nw(text)
    assert 'z_i=(X_i,Y_i,Z_i)inbb(Z)^3' in text_nw
    assert 'Deltaz_i^(lr((n)))=z_(i+n)-z_i=(a_i^(lr((n))),b_i^(lr((n))),c_i^(lr((n))))' in text_nw
    assert 'Q_i^(lr((n)))=(a_i^(lr((n))))^2+(b_i^(lr((n))))^2+(c_i^(lr((n))))^2inbb(Z)_(gt.eq0)' in text_nw
    assert 'Active coordinate: integerized three-dimensional displacement and phase-cycle count data' in text
    exact_chunk = read('manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ')
    forbidden = ['radial distance fit', 'diffusion coefficient fit', 'sqrt(']
    for term in forbidden:
        assert term not in exact_chunk


def test_brownian_phase_and_octant_delta3_forms_present():
    text_nw = _nw(brownian_text())
    assert 'theta_i^(lr((n)))=Q_i^(lr((n)))modbeta_a' in text_nw
    assert 'O_(theta)^(lr((n)))="#"brace.li:theta_i^(lr((n)))=thetabrace.r' in text_nw
    assert 'delta_(3,theta)^(lr((n)))=(op("sgn")(Delta_(theta)^(bb(Z),(n))),bar.vDelta_(theta)^(bb(Z),(n))bar.v)' in text_nw
    assert 'op("octant")(a_i^(lr((n))),b_i^(lr((n))),c_i^(lr((n))))inbrace.l0,dots.h,7brace.r' in text_nw
    assert 'hat(O)_q^(lr((n)))=op("IntBalance")(N_n,8)' in text_nw
    assert 'delta_(3,q)^(lr((n)))=' in text_nw


def test_brownian_integer_ratios_present():
    text_nw = _nw(brownian_text())
    assert 'R_Q^(lr((n)))=(sum_iQ_i^(lr((n))):N_n)' in text_nw
    assert 'R_x^(lr((n)))=(sum_i(a_i^(lr((n))))^2:sum_iQ_i^(lr((n))))' in text_nw
    assert 'R_y^(lr((n)))=(sum_i(b_i^(lr((n))))^2:sum_iQ_i^(lr((n))))' in text_nw
    assert 'R_z^(lr((n)))=(sum_i(c_i^(lr((n))))^2:sum_iQ_i^(lr((n))))' in text_nw
    assert 'R_(upright("oct"))^(lr((n)))=(O_0^(lr((n))):O_1^(lr((n))):dots.c:O_7^(lr((n))))' in text_nw


def test_brownian_data_outputs_exact_integer_counts():
    data_dir = ROOT / 'manual/data/brownian'
    assert (data_dir / 'brownian_sample_track.csv').exists()
    assert (data_dir / 'brownian_displacements.csv').exists()
    assert (data_dir / 'displacement_q_counts.csv').exists()
    assert (data_dir / 'phase_cycle_delta3.csv').exists()
    assert (data_dir / 'octant_delta3.csv').exists()
    assert (data_dir / 'integer_motion_ratios.csv').exists()

    disp = list(csv.DictReader((data_dir / 'brownian_displacements.csv').open()))
    assert all(int(r['Q']) == int(r['a'])**2 + int(r['b'])**2 + int(r['c'])**2 for r in disp)
    assert all(int(r['theta']) == int(r['Q']) % 5 for r in disp)

    phase = list(csv.DictReader((data_dir / 'phase_cycle_delta3.csv').open()))
    assert sum(int(r['DeltaZ']) for r in phase) == 0
    assert all(int(r['m']) == abs(int(r['DeltaZ'])) for r in phase)
    assert all(r['beta_a'] == '5' for r in phase)

    octs = list(csv.DictReader((data_dir / 'octant_delta3.csv').open()))
    assert len(octs) == 8
    assert sum(int(r['DeltaZ']) for r in octs) == 0
    assert all(int(r['m']) == abs(int(r['DeltaZ'])) for r in octs)


def test_brownian_figure_and_registry_present():
    assert (ROOT / 'manual/figures/coordinate_phase_delta3_wireframe.png').exists()
    reg = read('manual/sections/09_prediction_test_fixture_registry.typ')
    brownian_rows = [line for line in reg.splitlines() if '[3D Brownian phase-cycle fixture]' in line]
    assert len(brownian_rows) == 1
    row = brownian_rows[0]
    assert '[3D Brownian phase-cycle fixture], [G3/D0], [3D coordinate track fields]' in row
    assert re.search(
        r'3D coordinate phase-cycle CSVs \(Brownian application aliases\), integer-ratio audit, and App\.[ \u00a0~]#bare-ref\("manual:app:coordinate-phase-cycle-delta3"\)',
        row,
    )


def test_brownian_script_target_and_continuous_summary_quarantine():
    script = (ROOT / 'manual/scripts/aod_brownian_3d_phase_delta3.py').read_text()
    assert 'Q=a^2+b^2+c^2' in script
    assert 'phase residues Q mod beta_a' in script
    sec = read('manual/sections/06_field_dynamics_applications.typ')
    app = read('manual/appendices/C_3d_coordinate_phase_cycle_delta3_fixture.typ')
    assert 'Continuous summaries belong after the exact fixture as presentation or external maps.' in sec
    assert 'These Brownian application artifacts are aliases of the generic 3D coordinate phase-cycle fixture' in sec
    assert 'Continuous-motion summaries are downstream presentation maps and do not enter the exact fixture.' in app
    assert 'continuous summaries only after exact fixture' in script
