"""Pytest integration for M4 Objective 1 native Typst migration parity gates."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _find_typst_or_none() -> str | None:
    builder = _load_module("aod_build_typst", "scripts/build_typst.py")
    try:
        return builder.find_typst(None)
    except FileNotFoundError:
        return None


def test_typst_baseline_immutability_and_narrow_engineering_amendments():
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = json.loads((ROOT / "typst/manifest.json").read_text(encoding="utf-8"))
    res = vp.verify_baseline_immutability(ROOT, manifest)
    assert res["protected_baseline_files"] == 211
    assert res["tex_files_unchanged"] == 54
    assert res["bib_files_unchanged"] == 2
    assert res["image_files_unchanged"] == 49
    assert res["manual_data_files_unchanged"] == 116


def test_typst_complete_active_graph_equations_tables_prose_and_qualifiers():
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = json.loads((ROOT / "typst/manifest.json").read_text(encoding="utf-8"))
    res = vp.verify_source_and_content_parity(ROOT, manifest, check_generated_latex=False)
    assert res["active_main_tex_files"] == 21
    assert res["active_manual_tex_files"] == 27
    assert res["active_files_mapped"] == 48
    assert res["ordered_content_files_verified"] == 44
    edition = vp.native_edition(ROOT)
    # A forged count or registry hash must never change the selected edition.
    retained = vp.TRUSTED_TEMPLATE_SHA256["typst/main.typ"]
    driver = vp.TASK08_FILES["typst/main.typ"]
    assert vp._select_edition(retained, {"entry_count": 492}) == "retained"
    for name, units in (("task08", vp.TASK08_NATIVE), ("task12", vp.TASK12_NATIVE)):
        meta = {"entry_count": 479, "native_additions": units, "main_registry_sha256": "stale"}
        assert vp._select_edition(driver, meta) == name
        with pytest.raises(ValueError, match="Native additions"):
            vp._select_edition(retained, meta)
    for units in (None, [], vp.TASK12_NATIVE[::-1], [vp.TASK08_NATIVE[0], vp.TASK12_NATIVE[1]]):
        with pytest.raises(ValueError, match="Native unit order or digest mismatch"):
            vp._select_edition(driver, {"native_additions": units})
    with pytest.raises(ValueError, match="Trusted Typst template/driver changed"):
        vp._select_edition("0" * 64, manifest)
    if edition != "retained":
        additions = res["native_additions"]
        assert set(additions) == set(vp.TASK08_RESTORE) | {x["typst_target"] for x in vp.TASK08_NATIVE}
        assert additions["typst/sections/06_field.typ"]["units"] == (72 if edition in ("task12", "manual10", "twobook11", "task13", "task14", "task15") else 52)
        assert all(x["tokens"] > 0 and x["unsupported"] == 0 for x in additions.values())
    if edition in ("manual10", "twobook11", "task13", "task14", "task15"):
        assert sum(v["added"] for v in res["manual_derivations"].values()) == 35
        assert set(res["manual_derivations"]) == set(vp.TASK10_SLICES)
    assert res["ordered_tokens_verified"] >= 43000
    assert res["all_math_asts_verified"] >= 2900
    assert res["literal_code_tokens_verified"] >= 100
    assert res["unsupported_math_constructs"] == 0
    assert len(res["immutable_tables_verified_cell_by_cell"]) == 7
    assert res["labeled_equations_verified_structurally"] == {"main": 210, "manual": 20}
    assert res["flowcharts_verified"] == 4
    assert res["figure_image_bindings_verified"] == (70 if edition in ("task13", "task14", "task15") else 67)
    assert res["generated_latex_parity"] == {"performed": False}


@pytest.mark.latex_export
def test_latex_export_generated_source_and_freshness_parity():
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = json.loads((ROOT / "typst/manifest.json").read_text(encoding="utf-8"))
    res = vp.verify_source_and_content_parity(ROOT, manifest, check_generated_latex=True)
    gen = res["generated_latex_parity"]
    assert gen["performed"] is True
    assert gen["typ2tex_check_passed"] is True
    assert gen["active_main_tex_files"] == 21
    assert gen["active_manual_tex_files"] == 27


def test_build_typst_manual_digest_includes_nested_figure_subdirectories():
    bt = _load_module("aod_build_typst", "scripts/build_typst.py")
    _, rel_files = bt.compute_manual_sources_digest(ROOT)
    rel_set = set(rel_files)
    assert "manual/figures/higgs/higgs_yro_saddle_signature.png" in rel_set
    assert "manual/figures/lensing/05_swells_k_comparison_delta3.png" in rel_set
    manual_figs = [p for p in rel_files if p.startswith("manual/figures/")]
    assert len(manual_figs) == 31


def test_typst_evaluation_policy_pins_templates_and_constrains_content():
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = json.loads((ROOT / "typst/manifest.json").read_text(encoding="utf-8"))
    res = vp.verify_typst_evaluation_policy(ROOT, manifest)
    assert res["trusted_template_files_pinned"] == 6
    assert res["diagram_components_pinned"] == 4
    plates = 3 if vp.native_edition(ROOT) in ("task13", "task14", "task15") else 0
    assert res["vector_figure_components_pinned"] == 67 + plates
    active08 = vp.task08_edition(ROOT)
    assert res["manifest_typst_digests_enforced"] == (50 if active08 else 48)
    assert res["content_files_policy_checked"] == (117 if active08 else 115) + plates
    assert res["content_policy_violations"] == 0

    head = '#import "../preamble.typ": *\n'
    rejected = {
        "show_string": '#show "19": "91"\nText 19.\n',
        "show_in_code_block": '#{ show "a": "b"; [x] }\n',
        "white_text": "#text(fill: white)[no] physical.\n",
        "hide": "#hide[no] physical\n",
        "math_hide": "$ hide(x) + 1 $\n",
        "math_std_hide": "$ std.hide(x) + 1 $\n",
        "math_recolour": "$ text(fill: white, -) x $\n",
        "let_binding": "#let x = 3\n",
        "set_page_fill": "#set page(fill: red)\n",
        "set_text_fill": "#set text(fill: white)\n",
        "negative_space": "#v(-2em) text\n",
        "tiny_text": "#text(size: 1pt)[no] text\n",
        "place_overlay": "#place(top)[x]\n",
        "rect_overlay": "#block(width: 100%)[#rect(fill: white)]\n",
        "raw_box_in_content": '#box(stroke: 0.5pt + black, inset: 4pt)[$ x $]\n',
        "foreign_import": '#import "evil.typ": *\n',
        "context": "#context [x]\n",
        "eval": '#eval("1+1")\n',
        "hide_in_nested_math": "$ #aod-boxed($ x #hide[y] $) $\n",
        "argument_spread": "#block(..(clip: true, height: 0pt))[No]\n",
        "paren_callee": "#(hide)[No]\n",
        "zero_pad": "#pad(left: 0em)[x]\n",
        "flowchart_out_of_bounds": (
            '#aod-flowchart(width: 10.0cm, height: 5.0cm, '
            '((id: "a", x: 5.0cm, y: 12.0cm, w: 2.0cm, h: 1.0cm, body: [A]),), ())\n'
        ),
    }
    for name, body in rejected.items():
        violations, _ = vp._content_policy_violations("typst/sections/x.typ", head + body, set())
        assert violations, name
    accepted = {
        "figure_image": '#figure(image("/figures/a.png", width: 80%), caption: [A])\n',
        "prose_math_ref": 'Some *strong* text with $a_(b)^2 = sum_(i) x_i$ and #eqref("eq:x").\n',
        "boxed_display_math": '#aod-boxed($ display(K_(tau)^(star) = 1) $)\n',
        "in_bounds_flowchart": (
            '#aod-flowchart(width: 10.0cm, height: 5.0cm, '
            '((id: "a", x: 5.0cm, y: 1.0cm, w: 3.0cm, h: 1.0cm, body: [A]), '
            '(id: "b", x: 5.0cm, y: 3.5cm, w: 3.0cm, h: 1.0cm, body: [B])), '
            '((from: "a", to: "b"),))\n'
        ),
    }
    for name, body in accepted.items():
        violations, _ = vp._content_policy_violations("typst/sections/x.typ", head + body, set())
        assert violations == [], (name, violations)


def test_typst_rendered_gate_helpers():
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    vocab = {"retention", "line", "break", "phase", "type", "phasetype"}
    assert vp._dehyphenate_with_vocab("reten-\ntion", vocab) == "retention"
    assert vp._dehyphenate_with_vocab("line-\nbreak", vocab) == "line break"
    assert vp._dehyphenate_with_vocab("phase-\ntype", vocab) == "phasetype"
    runs = vp._vocab_runs(["line", "break", "x", "phase", "type", "retention", "line"], vocab)
    assert runs == [["line", "break"], ["phase", "type", "retention", "line"]]
    assert vp._run_ngrams(runs) == ["phase type retention line"]
    assert vp._rendered_body("Contents\nReferences\nbody text\nReferences\n[1] x") == "Contents\nReferences\nbody text"
    # Ligatures decompose on both sides; Typst math-alphanumeric words are counted as math tokens.
    assert vp._norm_rendered_text_tokens("Adm\ufb01b coe\ufb00icient", is_typst=False) == "Admfib coefficient"
    assert vp._norm_rendered_text_tokens("map, com\u00ad\n4\n\x0cparison, figure", is_typst=True) == "map , comparison , figure"
    # An interior number in Table 4 is a body token, even on its own line.
    for middle, missing in (("0\n", 0), ("", 1)):
        sample = "Ranks 2, 1,\n" + middle + "End\n51\n\f"
        tokens = vp._norm_rendered_text_tokens(sample, is_typst=True)
        assert "51" not in tokens
        result = vp._check_rendered_prose_clauses(
            [("table", "Ranks 2 , 1 , 0")], " " + tokens + " ", "fixture", None
        )
        assert result["unverified"] == missing
    counts = vp._typst_math_word_counts("supp\U0001d463\u0302 \u2286 \U0001d43b and support Admfib")
    assert counts == {"suppv": 1, "H": 1}


def test_typst_source_negative_controls_reject_mutations(tmp_path):
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    mat = _load_module("aod_materialize_latex_baseline", "scripts/materialize_latex_baseline.py")
    manifest = json.loads((ROOT / "typst/manifest.json").read_text(encoding="utf-8"))

    b_root = tmp_path / "baseline_98ddfa0"
    mat.materialize_baseline(ROOT, b_root)

    def make_tree(dest: Path) -> Path:
        for d in ("typst", "scripts"):
            shutil.copytree(ROOT / d, dest / d, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(ROOT / "refs.bib", dest / "refs.bib")
        (dest / "manual").mkdir()
        shutil.copy2(ROOT / "manual" / "refs.bib", dest / "manual" / "refs.bib")
        shutil.copytree(ROOT / "figures_jpg", dest / "figures_jpg")
        shutil.copytree(ROOT / "manual" / "figures", dest / "manual" / "figures")
        shutil.copytree(ROOT / "manual" / "data", dest / "manual" / "data")
        return dest

    def check_src(tree: Path):
        return vp.verify_source_and_content_parity(
            tree, manifest, baseline_root=b_root, check_generated_latex=False
        )

    base = make_tree(tmp_path / "base")

    # 1a. Changed exact table value (live CSV bound by sparc_summary_table.typ)
    t1 = tmp_path / "c1a"
    shutil.copytree(base, t1)
    p = t1 / "manual/data/boundary_sadar/sparc_five_galaxy_summary_live.csv"
    p.write_text(p.read_text(encoding="utf-8").replace("10893.83", "10893.84", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="Table cell parity mismatch"):
        check_src(t1)

    # 1b. Changed labeled-equation exponent
    t2 = tmp_path / "c1b"
    shutil.copytree(base, t2)
    p = t2 / "typst/sections/03_afc_basis.typ"
    p.write_text(p.read_text(encoding="utf-8").replace("iota^2", "iota^3", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="Equation structure mismatch"):
        check_src(t2)

    # 2. Removed scientific qualification ('never')
    t3 = tmp_path / "c2"
    shutil.copytree(base, t3)
    p = t3 / "typst/sections/04_cut_running_fractal_tesseract.typ"
    p.write_text(p.read_text(encoding="utf-8").replace("never", "", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch"):
        check_src(t3)

    # 3. Omitted active table
    t4 = tmp_path / "c3"
    shutil.copytree(base, t4)
    p = t4 / "typst/manual/sections/06_field_dynamics_applications.typ"
    p.write_text(
        p.read_text(encoding="utf-8").replace('#include "../tables/sparc_summary_table.typ"', "", 1),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="not included"):
        check_src(t4)

    # 6. Review counterexample #1: removed short negation ('no' -> 'a')
    t6 = tmp_path / "c6"
    shutil.copytree(base, t6)
    p = t6 / "typst/manual/sections/02_mapping_error.typ"
    p.write_text(
        p.read_text(encoding="utf-8").replace(
            "because these examples supply no physical\ndiscrepancy model",
            "because these examples supply a physical\ndiscrepancy model",
            1,
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch"):
        check_src(t6)

    # 7. Review counterexample #2: changed inline integer (f(x)=2x -> f(x)=3x)
    t7 = tmp_path / "c7"
    shutil.copytree(base, t7)
    p = t7 / "typst/manual/sections/02_mapping_error.typ"
    p.write_text(
        p.read_text(encoding="utf-8").replace("$f(x) = 2 x$", "$f(x) = 3 x$", 1),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch"):
        check_src(t7)

    # 8. Review counterexample #3: changed equation grouping (1/(1-a^2) -> 1/(1-a)^2)
    t8 = tmp_path / "c8"
    shutil.copytree(base, t8)
    p = t8 / "typst/manual/sections/02_mapping_error.typ"
    p.write_text(
        p.read_text(encoding="utf-8").replace(
            "bb(E)[U] = frac(1, 1 - a^2)",
            "bb(E)[U] = frac(1, (1 - a)^2)",
            1,
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Equation structure mismatch"):
        check_src(t8)

    # C1.1 & C1.2 regressions: corrupt a literal and swallow a semicolon.
    t_cli = tmp_path / "c_cli"
    shutil.copytree(base, t_cli)
    p = t_cli / "typst/manual/sections/00_awareness_fixtures.typ"
    literal = "awareness_cases.jsonl" if vp.native_edition(ROOT) in ("task13", "task14", "task15") else "--sector"
    assert literal in p.read_text(encoding="utf-8")
    p.write_text(p.read_text(encoding="utf-8").replace(literal, "–" + literal[1:], 1), encoding="utf-8")
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch"):
        check_src(t_cli)

    t_semi = tmp_path / "c_semi"
    shutil.copytree(base, t_semi)
    p = t_semi / "typst/sections/03_afc_basis.typ"
    p.write_text(
        p.read_text(encoding="utf-8").replace(
            '#secref("sec:closure-phase-wave")\\;',
            '#secref("sec:closure-phase-wave");',
            1,
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch|Unescaped semicolon"):
        check_src(t_semi)

    # R02 R4: two figure bindings swapped (captions unchanged) -> ordered image bindings.
    t_img = tmp_path / "c_img"
    shutil.copytree(base, t_img)
    p = t_img / "typst/manual/sections/01_rest_energy_prediction.typ"
    a_img = "../../lib/figures/manual/higgs_yro_saddle_signature.typ"
    b_img = "../../lib/figures/manual/higgs_tritrioseptyro_trace_flow.typ"
    txt = p.read_text(encoding="utf-8")
    p.write_text(txt.replace(a_img, "@@A@@").replace(b_img, a_img).replace("@@A@@", b_img), encoding="utf-8")
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch"):
        check_src(t_img)

    # R02 R3: show rule inside an immutable table -> evaluation policy (digest re-pinned).
    t_r3 = tmp_path / "c_r3"
    shutil.copytree(base, t_r3)
    rel = "typst/manual/tables/swells_k0_target_tallies_table.typ"
    p = t_r3 / rel
    p.write_text(
        p.read_text(encoding="utf-8").replace(
            '#import "../preamble.typ": *\n', '#import "../preamble.typ": *\n#show "19": "91"\n', 1
        ),
        encoding="utf-8",
    )
    m2 = json.loads(json.dumps(manifest))
    for e in m2["active_source_map"]:
        if e["typst_target"] == rel:
            e["typst_sha256"] = vp.sha256_file(p)
    with pytest.raises(ValueError, match="forbidden `show`"):
        vp.verify_typst_evaluation_policy(t_r3, m2)
    with pytest.raises(ValueError, match="Typst unit digest differs"):
        vp.verify_typst_evaluation_policy(t_r3, manifest)

    # R03 conversion fidelity: emptyset->diameter, matrix augment, bar->overline, bold italic, flowchart edge/math.
    t_sym = tmp_path / "c_sym"
    shutil.copytree(base, t_sym)
    p = t_sym / "typst/sections/08_awareness_learning_mindfulness.typ"
    p.write_text(p.read_text(encoding="utf-8").replace("emptyset", "diameter", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="diameter"):
        check_src(t_sym)

    t_mat = tmp_path / "c_mat"
    shutil.copytree(base, t_mat)
    p = t_mat / "typst/manual/appendices/A_simulation_fixtures_and_tau_prediction_context.typ"
    p.write_text(
        p.read_text(encoding="utf-8").replace("augment: #1, ", "", 1), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch"):
        check_src(t_mat)

    t_bar = tmp_path / "c_bar"
    shutil.copytree(base, t_bar)
    p = t_bar / "typst/sections/06_field.typ"
    p.write_text(p.read_text(encoding="utf-8").replace("macron(e)", "overline(e)", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch|Equation structure mismatch"):
        check_src(t_bar)

    t_bf = tmp_path / "c_bf"
    shutil.copytree(base, t_bf)
    p = t_bf / "typst/sections/03_afc_basis.typ"
    p.write_text(p.read_text(encoding="utf-8").replace("bold(upright(a))", "bold(a)", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="Ordered content/math parity mismatch|Equation structure mismatch"):
        check_src(t_bf)

    t_fc = tmp_path / "c_fc"
    shutil.copytree(base, t_fc)
    p = t_fc / "typst/lib/diagrams/hydrogen_shell_setup.typ"
    p.write_text(
        p.read_text(encoding="utf-8").replace('(from: "scope", to: "shells")', '(from: "shells", to: "scope")', 1),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="FLOWCHART"):
        check_src(t_fc)


def test_typst_evaluated_build_pdfs_and_compiler_negative_controls(tmp_path):
    typst_bin = _find_typst_or_none()
    if typst_bin is None or shutil.which("pdftotext") is None:
        pytest.skip("typst and pdftotext are required for evaluated Typst build/PDF parity controls")
    pytest.importorskip("pypdf")

    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    outdir = tmp_path / "typst_eval"
    res = vp.verify_evaluated_and_rendered(ROOT, typst_bin, outdir, check_generated_latex=False)
    active08 = vp.task08_edition(ROOT)
    edition = vp.native_edition(ROOT)
    assert res["main_labels_verified"] == {"retained": 479, "task08": 491, "task12": 492, "manual10": 492, "twobook11": 492, "task13": 492, "task14": 492, "task15": 492}[edition]
    if active08:
        registry = json.loads((ROOT / "typst/lib/main_registry.json").read_text(encoding="utf-8"))
        labels = registry["entries"]
        assert registry["main_input_count"] == (50 if edition in ("task13", "task14", "task15") else 48)
        assert ("subsec:ao-flux-folding" in labels) == (edition in ("task12", "manual10", "twobook11", "task13", "task14", "task15"))
        if edition in ("task12", "manual10", "twobook11", "task13", "task14", "task15"):
            tag = labels["subsec:ao-flux-folding"]
            assert (tag["kind"], tag["number"], tag["display"]) == ("subsection", "8.5", "8.5")
        stream = vp._pdftotext(outdir / "main.pdf", raw=True)
        spans = vp._score_regions(stream, labels)
        assert vp._guard_scores(spans) == res["delivered_peer_pdf_verification"]["local_winding_glyphs"]
        for unit in ("B.7", "K.1"):
            for glyph in "♯♭×":
                # Move a mark outside its local region without changing the book total.
                damaged = dict(spans)
                damaged[unit] = damaged[unit].replace(glyph, "", 1)
                damaged["outside"] = glyph
                with pytest.raises(ValueError, match=f"Local winding glyph mismatch in {unit}"):
                    vp._guard_scores(damaged)
        with pytest.raises(ValueError, match="Retired Main name"):
            vp._guard_main_name("Prefix Eye of *Sauron* suffix")
        with pytest.raises(ValueError, match="Competing signature"):
            vp._matrix_signatures(ROOT, '    [Probe], [$S_k^(+) = 0$], [false], [test],')

    if active08:
        checks = res["delivered_peer_pdf_verification"]["ordered"]
        extra = vp.TASK10_NEW_USES if edition in ("manual10", "twobook11", "task13", "task14", "task15") else 0
        wraps = vp.TASK10_WRAPS if edition in ("manual10", "twobook11", "task13", "task14", "task15") else 7
        if edition in ("manual10", "twobook11", "task13", "task14", "task15"):
            assert extra == 35 and wraps == 11
            assert {"lost_new_use", "repeated_new_use", "wrong_new_identity"} <= checks["rejections"].keys()
            assert res["delivered_peer_pdf_verification"]["manual_derivations"]["attacks"] == 72
        if edition in ("task13", "task14", "task15"):
            assert (checks["inherited"], checks["added"]) == (292, 3)
            wraps = vp.TASK13_WRAPS
            assert (checks["uses"], checks["fragments"], checks["wrapped"]) == (295, 295 + wraps, wraps)
            assert res["delivered_peer_pdf_verification"]["task13"] == {
                "sha256": vp.TASK13_WORKED, "preparations": 6, "retired_commands": 0}
            assert all(f"{kind}_task13_{n}" in checks["rejections"]
                       for kind in ("lost", "wrong") for n in (3, 4, 237))
        else:
            assert checks["inherited"] == 257 and checks["added"] == extra
            assert (checks["uses"], checks["fragments"], checks["wrapped"]) == (257 + extra, 257 + extra + wraps, wraps)
        assert {"duplicate_raw_id", "duplicate_destination", "swapped_pages", "wrong_alias",
                "stale_peer_hash", "wrong_source_order", "range", "noncanonical",
                "duplicate_fragment", "typed_label"} <= checks["rejections"].keys()
        for name in ("missing_wrap_", "misdirected_wrap_"):
            assert sum(key.startswith(name) for key in checks["rejections"]) == wraps
    assert res["manual_labels_verified"] == 302
    assert res["equation_numbering"]["main"]["numbered_block_equations"] == 199
    assert res["equation_numbering"]["main"]["unlabeled_numbered_equations"] == 0
    assert res["equation_numbering"]["manual"]["numbered_block_equations"] == 19
    assert res["equation_numbering"]["manual"]["unlabeled_numbered_equations"] == 0
    expected_uses = 257 + (vp.TASK10_NEW_USES if edition in ("manual10", "twobook11", "task13", "task14", "task15") else 0)
    if edition in ("task13", "task14", "task15"):
        expected_uses += 3
    assert res["manual_mainrefs_verified"] == expected_uses
    assert res["main_bib_entries"] == 10
    assert res["manual_bib_entries"] == 43
    if edition in ("task13", "task14", "task15"):
        assert res["cli_commands_verified_verbatim"] == 0
    else:
        assert res["cli_commands_verified_verbatim"] >= 9
    assert res["pdf_stats"]["main"]["internal_links"] >= 500
    assert res["pdf_stats"]["manual"]["peer_pdf_links"] >= 242

    delivery = res["delivered_peer_pdf_verification"]
    assert delivery["delivered_peer_pdf"] == "main.pdf"
    assert delivery["peer_pdf_sha256_verified"] is True
    assert delivery["stale_peer_pdf_links"] == 0
    assert delivery["all_target_page_anchors_verified"] == expected_uses
    assert delivery["witness_main_eq33"]["pdf_destination"].startswith("main.pdf#page=")

    paint = res["rendered_text_paint"]
    for surf in ("main", "manual"):
        assert paint[surf]["non_black_or_invisible"] == 0
        assert paint[surf]["min_font_size"] >= (4.0 if surf == "main" else 3.5)
        assert paint[surf]["alpha_and_clip_checked"] is True
        clauses = res["baseline_pdf_comparison"]["rendered_prose_clauses_typst_only"][surf]
        assert clauses["unverified"] == 0

    neg = vp.run_negative_controls(ROOT, typst_bin, check_generated_latex=False)
    baseline_only = {"11b_R1c_rendered_insertion", "12b_R2b_rendered_glyph_parity", "16b_R6_rendered_clause"}
    latex_only = {
        "23a_R2_generated_boundary_glued",
        "23b_R3_generated_bookmark_stripped",
        "25_R6_unsupported_syntax_line_number",
    }
    for name, item in neg.items():
        if name in baseline_only:
            assert item["rejected"] is None and "baseline" in item["skipped"], name
        elif name in latex_only:
            assert item["rejected"] is None and "canonical_only" in item["skipped"], name
        else:
            assert item["rejected"] is True, name
    ported = {"26d_local_B7_score", "26d_local_K1_score", "26f_competing_signature",
              "26g_retired_inline_name"} if active08 else set()
    assert {
        "1a_changed_table_value",
        "1b_changed_equation_exponent",
        "2_removed_qualification",
        "3_omitted_active_table",
        "4_wrong_reference_target_type",
        "5_stale_main_registry",
        "6_removed_short_negation",
        "7_changed_inline_integer",
        "8_changed_equation_grouping",
        "9_show_rule_rendered_mutation",
        "10_wrong_peer_pdf_filename",
        "11a_R1c_template_pin",
        "12a_R2b_template_pin",
        "13_R3_table_show_rule_policy",
        "14_R4_figure_image_swap",
        "15a_R5_white_text_policy",
        "15b_R5_white_text_paint_scan",
        "16a_R6_content_show_policy",
        "17_spurious_boxed_eq_number",
        "18_symbol_emptyset_to_diameter",
        "19_matrix_augment_removed",
        "20a_flowchart_edge_reversed",
        "20b_flowchart_math_mutated",
        "20c_flowchart_out_of_bounds_overlay",
        "21a_spread_hidden_block_policy",
        "21b_transparent_luma_paint_scan",
        "22a_R1_ledger_historical_old_hash",
        "22b_R1_ledger_duplicate_entry",
        "22c_R1_ledger_substituted_origin",
        "22d_R1_undeclared_contract_transition",
        "24_R5_missing_gotor_peer_destination",
        "24a_S1b_vector_figure_show_rule",
        "24b_S1b_vector_figure_unauthorized_csv",
        "24c_S1b_vector_figure_dynamic_csv",
        "24d_S1b_vector_figure_nonwildcard_import",
        "24e_S1b_vector_figure_alias_csv_and_read",
        "24f_S1b_vector_figure_bracket_import_and_set",
        "24g_S1b_pdf_raster_xobject_injection",
        "24h_S1b_pdf_inline_raster_image_injection",
        "24i_S1b_pdf_malformed_content_stream",
        "24j_S1b_figure9_superscript_attachment",
    } | ported | baseline_only | latex_only == set(neg)


def test_typst_parity_cli_normal_and_optimized_agree(tmp_path):
    typst_bin = _find_typst_or_none()
    if typst_bin is None or shutil.which("pdftotext") is None:
        pytest.skip("typst and pdftotext are required for CLI normal/-O parity check")
    pytest.importorskip("pypdf")

    out_norm = tmp_path / "norm"
    out_opt = tmp_path / "opt"
    for py_flags, outdir in (([], out_norm), (["-O"], out_opt)):
        cmd = [
            sys.executable, *py_flags, str(ROOT / "scripts/verify_typst_parity.py"),
            "--outdir", str(outdir), "--typst-bin", typst_bin,
            "--canonical-only", "--skip-negative-controls",
        ]
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stderr
    assert (out_norm / "parity_report.json").read_bytes() == (out_opt / "parity_report.json").read_bytes()
    report = json.loads((out_norm / "parity_report.json").read_text(encoding="utf-8"))
    assert report["schema"] == "aod.typst.parity-report.v2"
    assert report["verdict"] == "PARTIAL_NON_ACCEPTANCE_CANONICAL_ONLY"
    assert report["typ2tex_compatibility_status"] == "UNVERIFIED"
    assert report["canonical_source_promotion"] == "PARTIAL_NOT_ACCEPTED"
    assert report["coverage"]["generated_latex"]["source_tree_verified"] is False
    assert report["coverage"]["generated_latex"]["source_freshness_check_passed"] is False
    assert report["coverage"]["generated_latex"]["pdfs_supplied_and_verified"] is False
    assert report["coverage"]["provenance_and_controls"]["phase1_transition_verified"] is True


@pytest.mark.latex_export
def test_latex_export_parity_cli_normal_and_optimized_agree(tmp_path):
    typst_bin = _find_typst_or_none()
    if typst_bin is None or shutil.which("pdftotext") is None:
        pytest.skip("typst and pdftotext are required for CLI normal/-O parity check")
    pytest.importorskip("pypdf")

    out_norm = tmp_path / "norm"
    out_opt = tmp_path / "opt"
    for py_flags, outdir in (([], out_norm), (["-O"], out_opt)):
        cmd = [
            sys.executable, *py_flags, str(ROOT / "scripts/verify_typst_parity.py"),
            "--outdir", str(outdir), "--typst-bin", typst_bin, "--skip-negative-controls",
        ]
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stderr
    assert (out_norm / "parity_report.json").read_bytes() == (out_opt / "parity_report.json").read_bytes()
    report = json.loads((out_norm / "parity_report.json").read_text(encoding="utf-8"))
    assert report["schema"] == "aod.typst.parity-report.v2"
    assert report["verdict"] == "PARTIAL_NON_ACCEPTANCE_MISSING_BASELINE_PDFS"
    assert report["typ2tex_compatibility_status"] == "PARTIAL_SOURCE_ONLY_GENERATED_PDFS_NOT_VERIFIED"
    assert report["canonical_source_promotion"] == "PARTIAL_NOT_ACCEPTED"
    assert report["coverage"]["generated_latex"]["source_tree_verified"] is True
    assert report["coverage"]["generated_latex"]["source_freshness_check_passed"] is True
    assert report["coverage"]["generated_latex"]["pdfs_supplied_and_verified"] is False
    assert report["coverage"]["provenance_and_controls"]["phase1_transition_verified"] is True
    assert "baseline_pdfs" in report["coverage"]["missing_acceptance_requirements"]
    assert "generated_latex_pdfs" in report["coverage"]["missing_acceptance_requirements"]


def test_phase2_baseline_snapshot_verify_and_materialize(tmp_path):
    mat = _load_module("aod_materialize_latex_baseline", "scripts/materialize_latex_baseline.py")
    manifest = mat.load_and_verify_baseline(ROOT)
    assert manifest["historical_scientific_baseline_commit"] == "98ddfa0ebb38293adfa99c8c11da5a15cdd9eea3"
    assert len(manifest["entries"]) == 211
    out = tmp_path / "mat_baseline"
    summary = mat.materialize_baseline(ROOT, out)
    assert summary["materialized_files"] == 211
    for entry in manifest["entries"]:
        p = out / entry["original_path"]
        assert p.is_file()
        assert mat.sha256_file(p) == entry["sha256"]


@pytest.mark.latex_export
def test_phase2_export_typst_figures_vector_pdf_determinism_and_png(tmp_path):
    typst_bin = _find_typst_or_none()
    if typst_bin is None:
        pytest.skip("typst is required for native diagram export tests")
    pytest.importorskip("pypdf")

    exp = _load_module("aod_export_typst_figures", "scripts/export_typst_figures.py")
    out1 = tmp_path / "pdf1"
    out2 = tmp_path / "pdf2"
    rt1: dict = {}
    rt2: dict = {}
    m1 = exp.export_figures(ROOT, out1, fmt="pdf", typst_bin=typst_bin, runtime_out=rt1)
    m2 = exp.export_figures(ROOT, out2, fmt="pdf", typst_bin=typst_bin, runtime_out=rt2)
    assert len(m1["figures"]) == 56
    assert m1 == m2
    assert "typst_version" not in m1
    assert "removed_outputs" not in m1
    assert m1["background"] == "white"
    assert isinstance(m1["font_families"], dict)
    assert rt1["typst_version"] and rt1["pypdf_version"]
    assert len(rt1["figures"]) == 56
    for d, rtd in zip(m1["figures"], rt1["figures"]):
        assert d["page_count"] == 1
        assert d["raster_image_xobjects"] == 0
        assert d["has_extractable_text"] is True
        assert "extracted_text_chars" not in d
        assert rtd["extracted_text_chars"] > 0
        assert isinstance(rtd["resolved_fonts"], list) and len(rtd["resolved_fonts"]) > 0
        p1 = out1 / d["output_filename"]
        p2 = out2 / d["output_filename"]
        assert p1.read_bytes() == p2.read_bytes()

    # Main vector figure export determinism (17 Main vector figures)
    out_m1 = tmp_path / "main_pdf1"
    out_m2 = tmp_path / "main_pdf2"
    mm1 = exp.export_figures(ROOT, out_m1, surface="main", fmt="pdf", typst_bin=typst_bin)
    mm2 = exp.export_figures(ROOT, out_m2, surface="main", fmt="pdf", typst_bin=typst_bin)
    assert len(mm1["figures"]) == 17
    assert mm1 == mm2
    for d in mm1["figures"]:
        assert d["page_count"] == 1 and d["raster_image_xobjects"] == 0
        assert (out_m1 / d["output_filename"]).read_bytes() == (out_m2 / d["output_filename"]).read_bytes()

    # Optional raster PNG export path (300 ppi) on Main (17 figures)
    out_png = tmp_path / "png300"
    m_png = exp.export_figures(ROOT, out_png, surface="main", fmt="png", ppi=300, typst_bin=typst_bin)
    assert len(m_png["figures"]) == 17
    for d in m_png["figures"]:
        assert d["output_filename"].endswith(".png")
        assert (out_png / d["output_filename"]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


@pytest.mark.latex_export
def test_phase2_typ2tex_clean_room_determinism_propagation_and_fail_closed(tmp_path):
    typst_bin = _find_typst_or_none()
    if typst_bin is None:
        pytest.skip("typst is required for typ2tex clean-room and propagation tests")
    pytest.importorskip("pypdf")

    t2t = _load_module("aod_typ2tex", "scripts/typ2tex.py")

    # 1. Clean-room sandbox with ZERO .tex files anywhere (proves C2: never reads archived/historical TeX)
    sb = tmp_path / "clean_room"
    sb.mkdir()
    shutil.copytree(ROOT / "typst", sb / "typst")
    shutil.copytree(ROOT / "figures_jpg", sb / "figures_jpg")
    shutil.copy2(ROOT / "wavelet_shedding_simulation.csv", sb / "wavelet_shedding_simulation.csv")
    (sb / "manual").mkdir()
    shutil.copytree(ROOT / "manual/figures", sb / "manual/figures")
    shutil.copytree(ROOT / "manual/data", sb / "manual/data", ignore=shutil.ignore_patterns("*.tex"))
    shutil.copy2(ROOT / "refs.bib", sb / "refs.bib")
    shutil.copy2(ROOT / "manual/refs.bib", sb / "manual/refs.bib")
    (sb / "scripts").mkdir()
    shutil.copy2(ROOT / "scripts/typ2tex.py", sb / "scripts/typ2tex.py")
    shutil.copy2(ROOT / "scripts/export_typst_figures.py", sb / "scripts/export_typst_figures.py")
    assert list(sb.rglob("*.tex")) == []

    gen_dir = sb / "latex"
    rt_init: dict = {}
    t2t.generate_latex_tree(sb, gen_dir, check_only=False, typst_bin=typst_bin, runtime_out=rt_init)
    # Clean-room generated tree must match committed latex/ byte-for-byte
    t2t._verify_trees_match(gen_dir, ROOT / "latex")
    manifest_text = (gen_dir / "GENERATION_MANIFEST.json").read_text(encoding="utf-8")
    assert "removed_outputs" not in json.loads(manifest_text)

    # 2. Determinism and --check pass (read-only)
    t2t.generate_latex_tree(sb, gen_dir, check_only=True, typst_bin=typst_bin)

    # 3. Stale output removal & drift detection via --check (reported in runtime_out, NOT manifest)
    stale = gen_dir / "sections/99_stale_artifact.tex"
    stale.write_text("% stale\n", encoding="utf-8")
    with pytest.raises(ValueError):
        t2t.generate_latex_tree(sb, gen_dir, check_only=True, typst_bin=typst_bin)
    assert stale.exists()  # --check must remain strictly read-only
    rt_clean: dict = {}
    t2t.generate_latex_tree(sb, gen_dir, check_only=False, typst_bin=typst_bin, runtime_out=rt_clean)
    assert not stale.exists()
    assert "sections/99_stale_artifact.tex" in rt_clean["removed_outputs"]
    assert (gen_dir / "GENERATION_MANIFEST.json").read_text(encoding="utf-8") == manifest_text

    # 4. Prose, equation exponent, and table value edits propagate directly into generated latex/
    p_abs = sb / "typst/sections/01_abstract.typ"
    p_abs.write_text(p_abs.read_text(encoding="utf-8") + "\nPHASE2PROSEPROBETOKEN\n", encoding="utf-8")
    p_eq = sb / "typst/sections/03_afc_basis.typ"
    p_eq.write_text(p_eq.read_text(encoding="utf-8").replace("iota^2", "iota^9", 1), encoding="utf-8")
    p_tbl = sb / "manual/data/boundary_sadar/sparc_five_galaxy_summary_live.csv"
    p_tbl.write_text(p_tbl.read_text(encoding="utf-8").replace("10893.83", "99999.99", 1), encoding="utf-8")
    t2t.generate_latex_tree(sb, gen_dir, check_only=False, typst_bin=typst_bin)
    assert "PHASE2PROSEPROBETOKEN" in (gen_dir / "sections/01_abstract.tex").read_text(encoding="utf-8")
    assert r"\iota^9" in (gen_dir / "sections/03_afc_basis.tex").read_text(encoding="utf-8")
    assert "99999.99" in (gen_dir / "manual/data/derived/sparc_summary_table.tex").read_text(encoding="utf-8")

    # 5. Unsupported construct fails closed with exact real source file:line location (not :1)
    orig_eq = p_eq.read_text(encoding="utf-8")
    expected_line = orig_eq.count("\n") + 2
    assert expected_line > 150
    p_eq.write_text(orig_eq + "\n#unsupported-magic-widget(1)\n", encoding="utf-8")
    with pytest.raises(ValueError, match=rf"typst/sections/03_afc_basis\.typ:{expected_line}\b"):
        t2t.generate_latex_tree(sb, gen_dir, check_only=False, typst_bin=typst_bin)


def test_phase2_r1_transition_provenance_git_and_nongit_controls(tmp_path):
    """R1 finite acceptance: dual-relation Gate A passes in Git & non-Git and rejects provenance tampering."""
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    manifest = json.loads((ROOT / "typst/manifest.json").read_text(encoding="utf-8"))

    # 1. Git-backed repo passes both relations
    res_git = vp.verify_baseline_immutability(ROOT, manifest)
    assert res_git["historical_baseline_preservation_verified"] is True
    assert res_git["phase1_transition_verified"] is True
    assert res_git["phase1_accepted_commit"] == vp.PHASE1_ACCEPTED_COMMIT

    # 2. Non-Git copy (no .git directory, zero symlinks) verifies the exact same transition independently
    def make_nongit(dest: Path) -> Path:
        shutil.copytree(
            ROOT,
            dest,
            ignore=shutil.ignore_patterns(".git", "dist_typst", "_build", "__pycache__", "latex"),
        )
        assert not (dest / ".git").exists()
        return dest

    ng_clean = make_nongit(tmp_path / "nongit_clean")
    res_ng = vp.verify_baseline_immutability(ng_clean, manifest)
    assert res_ng["historical_baseline_preservation_verified"] is True
    assert res_ng["phase1_transition_verified"] is True
    assert res_ng["git_baseline_cross_checked"] is False
    assert res_ng["git_phase1_cross_checked"] is False

    # 3. Actual historical 98ddfa0 old_sha256 rejected for both engineering frozen amendments (Git & non-Git)
    historical_bad = {
        "scripts/build_release_bundle.py": "571fd0aa967e6835005ae5681ffd01e1aadd3fb5edcb30abe243c4775822fe7b",
        "tests/test_ci_release_builder.py": "aaf254dbf18602a8d3252906c99fde38b8cdc658a5c79900d24a87216d2d2588",
    }
    git_has_hist = (
        (ROOT / ".git").exists()
        and subprocess.run(
            ["git", "rev-parse", "--verify", f"{vp.SCIENTIFIC_BASELINE_COMMIT}^{{commit}}"],
            cwd=ROOT, capture_output=True, text=True,
        ).returncode == 0
    )
    if git_has_hist:
        for target_path, hist_sha in historical_bad.items():
            raw_hist = subprocess.run(
                ["git", "show", f"{vp.SCIENTIFIC_BASELINE_COMMIT}:{target_path}"],
                cwd=ROOT, capture_output=True, check=True,
            ).stdout
            assert hashlib.sha256(raw_hist).hexdigest() == hist_sha
    for idx, (target_path, hist_sha) in enumerate(historical_bad.items()):
        sb = make_nongit(tmp_path / f"hist_old_nongit_{idx}")
        lp = sb / "typst/representation_change_ledger.json"
        ldata = json.loads(lp.read_text(encoding="utf-8"))
        for rec in ldata["frozen_sha256_amendments"]:
            if rec["path"] == target_path:
                rec["old_sha256"] = hist_sha
        lp.write_text(json.dumps(ldata, indent=2) + "\n", encoding="utf-8")
        with pytest.raises(ValueError, match="disagrees with accepted Phase 1"):
            vp.verify_baseline_immutability(sb, manifest)
    if git_has_hist:
        for idx, (target_path, hist_sha) in enumerate(historical_bad.items()):
            sb_git = tmp_path / f"hist_old_git_{idx}"
            subprocess.run(
                ["git", "clone", "--local", "--shared", "--quiet", str(ROOT), str(sb_git)],
                check=True,
            )
            lp = sb_git / "typst/representation_change_ledger.json"
            ldata = json.loads(lp.read_text(encoding="utf-8"))
            for rec in ldata["frozen_sha256_amendments"]:
                if rec["path"] == target_path:
                    rec["old_sha256"] = hist_sha
            lp.write_text(json.dumps(ldata, indent=2) + "\n", encoding="utf-8")
            with pytest.raises(ValueError, match="disagrees with accepted Phase 1"):
                vp.verify_baseline_immutability(sb_git, manifest)

    # 4. Substituted origin commit rejected
    sb_orig = make_nongit(tmp_path / "sub_origin")
    lp = sb_orig / "typst/representation_change_ledger.json"
    ldata = json.loads(lp.read_text(encoding="utf-8"))
    ldata["phase1_accepted_commit"] = vp.SCIENTIFIC_BASELINE_COMMIT
    lp.write_text(json.dumps(ldata, indent=2) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="phase1_accepted_commit mismatch"):
        vp.verify_baseline_immutability(sb_orig, manifest)

    # 5. Duplicate ledger entry rejected
    sb_dup = make_nongit(tmp_path / "dup_entry")
    lp = sb_dup / "typst/representation_change_ledger.json"
    ldata = json.loads(lp.read_text(encoding="utf-8"))
    ldata["contract_amendments"].append(dict(ldata["contract_amendments"][0]))
    lp.write_text(json.dumps(ldata, indent=2) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate entry in representation ledger"):
        vp.verify_baseline_immutability(sb_dup, manifest)

    # 6. Undeclared contract transition rejected
    sb_undec = make_nongit(tmp_path / "undeclared_contract")
    cp = sb_undec / "contracts/scientific/ERROR_BUDGET.json"
    cp.write_text(cp.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Undeclared contract transition"):
        vp.verify_baseline_immutability(sb_undec, manifest)

    # 7. Tampered offline Phase 1 origin inventory rejected
    sb_inv = make_nongit(tmp_path / "tampered_inv")
    ip = sb_inv / vp.PHASE1_ORIGIN_INVENTORY_REL
    ip.write_text(ip.read_text(encoding="utf-8") + " ", encoding="utf-8")
    with pytest.raises(ValueError, match="origin inventory digest mismatch"):
        vp.verify_baseline_immutability(sb_inv, manifest)


@pytest.mark.latex_export
def test_phase2_r2_r3_spacing_unit_boundaries_and_bookmark_titles():
    """R2 & R3 finite acceptance: spaced vs unspaced math/text, single-letter J unit, and math bookmarks."""
    t2t = _load_module("aod_typ2tex", "scripts/typ2tex.py")
    conv = t2t.TypstToLatexConverter(
        root=ROOT,
        surface="main",
        current_typ=ROOT / "typst/sections/05_curl_closure_duon_current.typ",
        unit_map={},
        diagram_format="pdf",
        used_rasters=set(),
        used_diagrams=set(),
    )

    def m(expr: str) -> str:
        return t2t.convert_math(expr, "test:1", conv.convert_inline)

    # Spaced vs unspaced Duon probe must remain distinguishable
    assert m('upright("Duon") "has"') == r"\mathrm{Duon}\ \text{has}"
    assert m('upright("Duon")"has"') == r"\mathrm{Duon}\text{has}"

    # All four demonstrated corpus constructs
    assert m('upright("Duon") "has the support of " #eqref("eq:a")') == r"\mathrm{Duon}\ \text{has the support of }\eqref{eq:a}"
    assert m('R_e "is valid"') == r"R_e\ \text{is valid}"
    assert m('upright("tetron") "is the " E_4 " enclosure of "') == r"\mathrm{tetron}\ \text{is the }E_4\text{ enclosure of }"
    assert m('2.84684357388924 times 10^(- 10) upright("J").') == r"2.84684357388924\times10^{-10}\,\mathrm{J}."

    # Intentional adjacency and native tight inverse-second forms remain unchanged
    assert m("A Omega") == r"A\Omega"
    assert m('2 upright("i")') == r"2\mathrm{i}"
    assert m('4.2964283646910 times 10^(23) upright("s")^(- 1) .') == r"4.2964283646910\times10^{23}\mathrm{s}^{-1}."

    # All six restored math-bearing heading bookmark PDF strings
    assert conv.convert_inline('E2$""^(plus.minus)$ duad', for_heading=True) == r"E2\texorpdfstring{$^{\pm}$}{±} duad"
    assert conv.convert_inline('A$arrow.l.r Omega$ Field Fractal Properties', for_heading=True) == r"A\texorpdfstring{$\leftrightarrow\Omega$}{<->Omega} Field Fractal Properties"
    assert conv.convert_inline('A$Omega$ field-map table', for_heading=True) == r"A\texorpdfstring{$\Omega$}{Omega} field-map table"
    assert conv.convert_inline('3D Brownian phase-cycle $delta_3$ fixture', for_heading=True) == r"3D Brownian phase-cycle \texorpdfstring{$\delta_3$}{delta3} fixture"
    assert conv.convert_inline('3D coordinate phase-cycle $delta_3$ fixture specification', for_heading=True) == r"3D coordinate phase-cycle \texorpdfstring{$\delta_3$}{delta3} fixture specification"
    assert conv.convert_inline('AFC/A$Omega$D mapping', for_heading=True) == r"AFC/A\texorpdfstring{$\Omega$}{Omega}D mapping"


@pytest.mark.latex_export
def test_phase2_r4_extractor_count_drift_does_not_invalidate_identical_pdfs(tmp_path, monkeypatch):
    """R4 finite acceptance: differing pypdf char counts (181/180, 203/202, 190/184) on identical PDFs do not fail --check, while empty text or raster XObjects still fail closed."""
    typst_bin = _find_typst_or_none()
    if typst_bin is None:
        pytest.skip("typst is required for R4 diagram export verification")
    pypdf = pytest.importorskip("pypdf")

    exp = _load_module("aod_export_typst_figures", "scripts/export_typst_figures.py")
    out_dir = tmp_path / "figs"
    exp.export_figures(ROOT, out_dir, fmt="pdf", typst_bin=typst_bin)

    orig_inspect = exp._inspect_pdf

    # Simulate pypdf version drift (181->180, 203->202, 190->184) on identical exported PDFs
    drift_counts = {
        "hydrogen-shell-setup.pdf": 180,
        "short-window-setup.pdf": 202,
        "boundary-current-spine.pdf": 184,
        "solar-system-spine.pdf": 203,
    }

    def drifted_inspect(pdf_path: Path, exp_w: float, exp_h: float):
        det, rt = orig_inspect(pdf_path, exp_w, exp_h)
        rt["extracted_text_chars"] = drift_counts.get(pdf_path.name, rt["extracted_text_chars"])
        return det, rt

    monkeypatch.setattr(exp, "_inspect_pdf", drifted_inspect)
    rt_drift: dict = {}
    exp.export_figures(ROOT, out_dir, fmt="pdf", typst_bin=typst_bin, check_only=True, runtime_out=rt_drift)
    got_by_file = {f["output_filename"]: f["extracted_text_chars"] for f in rt_drift["figures"]}
    assert {k: got_by_file[k] for k in drift_counts} == drift_counts

    # Missing text (0 chars) in real _inspect_pdf MUST still fail closed
    monkeypatch.setattr(exp, "_inspect_pdf", orig_inspect)
    monkeypatch.setattr(pypdf.PageObject, "extract_text", lambda self, *a, **kw: "")
    with pytest.raises(ValueError, match="no extractable text"):
        exp.export_figures(ROOT, out_dir, fmt="pdf", typst_bin=typst_bin, check_only=True)

    # Embedded raster image XObject in a real PDF MUST still fail closed in _inspect_pdf
    monkeypatch.undo()
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, NumberObject, StreamObject

    src_pdf = out_dir / "hydrogen-shell-setup.pdf"
    w = PdfWriter()
    w.clone_document_from_reader(PdfReader(str(src_pdf)))
    pg = w.pages[0]
    res = pg[NameObject("/Resources")].get_object()
    xobjs = res.get("/XObject")
    if xobjs is None:
        xobjs = DictionaryObject()
        res[NameObject("/XObject")] = xobjs
    else:
        xobjs = xobjs.get_object()
    img_stream = StreamObject()
    img_stream[NameObject("/Type")] = NameObject("/XObject")
    img_stream[NameObject("/Subtype")] = NameObject("/Image")
    img_stream[NameObject("/Width")] = NumberObject(1)
    img_stream[NameObject("/Height")] = NumberObject(1)
    img_stream._data = b"\x00"
    xobjs[NameObject("/ImFakeRaster")] = w._add_object(img_stream)
    raster_pdf = tmp_path / "with_raster.pdf"
    with raster_pdf.open("wb") as fh:
        w.write(fh)
    with pytest.raises(ValueError, match="Unexpected raster image\\(s\\) in pure-vector PDF.*raster_image_xobjects=1"):
        exp._inspect_pdf(raster_pdf, 14.2, 6.2)


def test_phase2_r5_local_and_peer_destination_and_outline_rejection(tmp_path):
    """R5 finite acceptance: reject missing local /GoTo, missing sibling /GoToR /D, and symbol-stripped bookmarks."""
    pytest.importorskip("pypdf")
    from pypdf import PdfWriter
    from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NumberObject, TextStringObject

    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")

    # 1. Missing local /GoTo destination reported in broken_local_destinations (rejected by Gate C)
    bad_local = tmp_path / "bad_local.pdf"
    w = PdfWriter()
    pg = w.add_blank_page(width=612, height=792)
    pg[NameObject("/Annots")] = ArrayObject([
        DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Link"),
            NameObject("/Rect"): ArrayObject([NumberObject(10), NumberObject(10), NumberObject(40), NumberObject(20)]),
            NameObject("/A"): DictionaryObject({
                NameObject("/S"): NameObject("/GoTo"),
                NameObject("/D"): TextStringObject("__MISSING_LOCAL_DEST__"),
            }),
        })
    ])
    with bad_local.open("wb") as fh:
        w.write(fh)
    local_info = vp._inspect_pdf_links(bad_local, expected_peer_pdf=None)
    assert local_info["broken_local_destinations"] == [(1, "missing-local-dest:'__MISSING_LOCAL_DEST__'")]

    # 2. Missing sibling peer /GoToR /D rejected by _verify_gotor_peer_destinations
    peer_main = tmp_path / "main.pdf"
    wm = PdfWriter()
    wm.add_blank_page(width=612, height=792)
    with peer_main.open("wb") as fh:
        wm.write(fh)

    bad_peer = tmp_path / "manual.pdf"
    wman = PdfWriter()
    pg2 = wman.add_blank_page(width=612, height=792)
    pg2[NameObject("/Annots")] = ArrayObject([
        DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Link"),
            NameObject("/Rect"): ArrayObject([NumberObject(10), NumberObject(10), NumberObject(40), NumberObject(20)]),
            NameObject("/A"): DictionaryObject({
                NameObject("/S"): NameObject("/GoToR"),
                NameObject("/F"): TextStringObject("main.pdf"),
                NameObject("/D"): TextStringObject("__AOD_REVIEW_MISSING_DESTINATION__"),
            }),
        })
    ])
    with bad_peer.open("wb") as fh:
        wman.write(fh)
    m_links = vp._inspect_pdf_links(peer_main, expected_peer_pdf=None)
    man_links = vp._inspect_pdf_links(bad_peer, expected_peer_pdf="main.pdf")
    with pytest.raises(ValueError, match="missing sibling peer /GoToR /D destination"):
        vp._verify_gotor_peer_destinations(man_links, m_links, [""])

    # 3. Legitimate AMS.63 -> AMS.61 rename passes when RG4 semantic tag matches
    fake_base_main = {"named_destinations": {"AMS.63": 1, "equation.0.33": 1}}
    fake_base_man = {"gotor_peer_links": [(1, "main.pdf", "AMS.63"), (1, "main.pdf", "equation.0.33")]}
    fake_gen_main = {"named_destinations": {"AMS.61": 1, "equation.0.33": 1}}
    fake_gen_man = {"gotor_peer_links": [(1, "main.pdf", "AMS.61"), (1, "main.pdf", "equation.0.33")]}
    ok_res = vp._verify_gotor_peer_destinations(
        fake_gen_man, fake_gen_main, ["(RG4) and (33)"],
        baseline_manual_links=fake_base_man,
        baseline_main_links=fake_base_main,
        baseline_main_pages_txt=["(RG4) and (33)"],
        expected_added_non_ams=frozenset(),
        expected_added_ams_tags=frozenset(),
    )
    assert ok_res["missing_peer_destinations"] == 0
    assert ok_res["accepted_internal_destination_renames"] == [{
        "baseline_dest": "AMS.63",
        "generated_dest": "AMS.61",
        "shared_semantic_tags": ["(RG4)"],
    }]

    # 4. Symbol-stripped bookmark title rejected
    bad_outline_pdf = tmp_path / "bad_outline.pdf"
    wo = PdfWriter()
    wo.add_blank_page(width=612, height=792)
    wo.add_outline_item(title="E2 duad", page_number=0)
    with bad_outline_pdf.open("wb") as fh:
        wo.write(fh)
    with pytest.raises(ValueError, match="missing required mathematical bookmark title"):
        vp._verify_pdf_outlines_and_boundaries("main", bad_outline_pdf, "Duon has the support of")


@pytest.mark.latex_export
def test_phase2_r6_atomic_install_rollback_preserves_prior_outputs(tmp_path):
    """R6 finite acceptance: injected install failure in both exporters preserves every prior file/hash intact."""
    typst_bin = _find_typst_or_none()
    if typst_bin is None:
        pytest.skip("typst is required for R6 atomic install rollback tests")
    pytest.importorskip("pypdf")

    exp = _load_module("aod_export_typst_figures", "scripts/export_typst_figures.py")
    t2t = _load_module("aod_typ2tex", "scripts/typ2tex.py")

    def snapshot_tree(d: Path) -> dict[str, bytes]:
        return {
            p.relative_to(d).as_posix(): p.read_bytes()
            for p in sorted(d.rglob("*"))
            if p.is_file()
        }

    def fail_hook(_stage: Path, _target: Path, _backup: Path | None) -> None:
        raise RuntimeError("injected final-install failure")

    # 1. export_typst_figures rollback
    fig_dir = tmp_path / "figs_rollback"
    exp.export_figures(ROOT, fig_dir, fmt="pdf", typst_bin=typst_bin)
    sentinel_fig = fig_dir / "prior_sentinel.txt"
    sentinel_fig.write_text("prior-figure-state\n", encoding="utf-8")
    before_figs = snapshot_tree(fig_dir)

    with pytest.raises(RuntimeError, match="injected final-install failure"):
        exp.export_figures(ROOT, fig_dir, fmt="pdf", typst_bin=typst_bin, before_commit_hook=fail_hook)
    assert snapshot_tree(fig_dir) == before_figs

    # 2. typ2tex rollback
    gen_dir = tmp_path / "latex_rollback"
    t2t.generate_latex_tree(ROOT, gen_dir, check_only=False, typst_bin=typst_bin)
    sentinel_tex = gen_dir / "sections/prior_sentinel.tex"
    sentinel_tex.write_text("% prior-latex-state\n", encoding="utf-8")
    before_tex = snapshot_tree(gen_dir)

    with pytest.raises(RuntimeError, match="injected final-install failure"):
        t2t.generate_latex_tree(ROOT, gen_dir, check_only=False, typst_bin=typst_bin, before_commit_hook=fail_hook)
    assert snapshot_tree(gen_dir) == before_tex


def test_p7_gate_b_pins_compacted_main_math_seq_and_qualifiers(tmp_path):
    """B8 canonical: Gate B pins compacted Main math AST sequence digests and scientific qualifier counts."""
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    mat = _load_module("aod_materialize_latex_baseline", "scripts/materialize_latex_baseline.py")
    manifest = json.loads((ROOT / "typst/manifest.json").read_text(encoding="utf-8"))

    assert len(vp.GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS) == 3
    assert {row[0] for row in vp.GENERATED_TEX_TYPST_BENIGN_MATH_PAIRS} == {
        "manual/sections/00_scope.tex",
        "manual/sections/01_rest_energy_prediction.tex",
        "manual/sections/06_field_dynamics_applications.tex",
    }
    assert set(vp.POST_BASELINE_COMPACTED_MAIN_MATH_SEQ_SHA256) == vp.POST_BASELINE_COMPACTED_MAIN_UNITS
    assert set(vp.POST_BASELINE_COMPACTED_MAIN_QUALIFIER_COUNTS) == vp.POST_BASELINE_COMPACTED_MAIN_UNITS

    b_root = tmp_path / "baseline_98ddfa0"
    mat.materialize_baseline(ROOT, b_root)

    def make_tree(dest: Path) -> Path:
        for d in ("typst", "scripts"):
            shutil.copytree(ROOT / d, dest / d, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(ROOT / "refs.bib", dest / "refs.bib")
        (dest / "manual").mkdir()
        shutil.copy2(ROOT / "manual" / "refs.bib", dest / "manual" / "refs.bib")
        shutil.copytree(ROOT / "figures_jpg", dest / "figures_jpg")
        shutil.copytree(ROOT / "manual" / "figures", dest / "manual" / "figures")
        shutil.copytree(ROOT / "manual" / "data", dest / "manual" / "data")
        return dest

    # 1. Swap two baseline math ASTs in a compacted Main unit: same math set, different sequence SHA-256!
    sb_seq = make_tree(tmp_path / "compacted_main_seq")
    p_curl = sb_seq / "typst/sections/05_curl_closure_duon_current.typ"
    orig_curl = p_curl.read_text(encoding="utf-8")
    assert orig_curl.count("$gamma$") == 1 and orig_curl.count("$B$") == 1
    swapped = orig_curl.replace("$gamma$", "@@SWAP_TMP@@", 1).replace("$B$", "$gamma$", 1).replace("@@SWAP_TMP@@", "$B$", 1)
    p_curl.write_text(swapped, encoding="utf-8")
    with pytest.raises(ValueError, match="math AST sequence digest changed in compacted Main unit"):
        vp.verify_source_and_content_parity(sb_seq, manifest, baseline_root=b_root, check_generated_latex=False)

    # 2. Alter a scientific qualifier count ('never' -> 'rarely') in a compacted Main unit.
    sb_qual = make_tree(tmp_path / "compacted_main_qual")
    p_wave = sb_qual / "typst/sections/06_wave_state_relational_time.typ"
    orig_wave = p_wave.read_text(encoding="utf-8")
    target_phrase = "localization never promotes an open"
    assert orig_wave.count(target_phrase) == 1
    p_wave.write_text(orig_wave.replace(target_phrase, "localization rarely promotes an open", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="scientific qualifier count mismatch"):
        vp.verify_source_and_content_parity(sb_qual, manifest, baseline_root=b_root, check_generated_latex=False)


@pytest.mark.latex_export
def test_p7_gate_b_rejects_one_token_tex_corruption(tmp_path):
    """B8 optional LaTeX export: Gate B rejects 1-token generated-LaTeX corruption (no wildcard continue)."""
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    mat = _load_module("aod_materialize_latex_baseline", "scripts/materialize_latex_baseline.py")
    manifest = json.loads((ROOT / "typst/manifest.json").read_text(encoding="utf-8"))

    b_root = tmp_path / "baseline_98ddfa0"
    mat.materialize_baseline(ROOT, b_root)

    sb_tex = tmp_path / "corrupt_gen_tex"
    for d in ("typst", "scripts", "latex"):
        shutil.copytree(ROOT / d, sb_tex / d, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(ROOT / "refs.bib", sb_tex / "refs.bib")
    (sb_tex / "manual").mkdir()
    shutil.copy2(ROOT / "manual" / "refs.bib", sb_tex / "manual" / "refs.bib")
    shutil.copytree(ROOT / "figures_jpg", sb_tex / "figures_jpg")
    shutil.copytree(ROOT / "manual" / "figures", sb_tex / "manual" / "figures")
    shutil.copytree(ROOT / "manual" / "data", sb_tex / "manual" / "data")

    p_tex = sb_tex / "latex/sections/08_awareness_learning_mindfulness.tex"
    orig_tex = p_tex.read_text(encoding="utf-8")
    assert orig_tex.count("$e$") == 1
    p_tex.write_text(orig_tex.replace("$e$", "$999$", 1), encoding="utf-8")
    with pytest.raises(ValueError, match="Generated LaTeX vs Typst ordered content/math parity mismatch"):
        vp.verify_source_and_content_parity(sb_tex, manifest, baseline_root=b_root, check_generated_latex=True)


def test_p7_gate_c_baseline_pdf_post_baseline_helpers(tmp_path):
    """B6 & F10: XeLaTeX-free unit tests for all post-baseline Gate C parity helpers."""
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    mat = _load_module("aod_materialize_latex_baseline", "scripts/materialize_latex_baseline.py")

    # 1. _verify_baseline_float_number_sets: Main (delta +4 Tables / +2 Figures), Manual Tables (+25 with uncaptioned longtable slots),
    #    Manual Figures (+21), plus negative rejections.
    vp._verify_baseline_float_number_sets("main", "Table", [1, 2, 3], [1, 2, 3, 4, 5, 6, 7], peer_cand_nums=[1, 2, 3, 4, 5, 6, 7])
    vp._verify_baseline_float_number_sets("main", "Figure", list(range(1, 14)), list(range(1, 16)), peer_cand_nums=list(range(1, 16)))
    base_man_tables = [i for i in range(1, 44) if i not in (2, 3)]
    cand_man_tables = [i for i in range(1, 71) if i not in (3, 5)]
    vp._verify_baseline_float_number_sets(
        "manual",
        "Table",
        base_man_tables,
        cand_man_tables,
        peer_cand_nums=cand_man_tables,
        base_uncaptioned_slots=(2, 3),
        cand_uncaptioned_slots=(3, 5),
    )
    vp._verify_baseline_float_number_sets("manual", "Figure", list(range(1, 35)), list(range(1, 57)), peer_cand_nums=list(range(1, 57)))
    with pytest.raises(ValueError, match="count delta mismatch"):
        vp._verify_baseline_float_number_sets("manual", "Figure", list(range(1, 35)), list(range(1, 56)))
    with pytest.raises(ValueError, match="mismatch between Typst and generated LaTeX"):
        vp._verify_baseline_float_number_sets("main", "Table", [1, 2, 3], [1, 2, 3, 4, 5, 6, 7], peer_cand_nums=[1, 2])
    with pytest.raises(ValueError, match="non-contiguous"):
        vp._verify_baseline_float_number_sets("manual", "Figure", list(range(1, 35)), list(range(1, 56)) + [58])

    # 2. _extract_tex_baseline_anchor_numbers + _verify_resolved_anchor_presence (including Main +3 eq shift).
    b_root = tmp_path / "baseline_98ddfa0"
    mat.materialize_baseline(ROOT, b_root)
    base_main_anchors = vp._extract_tex_baseline_anchor_numbers(b_root, "main")
    base_manual_anchors = vp._extract_tex_baseline_anchor_numbers(b_root, "manual")
    assert len(base_main_anchors) == 455
    assert len(base_manual_anchors) == 227
    assert base_main_anchors["eq:m3-cubical-boundary"] == ("equation", "169")

    sample_entries = {
        "eq:awareness-iterated-carriage": {"kind": "equation", "number": "168"},
        "eq:m3-cubical-boundary": {"kind": "equation", "number": "172"},
        "subsec:awareness-octaves": {"kind": "subsection", "number": "6.6"},
    }
    res_anc = vp._verify_resolved_anchor_presence(
        "main",
        sample_entries,
        cand_flat="6.6 Iterated (168) and (172) ok",
        base_flat="baseline has (169) only",
        base_anchor_numbers=base_main_anchors,
    )
    assert res_anc == {"candidate_anchors_verified": 3, "baseline_anchors_verified": 1}
    with pytest.raises(ValueError, match="absent from typst PDF"):
        vp._verify_resolved_anchor_presence("main", sample_entries, cand_flat="6.6 only (172)")
    with pytest.raises(ValueError, match="absent from historical baseline PDF"):
        vp._verify_resolved_anchor_presence(
            "main", sample_entries, cand_flat="6.6 (168) (172)", base_flat="no eq here", base_anchor_numbers=base_main_anchors
        )

    # 3. _verify_rendered_glyph_parity: pinned counts, compaction slack, peer equality, Control 12b diagnostic.
    def _synth_body(counts: dict[str, int]) -> str:
        return " ".join(g * n for g, n in counts.items())

    main_cand_body = _synth_body(vp.POST_BASELINE_CANDIDATE_GLYPH_COUNTS["main"])
    main_base_counts = dict(vp.POST_BASELINE_CANDIDATE_GLYPH_COUNTS["main"])
    main_base_counts["\u2194"] += 5  # exact allowed slack=5 from 06_field compaction
    main_base_counts["+"] -= 10
    glyph_ok = vp._verify_rendered_glyph_parity("main", _synth_body(main_base_counts), main_cand_body, g_body_s=main_cand_body)
    assert glyph_ok == vp.POST_BASELINE_CANDIDATE_GLYPH_COUNTS["main"]

    man_cand_body = _synth_body(vp.POST_BASELINE_CANDIDATE_GLYPH_COUNTS["manual"])
    with pytest.raises(ValueError, match="Rendered glyph '\\+'"):
        vp._verify_rendered_glyph_parity("manual", man_cand_body, man_cand_body + "+")
    main_base_too_high = dict(main_base_counts)
    main_base_too_high["\u2194"] += 1  # exceeds slack=5
    with pytest.raises(ValueError, match="exceeds typst"):
        vp._verify_rendered_glyph_parity("main", _synth_body(main_base_too_high), main_cand_body)
    with pytest.raises(ValueError, match="latex/main.pdf vs main.pdf"):
        vp._verify_rendered_glyph_parity("main", _synth_body(main_base_counts), main_cand_body, g_body_s=main_cand_body + "+")

    # 4. _verify_rendered_citation_sequence: comma normalization, Main +1 [7, 8], Manual +9 brackets, peer parity.
    c_main = vp._verify_rendered_citation_sequence(
        "main",
        "Intro [1] mid [7,8] end [3]",
        "Intro [1] mid [7, 8] added [7, 8] end [3]",
        peer_body_s="Intro [1] mid [7,8] added [7,8] end [3]",
    )
    assert c_main == ["[1]", "[7, 8]", "[7, 8]", "[3]"]
    with pytest.raises(ValueError, match="post-baseline delta mismatch"):
        vp._verify_rendered_citation_sequence("main", "a [1]", "a [1] [9]")
    with pytest.raises(ValueError, match="subsequence mismatch"):
        vp._verify_rendered_citation_sequence("main", "a [1] [2]", "a [1] [7, 8]")
    with pytest.raises(ValueError, match="between typst and peer PDF"):
        vp._verify_rendered_citation_sequence("main", "a [1]", "a [1] [7, 8]", peer_body_s="a [1] [7, 9]")
    man_extras = " ".join(k for k, cnt in vp.POST_BASELINE_MANUAL_BRACKET_ADDED.items() for _ in range(cnt))
    c_man = vp._verify_rendered_citation_sequence(
        "manual",
        "cites [2] and [10]",
        f"cites [2] {man_extras} and [10]",
        peer_body_s=f"cites [2] {man_extras.replace(', ', ',')} and [10]",
    )
    assert len(c_man) == 11
    with pytest.raises(ValueError, match="post-baseline delta mismatch"):
        vp._verify_rendered_citation_sequence("manual", "cites [2]", f"cites [2] {man_extras} [99]")

    # 5. _verify_manual_mainref_displays: 172 pre-baseline (with +3 eq shift) + 188 candidate/gen displays.
    fake_refs = [
        {"value": {"ref_id": "main:eq:m3-cubical-boundary", "raw_id": "eq:m3-cubical-boundary", "resolved_kind": "equation", "resolved_number": "172", "resolved_display": "Main (172)"}},
        {"value": {"ref_id": "main:eq:awareness-iterated-carriage", "raw_id": "eq:awareness-iterated-carriage", "resolved_kind": "equation", "resolved_number": "168", "resolved_display": "Main (168)"}},
    ]
    mr_ok = vp._verify_manual_mainref_displays(
        fake_refs,
        cand_manual_flat="uses Main (172) and Main (168)",
        base_manual_flat="baseline cites Main (169) only",
        gen_manual_flat="gen cites Main (172) and Main (168)",
        base_main_anchors=base_main_anchors,
    )
    assert mr_ok == {"candidate_displays_matched": 2, "generated_latex_displays_matched": 2, "baseline_displays_matched": 1}
    with pytest.raises(ValueError, match="not found in baseline Manual PDF"):
        vp._verify_manual_mainref_displays(
            fake_refs,
            cand_manual_flat="Main (172) Main (168)",
            base_manual_flat="baseline missing eq169",
            base_main_anchors=base_main_anchors,
        )
    with pytest.raises(ValueError, match="not found in generated LaTeX Manual PDF"):
        vp._verify_manual_mainref_displays(fake_refs, cand_manual_flat="Main (172) Main (168)", gen_manual_flat="Main (172)")

    # 6. _normalize_outline_for_parity + _verify_outline_hierarchy_against_baseline (Main & Manual, Typst == LaTeX).
    base_main_out = [
        (1, "Specific distinction"),
        (2, "Field section"),
        (3, "E2± duad"),
        (3, "E4 tetron"),
        (3, "Spine audit"),
        (1, "A<->Omega Field Fractal Properties"),
    ]
    gen_main_out = [
        (1, "Specific distinction"),
        (2, "Field section"),
        (3, "E2± duad"),
        (3, "Spine, boundary, SADAR, and routing audits"),
        (2, "Iterated octave carriage and top-down exposure"),
        (1, "A<->Omega Field Fractal Properties"),
    ]
    typ_main_out = [
        (0, "1 Specific distinction"),
        (1, "5.7 Field section"),
        (2, "5.7.3 E2± duad"),
        (2, "5.17.1 Spine, boundary, SADAR, and routing audits"),
        (1, "6.6 Iterated octave carriage and top-down exposure"),
        (0, "J A\u2194\ufe0e \u03a9 Field Fractal Properties"),
        (0, "References"),
    ]
    out_ok = vp._verify_outline_hierarchy_against_baseline("main", base_main_out, gen_main_out, typ_seq=typ_main_out)
    assert out_ok["typst_peer_entries_matched"] == 6
    with pytest.raises(ValueError, match="outline heading set mismatch"):
        vp._verify_outline_hierarchy_against_baseline("main", base_main_out, gen_main_out + [(2, "Undeclared New Heading")])
    with pytest.raises(ValueError, match="Typst vs generated LaTeX main.pdf normalized outline mismatch"):
        vp._verify_outline_hierarchy_against_baseline("main", base_main_out, gen_main_out, typ_seq=typ_main_out[:-2] + [(0, "J Wrong Title")])

    vp._verify_outline_hierarchy_against_baseline(
        "manual",
        [(1, "Scope"), (2, "0|- scope")],
        [(1, "Scope"), (2, "0|- scope"), (2, "Five-boundary D.E.C. execution spine and chapter index")],
        typ_seq=[(0, "1 Scope"), (1, "9.1 0| \u2212 scope"), (1, "1.5 Five-boundary D.E.C. execution spine and chapter index"), (0, "References")],
    )
    with pytest.raises(ValueError, match="missing_or_reordered"):
        vp._verify_outline_hierarchy_against_baseline("manual", [(1, "Scope"), (2, "Missing Base Sub")], [(1, "Scope")])

    # 7. _verify_gotor_peer_destinations: shifted >=168 non-AMS + 5 added non-AMS + (RG9) AMS addition.
    fake_base_main = {"named_destinations": {"AMS.63": 1, "equation.0.33": 1, "equation.0.169": 2}}
    fake_base_man = {"gotor_peer_links": [(1, "main.pdf", "AMS.63"), (1, "main.pdf", "equation.0.33"), (1, "main.pdf", "equation.0.169")]}
    fake_gen_main = {
        "named_destinations": {
            "AMS.61": 1, "AMS.64": 1,
            "equation.0.33": 1, "equation.5.126": 1, "equation.5.134": 1,
            "equation.6.168": 2, "equation.6.169": 2, "equation.6.170": 2, "equation.0.172": 2,
        }
    }
    fake_gen_man = {
        "gotor_peer_links": [
            (1, "main.pdf", d)
            for d in ("AMS.61", "AMS.64", "equation.0.33", "equation.5.126", "equation.5.134", "equation.6.168", "equation.6.169", "equation.6.170", "equation.0.172")
        ]
    }
    fake_expected_mainrefs = [
        {"value": {"resolved_kind": "rg-equation", "resolved_number": "RG4"}},
        {"value": {"resolved_kind": "rg-equation", "resolved_number": "RG9"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "33"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "126"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "134"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "168"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "169"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "170"}},
        {"value": {"resolved_kind": "equation", "resolved_number": "172"}},
    ]
    gotor_ok = vp._verify_gotor_peer_destinations(
        fake_gen_man,
        fake_gen_main,
        ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
        baseline_manual_links=fake_base_man,
        baseline_main_links=fake_base_main,
        baseline_main_pages_txt=["(RG4) (33)", "(169)"],
        expected_added_non_ams=vp.POST_BASELINE_GOTOR_ADDED_NON_AMS,
        expected_added_ams_tags=vp.POST_BASELINE_GOTOR_ADDED_AMS_TAGS,
        expected_mainrefs=fake_expected_mainrefs,
    )
    assert gotor_ok["missing_peer_destinations"] == 0
    assert gotor_ok["ordered_mainrefs_verified"] == 9
    assert gotor_ok["accepted_internal_destination_renames"] == [{
        "baseline_dest": "AMS.63",
        "generated_dest": "AMS.61",
        "shared_semantic_tags": ["(RG4)"],
    }]
    # F10 negative control A: count-preserving redirection of all 6 added targets to duplicates of baseline targets must fail.
    redirected_all_man = {
        "gotor_peer_links": [(1, "main.pdf", d) for d in ("AMS.61", "equation.0.33", "equation.0.172") * 3]
    }
    with pytest.raises(ValueError, match="non-AMS destination set mismatch"):
        vp._verify_gotor_peer_destinations(
            redirected_all_man,
            fake_gen_main,
            ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=fake_base_man,
            baseline_main_links=fake_base_main,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
        )
    # F10 negative control B: count-preserving redirection dropping only added AMS (RG9) to duplicate AMS.61 must fail.
    redirected_ams_man = {
        "gotor_peer_links": [
            (1, "main.pdf", "AMS.61" if d == "AMS.64" else d)
            for _, _, d in fake_gen_man["gotor_peer_links"]
        ]
    }
    with pytest.raises(ValueError, match="AMS destination count mismatch"):
        vp._verify_gotor_peer_destinations(
            redirected_ams_man,
            fake_gen_main,
            ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=fake_base_man,
            baseline_main_links=fake_base_main,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
        )
    # F10 negative control C: target-set-preserving swap (equation.5.126 <-> equation.5.134) must fail ordered check.
    swapped_links = list(fake_gen_man["gotor_peer_links"])
    swapped_links[3], swapped_links[4] = swapped_links[4], swapped_links[3]
    with pytest.raises(ValueError, match="ordered reference mismatch"):
        vp._verify_gotor_peer_destinations(
            {"gotor_peer_links": swapped_links},
            fake_gen_main,
            ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=fake_base_man,
            baseline_main_links=fake_base_main,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
            expected_mainrefs=fake_expected_mainrefs,
        )
    # F10 negative control D: AMS destination aliasing (same AMS.61 serving both RG4 and RG9) must fail ordered check.
    with pytest.raises(ValueError, match="Ambiguous AMS destination identity|aliased between distinct expected tags|ordered reference mismatch"):
        vp._verify_gotor_peer_destinations(
            redirected_ams_man,
            fake_gen_main,
            ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
            expected_mainrefs=fake_expected_mainrefs,
        )
    # F10 negative control E (R04 §5.1): same-page AMS permutation (AMS.64, AMS.61 for expected RG4, RG9) must fail!
    swapped_ams_links = list(fake_gen_man["gotor_peer_links"])
    swapped_ams_links[0], swapped_ams_links[1] = swapped_ams_links[1], swapped_ams_links[0]
    with pytest.raises(ValueError, match="ordered reference mismatch"):
        vp._verify_gotor_peer_destinations(
            {"gotor_peer_links": swapped_ams_links},
            fake_gen_main,
            ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=fake_base_man,
            baseline_main_links=fake_base_main,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
            expected_added_non_ams=vp.POST_BASELINE_GOTOR_ADDED_NON_AMS,
            expected_added_ams_tags=vp.POST_BASELINE_GOTOR_ADDED_AMS_TAGS,
            expected_mainrefs=fake_expected_mainrefs,
        )
    # Explicit main.aux AMS bindings: positive passes with aux_newlabel, inverted binding rejects
    gotor_aux_ok = vp._verify_gotor_peer_destinations(
        fake_gen_man,
        fake_gen_main,
        ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
        expected_mainrefs=fake_expected_mainrefs,
        ams_dest_bindings={"AMS.61": "(RG4)", "AMS.64": "(RG9)"},
    )
    assert gotor_aux_ok["ams_binding_source"] == "aux_newlabel"
    with pytest.raises(ValueError, match="ordered reference mismatch"):
        vp._verify_gotor_peer_destinations(
            fake_gen_man,
            fake_gen_main,
            ["(RG4) (RG9) (33) (126) (134)", "(168) (169) (170) (172)"],
            expected_mainrefs=fake_expected_mainrefs,
            ams_dest_bindings={"AMS.61": "(RG9)", "AMS.64": "(RG4)"},
        )
    # Undeclared extra non-AMS destination must fail.
    bad_gen_main = {"named_destinations": {**fake_gen_main["named_destinations"], "equation.0.99": 1}}
    bad_gen_man = {"gotor_peer_links": [*fake_gen_man["gotor_peer_links"], (1, "main.pdf", "equation.0.99")]}
    with pytest.raises(ValueError, match="non-AMS destination set mismatch"):
        vp._verify_gotor_peer_destinations(
            bad_gen_man, bad_gen_main,
            ["(RG4) (RG9) (33) (99) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=fake_base_man, baseline_main_links=fake_base_main,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
        )
    # Undeclared extra AMS tag (RG1 instead of RG9) must fail.
    with pytest.raises(ValueError, match="Unexpected post-baseline AMS peer destination"):
        vp._verify_gotor_peer_destinations(
            fake_gen_man, fake_gen_main,
            ["(RG4) (RG1) (33) (126) (134)", "(168) (169) (170) (172)"],
            baseline_manual_links=fake_base_man, baseline_main_links=fake_base_main,
            baseline_main_pages_txt=["(RG4) (33)", "(169)"],
        )

    # 8. _check_rendered_prose_clauses: cap_repeated_headers=True, post_baseline_verified vs typst_only,
    #    and Control 9 / 16b mutation rejection.
    clauses = [
        ("manual/sections/00_awareness_fixtures.tex", "fixtures supply no physical uncertainty model."),
        ("manual/sections/00_scope.tex", "exact five boundary rational ledger closes cleanly."),
    ]
    post_rels = frozenset({"manual/sections/00_awareness_fixtures.tex", "manual/sections/00_scope.tex"})
    cl_ok = vp._check_rendered_prose_clauses(
        clauses,
        cand_norm=" fixtures supply no physical uncertainty model. exact five boundary rational ledger closes cleanly. ",
        cand_label="manual.pdf",
        b_norm=" fixtures supply no physical uncertainty model. fixtures supply no physical uncertainty model. ",
        cap_repeated_headers=True,
        post_baseline_tex_rels=post_rels,
    )
    assert cl_ok["baseline_anchored"] == 1
    assert cl_ok["post_baseline_verified"] == 1
    assert cl_ok["typst_rendering_verified_only"] == 0
    assert cl_ok["unverified"] == 0
    with pytest.raises(ValueError, match="Rendered prose mismatch.*no physical uncertainty model"):
        vp._check_rendered_prose_clauses(
            clauses,
            cand_norm=" fixtures supply a physical uncertainty model. exact five boundary rational ledger closes cleanly. ",
            cand_label="manual.pdf",
            b_norm=" fixtures supply no physical uncertainty model. ",
            cap_repeated_headers=True,
            post_baseline_tex_rels=post_rels,
        )


@pytest.mark.latex_export
def test_p7_gate_c_generated_latex_anchor_numbers_match_registry():
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    gen_main_anchors = vp._extract_tex_baseline_anchor_numbers(ROOT / "latex", "main")
    main_reg = json.loads((ROOT / "typst/lib/main_registry.json").read_text(encoding="utf-8"))
    assert len(gen_main_anchors) == len(main_reg["entries"]) == 460
    for lbl, ent in main_reg["entries"].items():
        assert gen_main_anchors[lbl] == (ent["kind"], str(ent["number"])), lbl




def test_typst_manual_edition_and_csv_firewall(tmp_path):
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    driver = vp.TASK08_FILES["typst/main.typ"]
    rows = [dict(typst_target=k, typst_sha256=s.after) for k, s in vp.TASK10_SLICES.items()]
    meta = dict(native_additions=vp.TASK12_NATIVE, active_source_map=rows, entry_count=479)
    assert vp._select_edition(driver, meta) == "manual10"
    with pytest.raises(ValueError, match="requires 492"):
        vp._select_edition(driver, dict(meta, native_additions=vp.TASK08_NATIVE))
    with pytest.raises(ValueError, match="Mixed Manual"):
        vp._select_edition(driver, dict(meta, active_source_map=rows[1:]))
    with pytest.raises(ValueError, match="Duplicate Manual"):
        vp._select_edition(driver, dict(meta, active_source_map=rows + rows[:1]))
    if vp.native_edition(ROOT) not in ("manual10", "twobook11", "task13", "task14", "task15"):
        return
    source = vp._manual_occurrences(ROOT)
    if vp.native_edition(ROOT) in ("task13", "task14", "task15"):
        retained, originals = vp._task13_order(ROOT, source)
        assert (len(retained), len(originals)) == (292, 257)
        assert set(range(len(source))) - set(retained) == {2, 3, 236}
        with pytest.raises(ValueError, match="ordered source"):
            vp._task13_order(ROOT, source[:2] + source[3:])
        source = vp._manual_occurrences(ROOT, before13=True)
    indexes = vp._manual10_order(ROOT, source)
    assert len(indexes) == 257 and len(source) == len(indexes) + vp.TASK10_NEW_USES
    with pytest.raises(ValueError, match="ordered source"):
        vp._manual10_order(ROOT, [source[1], source[0], *source[2:]])
    for name in ("manual/data", "typst/manual"):
        shutil.copytree(ROOT / name, tmp_path / name)
    assert vp._manual10_csv(tmp_path) == 86
    for name in ("manual/data", "typst/manual/sections"):
        path = tmp_path / name / "extra.CSV"
        path.write_text("forbidden\n")
        with pytest.raises(ValueError, match="CSV inventory"):
            vp._manual10_csv(tmp_path)
        path.unlink()
    rel = next(iter(vp.TASK10_SLICES))
    unit = tmp_path / rel
    data = unit.read_bytes()
    if vp.native_edition(ROOT) in ("task13", "task14", "task15"):
        data = vp._before13(ROOT, rel, data)
        assert hashlib.sha256(data).hexdigest() == vp.TASK10_SLICES[rel].after
    pos = vp.TASK10_SLICES[rel].offset
    for payload, message in ((b'#csv("x")', "external input"), (b"#table([1],[2])", "parity mismatch"),
                             (b"Eye of *Sauron*", "Retired Main name")):
        unit.write_bytes(data[:pos] + payload + data[pos:])
        with pytest.raises(ValueError, match=message):
            vp._manual10_split(tmp_path, rel)


def test_two_book_retirement_preserves_the_historical_ledger(tmp_path):
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    raw = (ROOT / "typst/representation_change_ledger.json").read_bytes()
    ledger = json.loads(raw)
    if vp.native_edition(ROOT) in ("task13", "task14", "task15"):
        if vp.native_edition(ROOT) == "task15":
            assert vp._release_edition(tmp_path, "task15", ledger) == "task15"
            with pytest.raises(ValueError, match="Mixed Task 15"):
                vp._release_edition(tmp_path, "task14", ledger)
            raw = raw.partition(b',\n  "task15_stokes_tautology_delta":')[0] + b"\n}\n"
            assert hashlib.sha256(raw).hexdigest() == vp._TASK14.ledger
            ledger = json.loads(raw)
        if vp.native_edition(ROOT) in ("task14", "task15"):
            assert vp._release_edition(tmp_path, "task14", ledger) == "task14"
            with pytest.raises(ValueError, match="Mixed Task 14"):
                vp._release_edition(tmp_path, "task13", ledger)
            raw = raw.partition(b',\n  "task14_ontological_reduction_delta":')[0] + b"\n}\n"
            assert hashlib.sha256(raw).hexdigest() == vp._TASK13.ledger
            ledger = json.loads(raw)
        assert vp._release_edition(tmp_path, "task13", ledger) == "task13"
        with pytest.raises(ValueError, match="Mixed"):
            vp._release_edition(tmp_path, "manual10", ledger)
        raw = raw.partition(b',\n  "task13_ontology_delta":')[0] + b"\n}\n"
        assert hashlib.sha256(raw).hexdigest() == vp._NATIVE_PINS["twobook11"].ledger
        ledger = json.loads(raw)
    elif vp.native_edition(ROOT) != "twobook11":
        assert vp._TASK11_KEY not in ledger
        return
    delta = ledger[vp._TASK11_KEY]
    prefix, marker, _ = raw.partition(b',\n  "task11_legacy_dec_retirement":')
    assert marker and hashlib.sha256(prefix + b"\n}\n").hexdigest() == vp._NATIVE_PINS["manual10"].ledger
    assert delta["previous_ledger_sha256"] == vp._NATIVE_PINS["manual10"].ledger
    assert delta["provenance_commit"] == "62cae8e03aa104f29410549f142bcd95cd55d6cd"
    assert len(delta["retired_sha256"]) == 102
    assert all(p.startswith("dec/") and len(d) == 64 for p, d in delta["retired_sha256"].items())
    assert vp._release_edition(tmp_path, "manual10", {}) == "manual10"
    assert vp._release_edition(tmp_path, "manual10", ledger) == "twobook11"
    for old in ("retained", "task08", "task12"):
        with pytest.raises(ValueError, match="requires Manual 10"):
            vp._release_edition(tmp_path, old, ledger)
    for section in ("retired_sha256", "unbound_frozen_sha256", "refreshed_frozen_sha256"):
        modified = json.loads(raw)
        modified[vp._TASK11_KEY][section].popitem()
        with pytest.raises(ValueError, match="retirement inventory mismatch"):
            vp._release_edition(tmp_path, "manual10", modified)
    (tmp_path / "dec").mkdir()
    with pytest.raises(ValueError, match="Retired engine"):
        vp._release_edition(tmp_path, "manual10", ledger)


def test_two_book_frozen_inventory_rejects_rebinding():
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    if vp.native_edition(ROOT) not in ("twobook11", "task13", "task14", "task15"):
        return
    ledger = json.loads((ROOT / "typst/representation_change_ledger.json").read_bytes())
    delta = ledger[vp._TASK11_KEY]
    frozen = json.loads((ROOT / vp._CANONICAL).read_bytes())["frozen_sha256"]
    added = {rec["path"]: rec for rec in ledger["frozen_sha256_additions"]}
    amended = {rec["path"]: rec for rec in ledger["frozen_sha256_amendments"]}
    if vp.native_edition(ROOT) in ("task13", "task14", "task15"):
        transition = ledger[vp._TASK13_KEY]["contract_digests"][vp._AWARENESS]
        assert transition["after"] == frozen[vp._AWARENESS] == vp._TASK13.contracts[vp._AWARENESS][1]
        assert transition["before"] == vp._NATIVE_PINS["twobook11"].contracts[vp._AWARENESS][1]
        frozen = {**frozen, vp._AWARENESS: transition["before"]}
    removed, refreshed = vp._retirement_transition(delta, added, amended, frozen)
    assert (len(removed), len(refreshed), len(frozen)) == (21, 5, 181)
    with pytest.raises(ValueError, match="frozen inventory"):
        vp._retirement_transition(delta, added, amended, {**frozen, **removed})
    with pytest.raises(ValueError, match="historical additions"):
        vp._retirement_transition(delta, {p: a for p, a in added.items() if p not in removed}, amended, frozen)
    for path in refreshed:
        with pytest.raises(ValueError, match="amendment mismatch"):
            vp._retirement_transition(delta, added, amended, {**frozen, path: "0" * 64})


def test_task13_isolated_delta_and_ordered_contact_controls(tmp_path):
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    assert vp.native_edition(ROOT) == "task15"
    m = json.loads((ROOT / "typst/manifest.json").read_bytes())
    driver = vp.TASK08_FILES["typst/main.typ"]
    assert vp._select_edition(driver, m) == "task15"
    m = json.loads(vp._before15(ROOT, "typst/manifest.json", (ROOT / "typst/manifest.json").read_bytes()))
    assert vp._select_edition(driver, m) == "task14"
    change = vp._task14_delta(ROOT)
    m["native_additions"] = vp._TASK13.units
    for row in m["active_source_map"]:
        if row["typst_target"] in change["units"]:
            row["typst_sha256"] = change["units"][row["typst_target"]]["before"]
    assert vp._select_edition(driver, m) == "task13"
    mixed = json.loads(json.dumps(m))
    row = next(e for e in mixed["active_source_map"] if e["typst_target"] in vp.TASK10_SLICES)
    row["typst_sha256"] = vp.TASK10_SLICES[row["typst_target"]].after
    with pytest.raises(ValueError, match="Mixed Task 13"):
        vp._select_edition(driver, mixed)
    delta = vp._task13_delta(ROOT)
    assert len(delta["units"]) == 19
    assert len(delta["lettered_plates"]) == 3
    for path, item in delta["units"].items():
        raw = (ROOT / path).read_bytes()
        prior = vp._through14(ROOT, path, raw) if path in change["units"] else raw
        assert hashlib.sha256(prior).hexdigest() == item["after"]
        assert hashlib.sha256(vp._before13(ROOT, path, raw)).hexdigest() == item["before"]
    rel = "typst/manual/sections/02_hydrogen_facing_shell_tests.typ"
    original = (ROOT / rel).read_bytes()
    for old, new in ((b'let triples', b'let x = csv("x")\n#let triples'),
                     (b"15,20", b"20,15"), (b"4*z.at", b"3*z.at"),
                     (b"PND", b"NPD"), (b'let gates = (1,1)', b'let gates = (0,0)')):
        assert old in original
        with pytest.raises(ValueError, match="Ordered content/math parity mismatch"):
            vp._before13(ROOT, rel, original.replace(old, new))
    with pytest.raises(ValueError, match="transcript mismatch"):
        vp._task13_rendered("Figure A. Figure B.", "Figure C.", [])
    ledger = json.loads((ROOT / "typst/representation_change_ledger.json").read_bytes())
    ledger.pop(vp._TASK15_KEY)
    ledger.pop(vp._TASK14_KEY)
    ledger[vp._TASK13_KEY]["units"].popitem()
    with pytest.raises(ValueError, match="Task 13 delta mismatch"):
        vp._release_edition(tmp_path, "task13", ledger)


def test_task14_authenticated_recovery_and_observation_boundaries(tmp_path):
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    delta = vp._task14_delta(ROOT)
    assert delta["previous_ledger_sha256"] == vp._TASK13.ledger
    assert len(delta["units"]) == 5 and not delta["ordered_peers"]["additions"]
    for name, pin in delta["units"].items():
        data = (ROOT / name).read_bytes()
        data = vp._before15(ROOT, name, data)
        old = vp._before14(ROOT, name, data)
        assert hashlib.sha256(old).hexdigest() == pin["before"]
        if name in vp._TASK13.files:
            assert pin["before"] == vp._TASK13.files[name]
        for fault in (data + b" ", data.replace(b" ", b"!", 1)):
            with pytest.raises(ValueError, match="Task 14"):
                vp._before14(ROOT, name, fault)
    m = json.loads(vp._before15(ROOT, "typst/manifest.json", (ROOT / "typst/manifest.json").read_bytes()))
    row = next(e for e in m["active_source_map"] if e["typst_target"].endswith("/00_scope.typ"))
    row["typst_sha256"] = delta["units"][row["typst_target"]]["before"]
    with pytest.raises(ValueError, match="Mixed Task 14"):
        vp._select_edition(vp.TASK08_FILES["typst/main.typ"], m)
    ledger = json.loads((ROOT / "typst/representation_change_ledger.json").read_bytes())
    ledger.pop(vp._TASK15_KEY)
    ledger[vp._TASK14_KEY]["units"].popitem()
    with pytest.raises(ValueError, match="Task 14 delta mismatch"):
        vp._release_edition(tmp_path, "task14", ledger)
    peers = vp._manual_occurrences(ROOT)
    assert len(peers) == 295 and peers == vp._manual_occurrences(ROOT, before14=True)
    with pytest.raises(ValueError, match="ordered source"):
        vp._task13_order(ROOT, peers[:1] + peers[2:3] + peers[1:2] + peers[3:])
    field = (ROOT / "typst/sections/06_field.typ").read_bytes()
    with pytest.raises(ValueError, match="repeated hook"):
        field = vp._before15(ROOT, "typst/sections/06_field.typ", field)
        vp._guard_splice(ROOT, field.replace(b"[Blind cut]", b"[Ladder]"), vp._TASK14)


def test_task15_cut_reversal_and_independent_binding_controls(tmp_path):
    vp = _load_module("aod_verify_typst_parity", "scripts/verify_typst_parity.py")
    delta = vp._task15_delta(ROOT)
    assert delta["previous_ledger_sha256"] == vp._TASK14.ledger
    assert vp._TASK15.headings == vp._TASK14.headings
    assert len(delta["units"]) == 5 and len(delta["bindings"]) == 4
    previous = vp._task14_delta(ROOT)
    for group in ("units", "bindings"):
        assert delta[group].keys() == previous[group].keys()
        for path, pin in delta[group].items():
            data = (ROOT / path).read_bytes()
            old = vp._before15(ROOT, path, data)
            assert hashlib.sha256(old).hexdigest() == pin["before"] == previous[group][path]["after"]
            for fault in (data + b" ", data.replace(b" ", b"!", 1)):
                with pytest.raises(ValueError, match="Task 15"):
                    vp._before15(ROOT, path, fault)
    ledger = json.loads((ROOT / "typst/representation_change_ledger.json").read_bytes())
    ledger[vp._TASK15_KEY]["bindings"].popitem()
    with pytest.raises(ValueError, match="Task 15 delta mismatch"):
        vp._release_edition(tmp_path, "task15", ledger)
    m = json.loads((ROOT / "typst/manifest.json").read_bytes())
    row = next(e for e in m["active_source_map"] if e["typst_target"].endswith("/00_scope.typ"))
    row["typst_sha256"] = delta["units"][row["typst_target"]]["before"]
    with pytest.raises(ValueError, match="Mixed Task 15"):
        vp._select_edition(vp.TASK08_FILES["typst/main.typ"], m)
    field = (ROOT / "typst/sections/06_field.typ").read_bytes()
    vp._guard_splice(ROOT, field, vp._TASK15)
    with pytest.raises(ValueError, match="repeated hook"):
        vp._guard_splice(ROOT, field.replace(b"[Blind cut]", b"[Ladder]"), vp._TASK15)
    assert vp._task15_sources(ROOT)["peers"] == 295
