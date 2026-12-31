from pathlib import Path
import csv
import re

ROOT = Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / "typst" / rel).read_text()


def _nw(s):
    return re.sub(r"\s+", "", s)


def test_field_tunnelling_placement_and_scope():
    sec = read('manual/sections/00_dec_ledger.typ')
    assert 'Field tunnelling is a D0 exact internal fixture' in sec
    assert 'scalar tunnel contribution' in sec


def test_field_tunnelling_exact_arithmetic_in_manual():
    sec = read('manual/sections/00_dec_ledger.typ')
    sec_nw = _nw(sec)
    assert 'op("adm")(e_0;Bbar.vt)=0' in sec_nw
    assert 'op("Slide")_(mu)(Bbar.vt)=brace.ls_1,dots.h,s_nbrace.r' in sec_nw
    assert 'Z_(upright("slide"))(Bbar.vt)' in sec_nw
    assert 'P_(upright("slide"))(s_i;Bbar.vt)' in sec_nw
    assert 's_(upright("tunnel"))=(e_3,+1)' in sec_nw
    assert 'P_(upright("tunnel"))=1slash7' in sec_nw
    assert 'rho^D_(omega,s_(upright("tunnel")))=min(5,2)=2' in sec_nw
    assert 'p^D_(s_(upright("tunnel")))=3dot.op2=6' in sec_nw
    assert 'T^D_(upright("tunnel"))=(1slash7)dot.op6=6slash7' in sec_nw
    assert 'The tunnel contribution is the window-clipped pressure carried by the slide-compatible outgoing successor.' in sec


def test_field_tunnelling_csv_exact_values():
    path = ROOT / 'manual/data/dec/field_tunnelling_hinge_slide_window_clip.csv'
    rows = list(csv.DictReader(path.open()))
    assert len(rows) == 3
    assert [r['slide_branch'] for r in rows] == ['e1:-1', 'e2:-1', 'e3:+1']
    assert [r['P_num'] + '/' + r['P_den'] for r in rows] == ['3/7', '3/7', '1/7']
    tunnel = [r for r in rows if r['is_tunnel_branch'] == '1'][0]
    assert tunnel['slide_branch'] == 'e3:+1'
    assert tunnel['direct_adm'] == '0'
    assert tunnel['P_num'] == '1' and tunnel['P_den'] == '7'
    assert tunnel['RD'] == '5'
    assert tunnel['omega'] == '2'
    assert tunnel['rhoD_omega'] == '2'
    assert tunnel['C3'] == '3'
    assert tunnel['pD'] == '6'
    assert tunnel['tunnel_contribution_num'] == '6'
    assert tunnel['tunnel_contribution_den'] == '7'


def test_registry_contains_field_tunnelling_row():
    reg = read('manual/sections/09_prediction_test_fixture_registry.typ')
    assert '[Field tunnelling hinge-slide fixture], [D0], [integer fixture fields]' in reg
    assert 'T^D_(upright("tunnel"))' in reg
