from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / "typst" / rel).read_text()


def _nw(s):
    return re.sub(r"\s+", "", s)


def test_reclosure_split_uses_outward_remainder_not_exo_remainder():
    text = _nw(read('sections/06_field.typ'))
    assert 'X_W^(upright("out"))=(1-lambda_(upright("reclose")))X_(upright("shedding"))' in text
    assert 'X_W^(upright("exo"))=(1-lambda_(upright("reclose")))X_(upright("shedding"))' not in text
    assert 'X_W^(upright("out"))=X_(upright("exo"))+X_(upright("redir"))+X_(upright("open"))' in text


def test_flip_class_uses_sheddic_route_not_bare_sheddic():
    text = _nw(read('manual/sections/06_field_dynamics_applications.typ'))
    assert 'upright("sheddic_route")' in text
    assert 'upright("early_coupling"),upright("fizz"),upright("pending"),upright("sheddic")' not in text


def test_cycle_shedding_demo_uses_outward_remainder():
    text = read('appendices/D_cycle_shedding_demonstration.typ')
    assert 'outward remainder' in text
    assert 'O_t) exoshedding' not in text
