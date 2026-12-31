from pathlib import Path
import importlib.util
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_audit():
    spec = importlib.util.spec_from_file_location("source_audit", ROOT / "scripts/audit_scientific_sources.py")
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    return audit


def read_all_main_source():
    parts = [ROOT / 'typst/main.typ']
    parts.extend(sorted((ROOT / 'typst/sections').glob('*.typ')))
    parts.extend(sorted((ROOT / 'typst/appendices').glob('*.typ')))
    return '\n'.join(p.read_text() for p in parts)


def test_main_note_container_language_minimalism_replacements_present():
    audit = _load_audit()
    main_typ = "\n".join(text for _, text in audit.include_graph(ROOT)[1])
    assert "<eq:cycle-valued-field-compression>" in main_typ
    assert "<eq:cycle-rd-accessor>" in main_typ
    assert "<app:proto:eq:four-step-load>" in main_typ
    assert "Under the declared single-hinge neutral-reflection" in main_typ


@pytest.mark.latex_export
def test_main_note_latex_export_container_language_minimalism_replacements_present():
    audit = _load_audit()
    main_tex = "\n".join(text for _, text in audit.latex_include_graph(ROOT)[1])
    assert r"\label{eq:cycle-valued-field-compression}" in main_tex
    assert r"\label{eq:cycle-rd-accessor}" in main_tex
    assert r"\label{app:proto:eq:four-step-load}" in main_tex
    assert "Under the declared single-hinge neutral-reflection" in main_tex
