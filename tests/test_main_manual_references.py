"""Typed Main references fail closed and use the imported published numbers."""
import importlib.util
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
XELATEX = shutil.which("xelatex")
TARGETS = (
    "typst/manual/sections/00_awareness_fixtures.typ",
    "typst/manual/sections/00_native_closure_wave_temporal_fixtures.typ",
    "typst/manual/sections/00_dec_ledger.typ",
)
GENERATED_TARGETS = (
    "latex/manual/sections/00_awareness_fixtures.tex",
    "latex/manual/sections/00_native_closure_wave_temporal_fixtures.tex",
    "latex/manual/sections/00_dec_ledger.tex",
)
SECTION_TARGETS = {
    "subsec:q4-hamming-ternary-kernel": "typst/sections/06_wave_state_relational_time.typ",
    "sec:afc-stokes-seed": "typst/sections/06_field.typ",
    "subsec:q4-four-edge-implementation": "typst/sections/03_afc_basis.typ",
    "subsec:hinge-slide": "typst/sections/06_wave_state_relational_time.typ",
    "subsec:sadar": "typst/sections/06_field.typ",
    "subsec:all-scale-duon-wavelet-packets": "typst/sections/06_wave_state_relational_time.typ",
    "subsec:packet-shell-kick-reflection": "typst/sections/06_field.typ",
    "subsec:aod-wavelet-continuation": "typst/sections/06_wave_state_relational_time.typ",
}


def test_targeted_main_references_bind_to_numbered_equations_or_sections():
    spec = importlib.util.spec_from_file_location(
        "format_reference_audit", ROOT / "scripts/audit_scientific_sources.py"
    )
    audit = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = audit
    spec.loader.exec_module(audit)
    equations = audit.equations(ROOT)
    labels = audit.label_map(ROOT)
    references = []
    for path in TARGETS:
        text = (ROOT / path).read_text()
        for kind, key in re.findall(r'#(mainequation|mainsection)\("main:([^"]+)"\)', text):
            references.append((kind, key))
            assert key in labels, (path, key)
            if kind == "mainequation":
                assert key in equations, (path, key)
            else:
                assert key in SECTION_TARGETS
                assert labels[key]["path"] == SECTION_TARGETS[key]
    assert set(references) == {
        ('mainequation', 'eq:aod-wavelet-continuation'),
        ('mainequation', 'eq:atomic-h1'),
        ('mainequation', 'eq:awareness-active'),
        ('mainequation', 'eq:awareness-carriage'),
        ('mainequation', 'eq:awareness-cell-density'),
        ('mainequation', 'eq:awareness-iterated-carriage'),
        ('mainequation', 'eq:awareness-operative-set'),
        ('mainequation', 'eq:awareness-reos-response'),
        ('mainequation', 'eq:awareness-state-factorization'),
        ('mainequation', 'eq:b-scoped-flux-antisymmetry'),
        ('mainequation', 'eq:b-scoped-stokes'),
        ('mainequation', 'eq:causal-update'),
        ('mainequation', 'eq:closure-certificate'),
        ('mainequation', 'eq:closure-phase'),
        ('mainequation', 'eq:closure-phase-window'),
        ('mainequation', 'eq:closure-residual'),
        ('mainequation', 'eq:coupling-trace'),
        ('mainequation', 'eq:cumulative-closure-counts'),
        ('mainequation', 'eq:duad-same-current'),
        ('mainequation', 'eq:duon-wavelet-packet'),
        ('mainequation', 'eq:exoshedding-lift'),
        ('mainequation', 'eq:expose-inner-lineage'),
        ('mainequation', 'eq:field-organization'),
        ('mainequation', 'eq:field-count-term'),
        ('mainequation', 'eq:first-anchor'),
        ('mainequation', 'eq:flux-types'),
        ('mainequation', 'eq:fold-outer-closure'),
        ('mainequation', 'eq:fourier-transform'),
        ('mainequation', 'eq:fractal-tesseract-cycle-range'),
        ('mainequation', 'eq:frg-identity-two-gate'),
        ('mainequation', 'eq:frg-return-relation'),
        ('mainequation', 'eq:hinge-chirality-flip'),
        ('mainequation', 'eq:hinge-chirality-tag'),
        ('mainequation', 'eq:hinge-grammar'),
        ('mainequation', 'eq:hinge-saturation'),
        ('mainequation', 'eq:hinge-saturation-weighted'),
        ('mainequation', 'eq:motif-admission'),
        ('mainequation', 'eq:operative-self'),
        ('mainequation', 'eq:operative-source-removal'),
        ('mainequation', 'eq:packet-rank-transport'),
        ('mainequation', 'eq:packet-recipient-three-outcomes'),
        ('mainequation', 'eq:packet-shedding-conservation'),
        ('mainequation', 'eq:packet-standing-propagating-split'),
        ('mainequation', 'eq:rcd-additive-realization'),
        ('mainequation', 'eq:rcd-coupling'),
        ('mainequation', 'eq:recipient-event-lattice'),
        ('mainequation', 'eq:reflected-leg-bound'),
        ('mainequation', 'eq:relational-time'),
        ('mainequation', 'eq:retained-rebalancing'),
        ('mainequation', 'eq:return-identity'),
        ('mainequation', 'eq:shed-continuation-witness'),
        ('mainequation', 'eq:shedding-excess'),
        ('mainequation', 'eq:wave-identity'),
        ('mainequation', 'eq:wave-update-trace'),
        ('mainequation', 'eq:wavelet-cancellation-retention'),
        ('mainequation', 'eq:wavelet-overlap-dedup'),
        ('mainequation', 'eq:wavelet-reference-timing'),
        ('mainsection', 'sec:afc-stokes-seed'),
        ('mainsection', 'subsec:all-scale-duon-wavelet-packets'),
        ('mainsection', 'subsec:aod-wavelet-continuation'),
        ('mainsection', 'subsec:hinge-slide'),
        ('mainsection', 'subsec:packet-shell-kick-reflection'),
        ('mainsection', 'subsec:q4-four-edge-implementation'),
        ('mainsection', 'subsec:q4-hamming-ternary-kernel'),
        ('mainsection', 'subsec:sadar'),
    }
    local = audit.equations(ROOT, 'manual')
    moved = {'eq:awareness-response', 'eq:awareness-causal-difference',
             'eq:action-return-retention', 'eq:awareness-shedding-bridge',
             'eq:awareness-conditioned-shedding', 'eq:mindfulness-stability',
             'eq:sadar-rational-response'}
    text = (ROOT / TARGETS[0]).read_text()
    for key in moved:
        assert key in local and key not in equations
        assert f'#eqref("{key}")' in text
        assert ('mainequation', key) not in references


@pytest.mark.latex_export
def test_latex_export_targeted_main_references_match_typst():
    references = []
    for path in TARGETS:
        text = (ROOT / path).read_text()
        for kind, key in re.findall(r'#(mainequation|mainsection)\("main:([^"]+)"\)', text):
            references.append((kind, key))
    gen_references = []
    for path in GENERATED_TARGETS:
        text = (ROOT / path).read_text()
        for kind, key in re.findall(r"\\(mainequation|mainsection)\{main:([^}]+)\}", text):
            gen_references.append((kind, key))
    assert set(gen_references) == set(references)
    moved = {'eq:awareness-response', 'eq:awareness-causal-difference',
             'eq:action-return-retention', 'eq:awareness-shedding-bridge',
             'eq:awareness-conditioned-shedding', 'eq:mindfulness-stability',
             'eq:sadar-rational-response'}
    gen_text = (ROOT / GENERATED_TARGETS[0]).read_text()
    for key in moved:
        assert r"\eqref{" + key + "}" in gen_text


def _argument_end(text, opening):
    """Find a note's closing group while retaining its nested source commands."""
    depth = 1
    for index in range(opening + 1, len(text)):
        if text[index] in "{}" and text[index - 1] != "\\":
            depth += 1 if text[index] == "{" else -1
            if depth == 0:
                return index + 1
    raise AssertionError("Unclosed Literature note")


def _latex(directory):
    return subprocess.run(
        [XELATEX, "-recorder", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
        cwd=directory, capture_output=True, text=True, timeout=30,
    )


@pytest.fixture
def documents(tmp_path, request):
    if XELATEX is None:
        pytest.skip("XeLaTeX is required for reference integration tests")
    root = tmp_path / "source"
    manual = root / "manual"
    manual.mkdir(parents=True)
    legacy = getattr(request, "param", {})
    equation_number = (
        r"\theHsection.\arabic{equation}" if legacy.get("equations")
        else r"\arabic{equation}"
    )
    equation_format = r"\renewcommand{\theHequation}{" + equation_number + "}\n"
    appendix_prefix = "appendix" if legacy.get("appendix") else "section"
    appendix_anchor = (
        r"\makeatletter\edef\aodTestDesiredHref{" + appendix_prefix + r".\theHsection}"
        r"\ifx\@currentHref\aodTestDesiredHref\else"
        r"\Hy@raisedlink{\hyper@anchorstart{\aodTestDesiredHref}\hyper@anchorend}\fi"
        r"\global\let\@currentHref\aodTestDesiredHref"
        r"\makeatother" + "\n"
    )
    (root / "main.tex").write_text(
        "\\documentclass{article}\n\\usepackage{amsmath,caption}\n\\usepackage{hyperref}\n"
        + equation_format +
        "\\begin{document}\n\\section{Source}\\label{sec:source}\n"
        "\\label{eq:prose}\n\\input{proof.tex}\n"
        "\\begin{table}\\caption{Source table}\\label{tab:source}\\end{table}\n"
        "\\appendix\\section{Appendix source}\n" + appendix_anchor +
        "\\label{app:source}\n"
        "\\begin{equation}y=y\\label{eq:appendix-source}\\end{equation}\n"
        "\\end{document}\n"
    )
    (root / "proof.tex").write_text(
        "\\setcounter{equation}{7}\n"
        "\\begin{equation}x=x\\label{eq:source}\\end{equation}\n"
        "\\begin{equation*}x=x\\tag{RG4}\\label{eq:tagged}\\end{equation*}\n"
    )
    (root / "refs.bib").write_text("% Declared Main bibliography.\n")
    for _ in range(2):
        result = _latex(root)
        assert result.returncode == 0, result.stdout
    shutil.copyfile(ROOT / "latex/manual/preamble.tex", manual / "preamble.tex")
    return root, manual


def _manual(documents, content):
    _, manual = documents
    (manual / "main.tex").write_text(
        "\\documentclass{article}\n\\input{preamble.tex}\n"
        "\\begin{document}\n" + content + "\n\\end{document}\n"
    )
    return _latex(manual)


@pytest.mark.latex_export
def test_imported_main_numbers_are_not_hardcoded(documents):
    result = _manual(documents, r"\mainequation{main:eq:source}; \mainsection{main:sec:source}.")
    assert result.returncode == 0, result.stdout
    _, manual = documents
    pdftotext = shutil.which("pdftotext")
    if pdftotext is not None:
        text = subprocess.run(
            [pdftotext, str(manual / "main.pdf"), "-"], capture_output=True,
            text=True, check=True, timeout=10,
        ).stdout
        assert "Main (8)" in text
        assert "Main §1" in text
    log = (manual / "main.log").read_text()
    assert "Reference `main:" not in log
    # xr-hyper's imported URL is the delivered root sibling, not ../main.pdf.
    probe = _manual(documents, r"\makeatletter\typeout{AOD-URL:\getrefbykeydefault{main:eq:source}{url}{MISSING}}\makeatother")
    assert probe.returncode == 0, probe.stdout
    assert "AOD-URL:main.pdf" in probe.stdout


@pytest.mark.latex_export
@pytest.mark.parametrize("filename", ["main.aux", "main.fls"])
def test_missing_main_build_file_is_rejected(documents, filename):
    root, _ = documents
    (root / filename).unlink()
    result = _manual(documents, r"\mainequation{main:eq:source}")
    assert result.returncode != 0
    assert "Missing Main build file" in result.stdout


@pytest.mark.latex_export
def test_main_input_newer_than_aux_is_rejected(documents):
    root, _ = documents
    when = (root / "main.aux").stat().st_mtime + 5
    os.utime(root / "proof.tex", (when, when))
    result = _manual(documents, r"\mainequation{main:eq:source}")
    assert result.returncode != 0
    assert "Stale Main AUX" in result.stdout
    assert "proof.tex" in result.stdout


@pytest.mark.latex_export
def test_main_bibliography_newer_than_aux_is_rejected(documents):
    root, _ = documents
    when = (root / "main.aux").stat().st_mtime + 5
    os.utime(root / "refs.bib", (when, when))
    result = _manual(documents, r"\mainequation{main:eq:source}")
    assert result.returncode != 0
    assert "Stale Main AUX" in result.stdout
    assert "refs.bib" in result.stdout


@pytest.mark.latex_export
def test_missing_recorded_main_input_is_rejected(documents):
    root, _ = documents
    (root / "proof.tex").unlink()
    result = _manual(documents, r"\mainequation{main:eq:source}")
    assert result.returncode != 0
    assert "Missing Main input" in result.stdout


@pytest.mark.latex_export
def test_newer_generated_main_bbl_is_not_a_manual_input(documents):
    root, manual = documents
    bbl = root / "main.bbl"
    bbl.write_text("Generated Main bibliography.\n")
    when = (root / "main.aux").stat().st_mtime + 5
    os.utime(bbl, (when, when))
    with (root / "main.fls").open("a") as stream:
        stream.write("INPUT ./main.bbl\n")
    result = _manual(documents, r"\mainequation{main:eq:source}")
    assert result.returncode == 0, result.stdout
    assert "main.bbl" not in (manual / "main.fls").read_text()


@pytest.mark.latex_export
def test_main_bibliography_labels_are_not_imported(documents):
    root, _ = documents
    with (root / "main.aux").open("a") as stream:
        stream.write("\\bibcite{samekey}{99}\n")
    result = _manual(documents, (
        r"\makeatletter\@ifundefined{b@main:samekey}"
        r"{\typeout{AOD-BIB:ISOLATED}}{\typeout{AOD-BIB:LEAKED}}\makeatother"
    ))
    assert result.returncode == 0, result.stdout
    assert "AOD-BIB:ISOLATED" in result.stdout


@pytest.mark.latex_export
def test_unresolved_main_key_is_rejected(documents):
    result = _manual(documents, r"\mainequation{main:eq:absent}")
    assert result.returncode != 0
    assert "Unresolved Main reference" in result.stdout


@pytest.mark.latex_export
def test_imported_tagged_equation_appendix_and_table_render_their_types(documents):
    result = _manual(documents, (
        r"\mainequation{main:eq:tagged}; \mainappendix{main:app:source}; "
        r"\maintable{main:tab:source}."
    ))
    assert result.returncode == 0, result.stdout
    pdftotext = shutil.which("pdftotext")
    if pdftotext is not None:
        text = subprocess.run(
            [pdftotext, str(documents[1] / "main.pdf"), "-"], capture_output=True,
            text=True, check=True, timeout=10,
        ).stdout
        assert "Main (RG4)" in text
        assert "Main App. A" in text
        assert "Main Table 1" in text


@pytest.mark.latex_export
def test_non_rg_ams_anchor_is_rejected_as_a_main_equation(documents):
    root, _ = documents
    with (root / "main.aux").open("a") as stream:
        stream.write("\\newlabel{eq:fake}{{Scope}{1}{Prose}{AMS.999}{}}\n")
    result = _manual(documents, r"\mainequation{main:eq:fake}")
    assert result.returncode != 0
    assert "Wrong Main reference type" in result.stdout


@pytest.mark.latex_export
@pytest.mark.parametrize("documents", [
    {},
    {"equations": True},
    {"appendix": True},
    {"equations": True, "appendix": True},
], indirect=True, ids=["current", "legacy-equations", "legacy-appendix", "legacy-both"])
def test_current_and_legacy_published_destinations_are_accepted(documents):
    root, manual = documents
    source = (root / "main.tex").read_text()
    hierarchical = r"\theHsection.\arabic{equation}" in source
    legacy_appendix = r"\edef\aodTestDesiredHref{appendix." in source
    expected = {
        "eq:source": "equation.1.8" if hierarchical else "equation.8",
        "eq:appendix-source": "equation.A.9" if hierarchical else "equation.9",
        "app:source": "appendix.A" if legacy_appendix else "section.A",
    }
    aux = (root / "main.aux").read_text()
    for key, anchor in expected.items():
        line = next(line for line in aux.splitlines() if line.startswith(r"\newlabel{" + key + "}"))
        assert "{" + anchor + "}" in line, (key, line)
    result = _manual(documents, (
        r"\mainequation{main:eq:source}; \mainequation{main:eq:appendix-source}; "
        r"\mainequation{main:eq:tagged}; \mainappendix{main:app:source}."
    ))
    assert result.returncode == 0, result.stdout
    assert "Reference `main:" not in (manual / "main.log").read_text()
    pdftotext = shutil.which("pdftotext")
    if pdftotext is not None:
        text = subprocess.run(
            [pdftotext, str(manual / "main.pdf"), "-"], capture_output=True,
            text=True, check=True, timeout=10,
        ).stdout
        for printed in ("Main (8)", "Main (9)", "Main (RG4)", "Main App. A"):
            assert printed in text


@pytest.mark.latex_export
@pytest.mark.parametrize("anchor", [
    "section.1.1", "appendix.A", "equation.A", "equation.1.A", "equation.K.2", "AMS.1.1",
])
def test_legacy_equation_grammar_rejects_other_types_and_malformed_destinations(documents, anchor):
    root, _ = documents
    with (root / "main.aux").open("a") as stream:
        stream.write("\\newlabel{eq:fake}{{RG4}{1}{Source}{" + anchor + "}{}}\n")
    result = _manual(documents, r"\mainequation{main:eq:fake}")
    assert result.returncode != 0
    assert "Wrong Main reference type" in result.stdout


@pytest.mark.latex_export
@pytest.mark.parametrize("documents", [{"equations": True, "appendix": True}], indirect=True)
@pytest.mark.parametrize("content", [
    r"\mainequation{main:app:source}",
    r"\mainsection{main:app:source}",
    r"\mainappendix{main:eq:appendix-source}",
])
def test_legacy_destinations_preserve_object_type_separation(documents, content):
    result = _manual(documents, content)
    assert result.returncode != 0
    assert "Wrong Main reference type" in result.stdout


@pytest.mark.latex_export
def test_local_manual_equation_cannot_be_used_as_an_imported_main_equation(documents):
    result = _manual(documents, r"\begin{equation}z=z\label{manual:eq:local}\end{equation}")
    assert result.returncode == 0, result.stdout
    assert r"\newlabel{manual:eq:local}" in (documents[1] / "main.aux").read_text()
    result = _manual(documents, (
        r"\begin{equation}z=z\label{manual:eq:local}\end{equation}"
        r"\mainequation{manual:eq:local}"
    ))
    assert result.returncode != 0
    assert "Unresolved Main reference" in result.stdout


@pytest.mark.latex_export
@pytest.mark.parametrize("content", [
    r"\mainequation{main:sec:source}",
    r"\mainequation{main:eq:prose}",
    r"\mainsection{main:eq:source}",
    r"\mainsection{main:app:source}",
    r"\mainappendix{main:sec:source}",
    r"\mainappendix{main:tab:source}",
    r"\maintable{main:eq:source}",
    r"\maintable{main:app:source}",
    r"\mainequation{main:tab:source}",
])
def test_wrong_main_reference_type_is_rejected(documents, content):
    result = _manual(documents, content)
    assert result.returncode != 0
    assert "Wrong Main reference type" in result.stdout
