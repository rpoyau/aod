from pathlib import Path
import csv
import re

ROOT = Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / "typst" / rel).read_text()


def _nw(s):
    return re.sub(r"\s+", "", s)


def test_dec_ledger_section_placement_and_name():
    manual_main = read('manual/main.typ')
    assert '#include "sections/00_dec_ledger.typ"' in manual_main
    sec = read('manual/sections/00_dec_ledger.typ')
    assert 'D.E.C. means Declared Edge Computation ledger' in sec
    assert 'manual ledger format used to expose one declared AFC edge computation' in sec
    assert 'AFC runs raw. The trace records the run. A$Omega$D names detected motifs.' in sec


def test_dec_ledger_uses_duration_clipping_and_collision_support_not_ttl_or_higgs():
    sec = read('manual/sections/00_dec_ledger.typ')
    assert 'duration-clipping' in sec
    assert 'collision-support trace status' in sec


def test_dec_exact_kernel_fractions_in_csv():
    path = ROOT / 'manual/data/dec/dec_one_node_ledger_example.csv'
    rows = list(csv.DictReader(path.open()))
    assert [r['neighbor'] for r in rows] == ['(1,0,0,0)', '(0,1,0,0)', '(0,0,1,0)', '(0,0,0,1)']
    assert [r['probability_exact'] for r in rows] == ['1/8', '1/8', '1/2', '1/4']
    assert [r['route'] for r in rows] == ['outgoing', 'returned', 'hinge', 'outgoing']


def test_dec_hinge_slide_fractions_and_route_labels():
    path = ROOT / 'manual/data/dec/dec_hinge_slide_example.csv'
    rows = list(csv.DictReader(path.open()))
    assert [r['probability_exact'] for r in rows] == ['3/7', '3/7', '1/7']
    assert [r['route'] for r in rows] == ['returned', 'returned', 'outgoing']
    assert 'return' not in [r['route'] for r in rows]
    assert 'out' not in [r['route'] for r in rows]


def test_dec_section_exact_arithmetic_statements():
    sec = _nw(read('manual/sections/00_dec_ledger.typ'))
    assert 'P^(upright("iso"))(e_i;B)=frac(1,4)' in sec
    assert 'w=(1,1,4,2)' in sec
    assert 'P^(upright("ani"))=(1slash8,1slash8,1slash2,1slash4)' in sec
    assert "w'((e_1,-1),(e_2,-1),(e_3,+1))=(3,3,1)" in sec
    assert 'P_(upright("returned"))=3slash7+3slash7=6slash7' in sec
    assert 'P_(upright("outgoing"))=1slash7' in sec
    assert 'p^D=C_3rho^D_(omega)=12' in sec
    assert 'SADARop_B=p^DA_(12)=12(1slash3)=4' in sec
    assert 'A_(21)=-1slash3' in sec
    assert 'SADARop_B=-4' in sec
    assert 'Delta_(upright("close"))=P^D-C_(upright("close"))=3' in sec
    assert 'X_(upright("shedding"))=max(0,Delta_(upright("close")))=3' in sec


def test_dec_delta3_requires_comparator_language():
    sec = read('manual/sections/00_dec_ledger.typ')
    assert 'Fixture-comparator rows form exact $delta_3$ tallies.' in sec
    assert 'Fixture-comparator rows record exact $delta_3$ residuals. Boundary-route rows record boundary values and route audits.' in sec


def test_tau_missing_burden_exact_ratio_csv_and_manual():
    path = ROOT / 'manual/data/dec/tau_missing_burden_exact_ratio_patch.csv'
    rows = list(csv.DictReader(path.open()))
    assert rows[0]['candidate'] == '1:2:9_yro'
    assert rows[0]['alias'] == 'Dimonnanyro'
    assert rows[0]['missing_num'] == '31'
    assert rows[0]['missing_den'] == '50'
    assert rows[0]['missing_frac_exact'] == '31/50'
    assert rows[0]['missing_fraction_display'] == '0.62'
    field_dyn = _nw(read('manual/sections/06_field_dynamics_applications.typ'))
    assert 'upright("miss")_(tau)(1":"2":"9_(upright("yro")))=frac(31,50)' in field_dyn
    assert 'upright("missing_fraction_display")=0.62' in field_dyn


def test_dec_blocking_rule_and_bridge_sentence():
    sec = read('manual/sections/00_dec_ledger.typ')
    assert 'Blocking is zero admissibility.' in sec
    assert 'renormalized over branch-oriented continuations' in sec
    assert 'prior hinge-state row $(e_3 ,0)$ attempts same-resolution dwell' in sec
    assert 'op("adm")(e_3,0;B)=0' in _nw(sec)
    assert 'not the edge slot $e_3$ itself' in sec
    assert 'may re-enter only as an admitted branch state' in sec


def test_dec_audit_hooks_present():
    sec = read('manual/sections/00_dec_ledger.typ')
    sec_nw = _nw(sec)
    assert 'sum_eP(e;B)=1' in sec_nw
    assert 'Zero admissibility gives zero probability' in sec
    assert 'upright("Adm")^0_B(e,sigma)=emptyset' in sec_nw
    assert 'SADARop_B(C_(macron(e)))=-SADARop_B(C_e)' in sec_nw
    assert 'decimal shown only as a display coordinate' in sec
